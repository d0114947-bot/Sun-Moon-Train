"""星河浮島遠處的新東西＋採集點分散＋種花要等"""
import math, sys
from playwright.sync_api import sync_playwright
from PIL import Image
exec([l for l in open('ttrs3d.py').read().splitlines() if l.startswith('BASE=')][0])
SHOTS='--shots' in sys.argv
R=[]; ok=lambda n,c,x='': (R.append((n,bool(c))),print(('PASS ' if c else 'FAIL ')+n,'' if c else x,flush=True))
CLR="closeAll();document.querySelectorAll('#layer .dlg,#layer .cine,#layer .ov,#announce,.toast').forEach(e=>e.remove())"
def board(ids): return "".join(f"state.discoveredLifeforms.push('{i}');state.passengers['{i}']={{stage:2,talks:3,records:[],aboard:true,left:false,boardedJourney:1,zone:PASSENGERS['{i}'].zone}};" for i in ids)
def drain(pg,ms=20000):
    ev=pg.evaluate; t=0; seen=[]
    while t<ms:
        if ev("!!document.querySelector('#layer .cine')"): ev("document.querySelector('#layer .cine').click()")
        elif ev("!!document.querySelector('#layer .dlg')"):
            seen.append(pg.inner_text('#layer .dlg'))
            if ev("!!document.querySelector('#layer .dlg .chs button')"): ev("[...document.querySelectorAll('#layer .dlg .chs button')].pop().click()")
            else: ev("document.querySelector('#layer .dlg .box')?.click();document.querySelector('#layer .dlg')?.click()")
        else:
            pg.wait_for_timeout(700); t+=700
            if not ev("!!document.querySelector('#layer .dlg,#layer .cine')"): return seen
        pg.wait_for_timeout(200); t+=200
    return seen
