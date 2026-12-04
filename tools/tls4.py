import sys, math
from playwright.sync_api import sync_playwright
from PIL import Image
exec([l for l in open('ttrs3d.py').read().splitlines() if l.startswith('BASE=')][0])
SHOTS='--shots' in sys.argv
ONLY=[a for a in sys.argv[1:] if not a.startswith('--')]
res=[]
def ok(n,c,info=''):
    res.append((n,bool(c))); print(('PASS' if c else 'FAIL'),n,info if info!='' else '',flush=True)
CLR="closeAll();document.querySelectorAll('#layer .dlg,#layer .cine,#layer .ov,#announce,.toast').forEach(e=>e.remove())"
FLAGS=['ls_rr_root','ls_rr_bloom','ls_rr_bloomJ','ls_rr_again','ls_bc_loop','ls_bc_rev','ls_bc_mark','ls_si_bones','ls_si_motes','ls_si_crystal']
def boot(b,loc,M):
    pg=b.new_page(viewport={'width':1280,'height':720}); errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('console',lambda m:errs.append(m.text[:300]) if (m.type=='error' or '地景' in m.text or 'lsTick' in m.text) and 'TUNNEL' not in m.text and 'GL Driver' not in m.text else None)
    pg.add_init_script(f"window.{M}_TEST=true; window.LOCK_TEST=1"); pg.goto('http://127.0.0.1:8766/'); pg.wait_for_timeout(900)
    dl=';'.join(f"delete state.storyFlags.{k}" for k in FLAGS)
    pg.evaluate(BASE.replace("'timeriftSea'",f"'{loc}'")+f";{dl};state.currentPhase='outside';state.currentCarriage='cab';save();PANO.active=null;RUNNING=true;render()")
    pg.wait_for_function(f"{M}.ready||{M}.failed",timeout=120000); pg.wait_for_timeout(2500); pg.evaluate(CLR)
    return pg,errs
def mk(pg,M):
    ev=pg.evaluate
    def put(v): ev(f"Object.assign({M}.P,{v},{{vx:0,vy:0,vz:0}})")
    def frames(n=6):
        ev(f"window.__fc=0;(function f(){{window.__fc++; if(window.__fc<{n}) requestAnimationFrame(f);}})()"); pg.wait_for_function(f"window.__fc>={n}",timeout=30000); pg.wait_for_timeout(60)
    def P(): return ev(f"({{...{M}.P}})")
    def flag(k): return ev(f"!!state.storyFlags.{k}")
    return ev,put,frames,P,flag
def shots(pg,M,tag,views):
    ev=pg.evaluate; out=[]
    for nm,v in views:
        if v.startswith('JS:'): v=ev(v[3:])
        ev(f"Object.assign({M}.P,{v},{{vx:0,vy:0,vz:0}})"); ev(CLR); pg.wait_for_timeout(2600); ev(CLR); fn=f'ls4_{tag}_{nm}.png'; pg.screenshot(path=fn); out.append(fn)
    return out
