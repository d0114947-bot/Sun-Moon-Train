import sys, json
from playwright.sync_api import sync_playwright
from PIL import Image
exec([l for l in open('ttrs3d.py').read().splitlines() if l.startswith('BASE=')][0])
SHOTS='--shots' in sys.argv
res=[]
def ok(n,c,info=''):
    res.append((n,bool(c))); print(('PASS' if c else 'FAIL'),n,info)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    pg=b.new_page(viewport={'width':1280,'height':720}); ev=pg.evaluate; W=pg.wait_for_timeout; errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('console',lambda m:errs.append(m.text[:300]) if (m.type=='error' or ('地景' in m.text or 'lsTick' in m.text)) and 'TUNNEL' not in m.text and 'GL Driver' not in m.text else None)
    pg.add_init_script("window.TRS3D_TEST=true; window.LOCK_TEST=1"); pg.goto('http://127.0.0.1:8766/'); W(1000)
    ev(BASE+"state.currentPhase='outside';state.currentCarriage='cab';delete state.storyFlags.ls_trs_tree;delete state.storyFlags.ls_trs_rings;delete state.storyFlags.ls_trs_skull;delete state.storyFlags.ls_trs_rg;save();PANO.active=null;RUNNING=true;render()")
    pg.wait_for_function("TRS3D.ready||TRS3D.failed",timeout=120000); W(2500)
    clr="closeAll();document.querySelectorAll('#layer .dlg,#layer .cine,#layer .ov,#announce,.toast').forEach(e=>e.remove())"
    ev(clr)
    ok('ready',ev("TRS3D.ready&&!TRS3D.failed"))
    ok('LS built',ev("!!TRS3D.LS&&TRS3D.LS.shells.length===3&&TRS3D.LS.rings.length===3&&TRS3D.LS.segs.length>100"),ev("TRS3D.LS&&[TRS3D.LS.shells.length,TRS3D.LS.rings.length,TRS3D.LS.segs.length]"))
    def put(v): ev(f"Object.assign(TRS3D.P,{v},{{vx:0,vy:0,vz:0}})")
    def frames(n=6):
        t0=ev("TRS3D.T"); pg.wait_for_function(f"TRS3D.T>{t0}+{n}*0.01",timeout=30000); W(100)
    # 樹：洞口的方向
    D=ev("(()=>{const a=Math.atan2(-(300+170),-40-360);return a<0?a+6.2832:a})()")
    import math
    dx,dz=math.cos(D),-math.sin(D)
    # 1. 牆壁會擋：在 y=120、不是裂隙的地方，放在殼壁正中間
    wa=D+math.pi
    wx,wz=math.cos(wa),-math.sin(wa)
    put(f"{{x:360+{wx}*22.5,y:120,z:-170+{wz}*22.5}}"); frames()
    L=ev("(()=>{const L=TRS3D.lsLocal(TRS3D.LS.tree,TRS3D.P.x,TRS3D.P.y,TRS3D.P.z);return {r:L.r,ro:TRS3D.LS.tree.ro(L.u,L.v),ri:TRS3D.LS.tree.ri(L.u,L.v)}})()")
    ok('tree wall blocks',L['r']>=L['ro']+1.5 or L['r']<=L['ri']-1.5,L)
    # 2. 洞口可以穿過：放在洞口的殼壁位置，不會被推開
    put(f"{{x:360+{dx}*33,y:10,z:-170+{dz}*33}}"); frames()
    P1=ev("({...TRS3D.P})"); r=math.hypot(P1['x']-360,P1['z']+170)
    ok('door passable',abs(r-33)<1.5,round(r,2))
    # 3. 從洞口飛進去（按 W）
    put(f"{{x:360+{dx}*60,y:12,z:-170+{dz}*60,yaw:Math.atan2(-({dx}),-({dz})),pitch:0}}"); ev(clr)
    pg.keyboard.down('KeyW')
    try: pg.wait_for_function("TRS3D.LS.tree.pin",timeout=60000); inn=True
    except Exception: inn=False
    pg.keyboard.up('KeyW')
    ok('fly in through door',inn,ev("({...TRS3D.P})"))
    # 4. 在樹裡往上、從樹冠飛出去 → 第一段
    put("{x:360,y:30,z:-170}"); frames(); ok('inside low',ev("TRS3D.LS.low===1"))
    put("{x:360,y:150,z:-170}"); frames()
    put("{x:360,y:262,z:-170}"); frames(); W(400)
    ok('stage1 tree',ev("!!state.storyFlags.ls_trs_tree"),ev("state.log.slice(-1)[0]"))
    # 5. 環門：一道一道穿過去
    for i in range(3):
        g=ev(f"(()=>{{const g=TRS3D.LS.rings[{i}];return {{c:g.c,f:g.f}}}})()")
        c,f=g['c'],g['f']
        put(f"{{x:{c[0]+f[0]*12},y:{c[1]+3},z:{c[2]+f[2]*12}}}"); frames()
        put(f"{{x:{c[0]+f[0]*3},y:{c[1]+3},z:{c[2]+f[2]*3}}}"); frames()
        put(f"{{x:{c[0]-f[0]*4},y:{c[1]+3},z:{c[2]-f[2]*4}}}"); frames()
        put(f"{{x:{c[0]-f[0]*12},y:{c[1]+3},z:{c[2]-f[2]*12}}}"); frames()
    W(400)
    ok('rings mask',ev("(state.storyFlags.ls_trs_rg|0)===7"),ev("state.storyFlags.ls_trs_rg"))
    ok('stage2 rings',ev("!!state.storyFlags.ls_trs_rings"))
    # 環本身會擋
    g=ev("(()=>{const g=TRS3D.LS.rings[0];return {c:g.c}})()")
    put(f"{{x:{g['c'][0]},y:{g['c'][1]+20},z:{g['c'][2]}}}"); frames()
    P2=ev("({...TRS3D.P})"); ok('ring tube blocks',math.hypot(P2['x']-g['c'][0],P2['y']-g['c'][1]-20,P2['z']-g['c'][2])>3.5)
    # 6. 骨頭會擋：放在肋骨上
    s=ev("TRS3D.LS.segs[40]")
    put(f"{{x:{s[0]},y:{s[1]},z:{s[2]}}}"); frames()
    P3=ev("({...TRS3D.P})"); ok('rib blocks',math.hypot(P3['x']-s[0],P3['y']-s[1],P3['z']-s[2])>3.5)
    # 7. 頭骨：飛進去 → 第三段
    k=ev("(()=>{const s=TRS3D.LS.skull,c=s.C[15];return c})()")
    put(f"{{x:{k[0]},y:{k[1]},z:{k[2]}}}"); frames(); W(400)
    ok('stage3 skull',ev("!!state.storyFlags.ls_trs_skull"))
    # 一次性：再進一次不會再寫日誌
    n0=ev("state.log.length"); put("{x:360,y:30,z:-170}"); frames(); put("{x:360,y:262,z:-170}"); frames(); put(f"{{x:{k[0]},y:{k[1]},z:{k[2]}}}"); frames(); W(300)
    ok('one-time',ev("state.log.length")==n0)
    # 8. 洞窟：隧道裡可以通過、洞壁會擋
    cv=ev("(()=>{const s=TRS3D.LS.cave;return {c:s.C[32],n:s.N[32]}})()")
    put(f"{{x:{cv['c'][0]},y:{cv['c'][1]},z:{cv['c'][2]}}}"); frames()
    P4=ev("({...TRS3D.P})"); ok('cave tunnel free',math.hypot(P4['x']-cv['c'][0],P4['y']-cv['c'][1],P4['z']-cv['c'][2])<1)
    ok('cave pin',ev("TRS3D.LS.cave.pin"))
    n=cv['n']; put(f"{{x:{cv['c'][0]+n[0]*20},y:{cv['c'][1]+n[1]*20},z:{cv['c'][2]+n[2]*20}}}"); frames()
    L=ev("(()=>{const s=TRS3D.LS.cave,L=TRS3D.lsLocal(s,TRS3D.P.x,TRS3D.P.y,TRS3D.P.z);return {r:L.r,ro:s.ro(L.u,L.v),ri:s.ri(L.u,L.v)}})()")
    ok('cave wall blocks',L['r']>=L['ro']+1.5 or L['r']<=L['ri']-1.5,L)
    ok('no errors',not errs,errs[:4])
    if SHOTS:
        views=[('tree',"{x:110,y:40,z:150,yaw:Math.atan2(250,-320),pitch:.18}"),
               ('door',f"{{x:360+{dx}*80,y:14,z:-170+{dz}*80,yaw:Math.atan2(-({dx}),-({dz})),pitch:.05}}"),
               ('inside',"{x:360+4,y:30,z:-170+4,yaw:2.4,pitch:.85}"),
               ('crown',"{x:360+150,y:330,z:-170+150,yaw:Math.atan2(-150,-150),pitch:-.35}"),
               ('skel',"{x:-640,y:70,z:-760,yaw:Math.atan2(-60,260)+.2,pitch:-.12}"),
               ('ribs',"{x:-755,y:20,z:-618,yaw:Math.atan2(90,80),pitch:.05}"),
               ('rings',"{x:140+Math.sin(.9)*70,y:42,z:60+Math.cos(.9)*70,yaw:.9+Math.PI,pitch:0}"),
               ('cave',"{x:780,y:42,z:75,yaw:Math.atan2(0,-1),pitch:-.05}"),
               ('incave',None),
               ('far',"{x:0,y:120,z:-300,yaw:Math.PI+.4,pitch:.05}")]
        shots=[]
        for side in ['moon','day']:
            if side=='day': ev("TRS3D.dimToggle()"); W(5000)
            for nm,v in views:
                if v is None:
                    c=ev("(()=>{const s=TRS3D.LS.cave;return {a:s.C[20],b:s.C[24]}})()"); a,bb=c['a'],c['b']
                    v=f"{{x:{a[0]},y:{a[1]},z:{a[2]},yaw:Math.atan2({bb[0]-a[0]},{bb[2]-a[2]}),pitch:0}}"
                put(v); ev(clr); W(2500); ev(clr); fn=f'ls_{side}_{nm}.png'; pg.screenshot(path=fn); shots.append(fn)
        ims=[Image.open(f).resize((640,360)) for f in shots]
        for k2 in range(2):
            S2=Image.new('RGB',(1920,1440)); [S2.paste(im,((i%3)*640,(i//3)*360)) for i,im in enumerate(ims[k2*10:k2*10+10])]; S2.save(f'ls_sheet_{k2}.png')
    print('SUMMARY',sum(1 for r in res if r[1]),'/',len(res))
    b.close()