def d3(a,b): return math.dist(a,b)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    def boot(M,loc,extra=''):
        pg=b.new_page(viewport={'width':1280,'height':720}); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)[:300]))
        pg.add_init_script(f"window.{M}_TEST=true;window.LOCK_TEST=1"); pg.goto('http://127.0.0.1:8766/'); pg.wait_for_timeout(900)
        pg.evaluate(BASE.replace("'timeriftSea'",f"'{loc}'")+"delete state.storyFlags.ls_si_far;"+extra+"state.currentPhase='outside';state.currentCarriage='cab';save();PANO.active=null;RUNNING=true;render()")
        pg.wait_for_function(f"{M}.ready||{M}.failed",timeout=180000); pg.wait_for_timeout(2500); pg.evaluate(CLR); return pg,errs
    def frames(pg,n=6):
        pg.evaluate(f"window.__fc=0;(function f(){{window.__fc++; if(window.__fc<{n}) requestAnimationFrame(f);}})()"); pg.wait_for_function(f"window.__fc>={n}",timeout=60000); pg.wait_for_timeout(60)
    mk=lambda pg,M:{m[0]:m[1] for m in pg.evaluate(f"{M}.marks.map(m=>[m.id,m.p])")}
    # ===== 星河浮島 =====
    pg,errs=boot('SI3D','starIslands',"state.companion=null;"); ev=pg.evaluate
    m=mk(pg,'SI3D')
    ok('A1 far island spot exists, really far (z > 5000)',m.get('out-far-si') and m['out-far-si'][2]>5000,m.get('out-far-si'))
    F=[m[k] for k in m if k.startswith('out-f') and k!='out-far-si']+[m[k] for k in m if k.startswith('out-wild')]
    pd=min(d3(a,c) for i,a in enumerate(F) for c in F[i+1:]) if len(F)>1 else 999
    ok('A2 forage spots & wild spots on different islands (min distance > 60)',pd>60,(round(pd),F))
    ok('A3 alone outside: the far hidden find is the one shown',ev("hiddenNow()&&hiddenNow().id")=='si_far')
    h=[v for k,v in m.items() if k.startswith('out-hid')]; ok('A4 it sits out on the far islands',h and h[0][2]>4000,h)
    ok('A5 bone trail + little whale built',ev("!!SI3D.LSX.far&&SI3D.LSX.far.GL.length===16"))
    C=ev("SI3D.LSX.far.C.toArray()"); f=ev("(()=>{const r=SI3D.LSK.rings[SI3D.LSX.far.ring]; return {c:r.c,f:r.f}})()")
    c,fv=f['c'],f['f']
    def put(v): ev(f"Object.assign(SI3D.P,{v},{{vx:0,vy:0,vz:0}})")
    for d in (14,4,-4,-14): put(f"{{x:{c[0]+fv[0]*d},y:{c[1]+fv[1]*d},z:{c[2]+fv[2]*d}}}"); frames(pg)
    pg.wait_for_timeout(500)
    ok('A6 flying through the little whale’s ribs: one-time find',ev("!!state.storyFlags.ls_si_far") and any('小鯨' in str(x) for x in ev("state.log.slice(-2)")),ev("state.log.slice(-1)"))
    n0=ev("state.log.length")
    for d in (14,-14): put(f"{{x:{c[0]+fv[0]*d},y:{c[1]+fv[1]*d},z:{c[2]+fv[2]*d}}}"); frames(pg)
    ok('A7 only once',ev("state.log.length")==n0)
    ok('A8 2D hint mentions it',('骨頭' in ev("HSDEF.find(h=>h.id==='out-far-si').hint()")))
    if SHOTS:
        hd=ev("[LSWH_b=0][0]") if False else None
        V=[('trail',"{x:-120,y:140,z:620,yaw:0.05,pitch:-.05}"),('calf',f"{{x:{C[0]+50},y:{C[1]+12},z:{C[2]-60},yaw:Math.atan2({-50},{60}),pitch:-.08}}"),
           ('far',f"{{x:{m['out-far-si'][0]-40},y:{m['out-far-si'][1]+30},z:{m['out-far-si'][2]-160},yaw:Math.atan2(40,160),pitch:-.1}}"),('stone',f"{{x:{h[0][0]-30},y:{h[0][1]+14},z:{h[0][2]-60},yaw:Math.atan2(30,60),pitch:-.12}}")]
        fs=[]
        for nm,v in V: put(v); ev(CLR); pg.wait_for_timeout(2800); ev(CLR); fn=f'far_{nm}.png'; pg.screenshot(path=fn); fs.append(fn)
        ims=[Image.open(x).resize((960,540)) for x in fs]; S=Image.new('RGB',(1920,1080)); [S.paste(im,((i%2)*960,(i//2)*540)) for i,im in enumerate(ims)]; S.save('far_sheet.png')
    ok('A9 no errors',not errs,errs[:3]); pg.close()
    # 乘客想去的地方：月珀白龍，到星河盡頭的浮島
    pg,errs=boot('SI3D','starIslands',"state.companion='moonwyrm';"+board(['moonwyrm'])+"state.req={moonwyrm:{st:'done',j:1,dj:1}};state.req2={moonwyrm:{st:'on',j:2}};"); ev=pg.evaluate
    sp=ev("SI3D.marks.find(m=>m.id==='out-far-si').p")
    ev(f"Object.assign(SI3D.P,{{x:{sp[0]}+16,y:{sp[1]}+6,z:{sp[2]}-16,vx:0,vy:0,vz:0}})")
    seen=[]
    for _ in range(40):
        seen+=drain(pg,4000)
        if ev("state.req2.moonwyrm.st")=='done': break
        pg.wait_for_timeout(1500)
    ok('B1 bring 月珀白龍 to the far island: its request completes',ev("state.req2.moonwyrm.st")=='done',[x[:20] for x in seen][:3])
    ok('B2 no errors',not errs,errs[:3]); pg.close()
    # ===== 時隙之海、無界迴廊：採集點分開 =====
    for M,loc,pat,lim in [('TRS3D','timeriftSea','out-f',120),('BC3D','boundlessCorridor','out-f',120)]:
        pg,errs=boot(M,loc); m=mk(pg,M); F=[v for k,v in m.items() if k.startswith(pat)]
        pd=min(d3(a,c) for i,a in enumerate(F) for c in F[i+1:]) if len(F)>1 else 999
        ok(f'C {loc}: forage spots spread out (min distance > {lim})',pd>lim,(round(pd),F)); ok(f'C {loc}: no errors',not errs,errs[:3]); pg.close()
    # 種花要等
    pg=b.new_page(); pg.add_init_script("window.LOCK_TEST=1;window.CHAP_TEST=1"); pg.goto('http://127.0.0.1:8766/'); pg.wait_for_timeout(900)
    pg.evaluate(BASE+"state.chap={said:{4:1},arr:{4:1},ended:[1,2,3],shown:[1,2,3],legacy:0,heart:{1:1,2:1,3:1}};save()")
    ok('D1 chapter 4 bloom step says it takes a trip or two','一兩趟' in pg.evaluate("chapSteps(4).find(x=>x.k==='bloom').sub"))
    print('SUMMARY',sum(1 for r in R if r[1]),'/',len(R)); b.close()