def sheet(fs,name):
    ims=[Image.open(f).resize((640,360)) for f in fs]; rows=(len(ims)+2)//3
    S=Image.new('RGB',(1920,360*rows)); [S.paste(im,((i%3)*640,(i//3)*360)) for i,im in enumerate(ims)]; S.save(name)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    # ================= 逆生之境 =================
    if not ONLY or 'rr' in ONLY:
        M='RR3D'; pg,errs=boot(b,'reverseRealm',M); ev,put,frames,P,flag=mk(pg,M)
        ok('RR ready',ev(f"{M}.ready&&!{M}.failed&&!!{M}.LSX&&{M}.LSX.petals.length===14"))
        # 山壁會擋
        put("{x:-450+30,y:370,z:250}"); frames()
        L=ev(f"(()=>{{const K={M}.LSK,s={M}.LSX.mtn,L=K.local(s,{M}.P.x,{M}.P.y,{M}.P.z);return {{r:L.r,ro:s.ro(L.u,L.v),ri:s.ri(L.u,L.v)}}}})()")
        ok('RR mountain wall blocks',L['r']>=L['ro']+1.5 or L['r']<=L['ri']-1.5,L)
        put("{x:-450,y:290,z:250}"); frames(); ok('RR in root cave',ev(f"{M}.LSX.mtn.pin&&{M}.LSX.low===1"))
        put("{x:-450,y:380,z:250}"); frames(); ok('RR cave free inside',abs(P()['x']+450)<1.5)
        put("{x:-450,y:478,z:250}"); frames(); pg.wait_for_timeout(300)
        ok('RR stage1 root',flag('ls_rr_root'))
        # 花：開著的時候從花心穿過
        ev(f"{M}.LSX.force=1"); frames(3)
        put("{x:-150,y:340,z:520}"); frames(); put("{x:-150,y:331,z:520}"); frames(); put("{x:-150,y:322,z:520}"); frames(); pg.wait_for_timeout(300)
        ok('RR stage2 bloom',flag('ls_rr_bloom'),ev("state.storyFlags.ls_rr_bloomJ"))
        put("{x:-150+16,y:330,z:520}"); frames(); Q=P(); ok('RR flower ring blocks',math.hypot(Q['x']+134,Q['y']-330,Q['z']-520)>3.5)
        put("{x:-150,y:300,z:300}"); frames(); ok('RR stage3 not same journey',not flag('ls_rr_again'))
        ev("state.journeyCount++"); put("{x:-150,y:300,z:440}"); frames(); pg.wait_for_timeout(300)
        ok('RR stage3 next journey',flag('ls_rr_again'))
        ev(f"{M}.LSX.force=null")
        # 橋面會擋
        put("{x:260,y:158,z:-120}"); frames(); ok('RR bridge deck blocks',abs(P()['y']-158)>1.2,P()['y'])
        ok('RR no errors',not errs,errs[:4])
        if SHOTS:
            V=[('mtn',"{x:-450+150,y:300,z:250-170,yaw:Math.atan2(-150,170),pitch:.22}"),('tip',"{x:-450+30,y:230,z:250-40,yaw:Math.atan2(-30,40),pitch:.5}"),('incave',"{x:-450+3,y:330,z:250+3,yaw:.4,pitch:1.0}"),
               ('roots',"{x:-450+170,y:560,z:250-170,yaw:Math.atan2(-170,170),pitch:-.25}"),('bridge',"{x:310,y:110,z:-120-110,yaw:0,pitch:.12}"),('flower',"{x:-150+60,y:300,z:520-110,yaw:Math.atan2(-60,110),pitch:.18}")]
            ev(f"{M}.LSX.force=.9"); fs=shots(pg,M,'rr',V); ev(f"{M}.dimToggle()"); pg.wait_for_timeout(5000); fs+=shots(pg,M,'rrm',V); sheet(fs,'ls4_sheet_rr.png')
        pg.close()
    # ================= 無界迴廊 =================
    if not ONLY or 'bc' in ONLY:
        M='BC3D'; pg,errs=boot(b,'boundlessCorridor',M); ev,put,frames,P,flag=mk(pg,M)
        ok('BC ready',ev(f"{M}.ready&&!{M}.failed&&!!{M}.LSX&&{M}.LSX.arches.length===7"))
        A=ev(f"{M}.LSX.arches.map(a=>({{z:a.z,h:a.h,w:a.w}}))")
        def thru(i,d):
            a=A[i]; y=60-a['h']*.3
            put(f"{{x:-330,y:{y},z:{a['z']+6*d}}}"); frames(3); put(f"{{x:-330,y:{y},z:{a['z']-6*d}}}"); frames(3)
        for i in range(7): thru(i,1)
        pg.wait_for_timeout(300); Q=P()
        ok('BC loop teleport',abs(Q['z']-(A[0]['z']+36))<4,round(Q['z'],1)); ok('BC stage1 loop',flag('ls_bc_loop'))
        # 拱柱會擋
        put(f"{{x:-330-{A[0]['w']},y:60-10,z:{A[0]['z']}}}"); frames(); Q=P(); ok('BC arch pillar blocks',math.hypot(Q['x']+330+A[0]['w'],Q['z']-A[0]['z'])>3)
        for i in range(6,-1,-1): thru(i,-1)
        pg.wait_for_timeout(300); ok('BC stage2 reverse',flag('ls_bc_rev'))
        pg.wait_for_timeout(12000); ok('BC smallest arch grew',ev(f"{M}.LSX.arches[6].sc")>3,ev(f"{M}.LSX.arches[6].sc"))
        d=ev(f"{M}.LSX.deskP"); put(f"{{x:{d[0]},y:{d[1]+3},z:{d[2]+4}}}"); frames(); pg.wait_for_timeout(300)
        ok('BC stage3 desk mark',flag('ls_bc_mark'),ev("state.log.slice(-1)[0]"))
        # 斷裂樓梯：裂縫穿得過、台階會擋
        put("{x:-200-78+12*6+6,y:120+40,z:150}"); frames(); Q=P(); ok('BC stair crack free',abs(Q['x']-(-200-78+12*6+6))<1 and abs(Q['y']-160)<1)
        put("{x:-200-78+5*6+3,y:120+10,z:150}"); frames(); Q=P(); ok('BC stair blocks',abs(Q['x']-(-200-78+5*6+3))>1 or abs(Q['y']-130)>1 or abs(Q['z']-150)>1)
        ok('BC door wheel segs',ev(f"{M}.LSX.fseg.s.length")==30)
        ok('BC no errors',not errs,errs[:4])
        if SHOTS:
            V=[('arches',"{x:-330+40,y:70,z:40+70,yaw:Math.PI-.25,pitch:-.05}"),('archin',"{x:-330,y:55,z:-260,yaw:Math.PI,pitch:-.05}"),('desk',"JS:(()=>{const d=BC3D.LSX.deskP;return `{x:${d[0]+8},y:${d[1]+5},z:${d[2]+14},yaw:Math.PI-.5,pitch:-.25}`})()"),
               ('stairs',"{x:-200,y:170,z:150+120,yaw:Math.PI,pitch:-.12}"),('crack',"{x:-200-78+12*6+6,y:160,z:150+30,yaw:Math.PI,pitch:0}"),('wheel',"{x:260-130,y:110,z:-320,yaw:Math.PI/2,pitch:.05}")]
            fs=shots(pg,M,'bc',V); ev(f"{M}.dimToggle()"); pg.wait_for_timeout(5000); fs+=shots(pg,M,'bcm',V); sheet(fs,'ls4_sheet_bc.png')
        pg.close()
    # ================= 星河浮島 =================
    if not ONLY or 'si' in ONLY:
        M='SI3D'; pg,errs=boot(b,'starIslands',M); ev,put,frames,P,flag=mk(pg,M)
        ok('SI ready',ev(f"{M}.ready&&!{M}.failed&&!!{M}.LSX&&{M}.LSX.ribs.length===14"))
        put("{x:380,y:120+60,z:450+30}"); frames()
        L=ev(f"(()=>{{const K={M}.LSK,s={M}.LSX.shell,L=K.local(s,{M}.P.x,{M}.P.y,{M}.P.z);return {{r:L.r,ro:s.ro(L.u,L.v),ri:s.ri(L.u,L.v),h:s.hole(L.u,L.v)}}}})()")
        ok('SI shell wall blocks',L['h'] or L['r']>=L['ro']+1.5 or L['r']<=L['ri']-1.5,L)
        # 坑洞穿得過：在坑洞中心、殼壁的位置
        c=ev(f"(()=>{{const s={M}.LSX.shell,u=.5,v=.6,r=(s.ro(u,v)+s.ri(u,v))/2;return [380-70+u*140,120+Math.cos(v)*r,450+Math.sin(v)*r]}})()")
        put(f"{{x:{c[0]},y:{c[1]},z:{c[2]}}}"); frames(); Q=P(); ok('SI crater passable',math.hypot(Q['x']-c[0],Q['y']-c[1],Q['z']-c[2])<1)
        put("{x:380,y:120,z:450}"); frames(); ok('SI inside shell',ev(f"{M}.LSX.shell.pin"))
        R=ev(f"{M}.LSX.ribs.map(r=>[r.C.x,r.C.y,r.C.z])")
        put(f"{{x:{R[1][0]},y:{R[1][1]},z:{R[1][2]}}}"); frames(); put(f"{{x:{R[12][0]},y:{R[12][1]},z:{R[12][2]}}}"); frames(); pg.wait_for_timeout(300)
        ok('SI stage1 bones',flag('ls_si_bones'))
        put("{x:-400,y:80,z:360}"); frames(); ok('SI stage2 waits for chapter 2',not flag('ls_si_motes'))
        ev("chapS(); if(!state.chap.ended.includes(2)) state.chap.ended.push(2)"); frames(); pg.wait_for_timeout(300)
        ok('SI stage2 motes',flag('ls_si_motes'))
        bp=ev(f"{M}.LSX.big.position.toArray()"); put(f"{{x:{bp[0]+4},y:{bp[1]},z:{bp[2]}}}"); frames(); pg.wait_for_timeout(300)
        ok('SI stage3 crystal',flag('ls_si_crystal'))
        ok('SI debris balls move',ev(f"(()=>{{const K={M}.LSK;return K.balls.filter(b=>b[3]>5).length}})()")>=30)
        n0=ev("state.log.length"); put(f"{{x:{R[1][0]},y:{R[1][1]},z:{R[1][2]}}}"); frames(); put(f"{{x:{R[12][0]},y:{R[12][1]},z:{R[12][2]}}}"); frames(); pg.wait_for_timeout(300)
        ok('SI one-time',ev("state.log.length")==n0)
        ok('SI no errors',not errs,errs[:4])
        if SHOTS:
            V=[('shell',"{x:380-40,y:150,z:450+190,yaw:Math.PI+.2,pitch:-.08}"),('inshell',"{x:380-40,y:120,z:450,yaw:Math.PI/2,pitch:-.1}"),('whale',"{x:-400+40,y:140,z:360-200,yaw:-.25,pitch:-.2}"),
               ('cage',"JS:(()=>{const r=SI3D.LSX.ribs[2].C;const q=SI3D.LSX.ribs[8].C;return `{x:${r.x},y:${r.y},z:${r.z},yaw:${Math.atan2(q.x-r.x,q.z-r.z)},pitch:0}`})()"),('debris',"{x:150-260,y:300,z:750-200,yaw:Math.atan2(260,200),pitch:-.05}"),('far',"{x:-80,y:60,z:10,yaw:-.55,pitch:.18}")]
            fs=shots(pg,M,'si',V); ev(f"{M}.dimToggle()"); pg.wait_for_timeout(5000); fs+=shots(pg,M,'sim',V); sheet(fs,'ls4_sheet_si.png')
        pg.close()
    print('SUMMARY',sum(1 for r in res if r[1]),'/',len(res))
    b.close()
