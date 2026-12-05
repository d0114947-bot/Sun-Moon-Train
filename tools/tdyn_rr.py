"""逆生之境的動態：倒著的落石、倒著的閃電、長回樹上的葉子"""
import sys
from playwright.sync_api import sync_playwright
from PIL import Image
RRB=eval([l for l in open('trr3d.py').read().splitlines() if l.strip().startswith('base=')][0].strip().split('=',1)[1])
R=[]; ok=lambda n,c,x='': (R.append((n,bool(c))),print(('PASS ' if c else 'FAIL ')+n,'' if c else x,flush=True))
CLR="closeAll();document.querySelectorAll('#layer .dlg,#layer .cine,#layer .ov,#announce,.toast').forEach(e=>e.remove())"
SHOTS='--shots' in sys.argv
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    pg=b.new_page(viewport={'width':1280,'height':720}); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)[:300])); pg.on('console',lambda m:errs.append(m.text[:300]) if m.type in('error','warning') and ('動態' in m.text or 'Error' in m.text) and 'GL Driver' not in m.text else None)
    pg.add_init_script("window.RR3D_TEST=true;window.LOCK_TEST=1"); pg.goto('http://127.0.0.1:8766/'); pg.wait_for_timeout(900); ev=pg.evaluate
    ev(RRB+"state.currentPhase='outside';state.currentCarriage='cab';save();PANO.active=null;RUNNING=true;render()")
    pg.wait_for_function("RR3D.ready||RR3D.failed",timeout=180000); pg.wait_for_timeout(2500); ev(CLR)
    ok('0 ready, cliffs found',ev("RR3D.ready&&RR3D.RRD.cl.length")>20,ev("RR3D.RRD.cl.length"))
    fs=[]
    ev("RR3D.dynNow('rock')"); pg.wait_for_function("!!RR3D.RRD.ron",timeout=30000)
    c=ev("RR3D.RRD.ron.c"); y0=ev("RR3D.RRD.ron.R[0].m.position.y")
    ev("RR3D.RRD.ron.t=2.9"); pg.wait_for_timeout(1500)
    if SHOTS: ev(f"(()=>{{const c={c}; Object.assign(RR3D.P,{{x:c.bx+c.dx*80,y:(c.top+c.bot)/2+10,z:c.bz+c.dz*80,yaw:Math.atan2(-c.dx,-c.dz),pitch:.05,vx:0,vy:0,vz:0}});}})()"); ev(CLR); pg.wait_for_timeout(2500); pg.screenshot(path='dyn_rr_rock.png'); fs.append('dyn_rr_rock.png')
    ev("RR3D.RRD.ron.t=4.4"); pg.wait_for_timeout(1200); y1=ev("RR3D.RRD.ron.R[0].m.position.y")
    ok('1 rocks "fall" up the cliff',y1>c['bot']+8,(c['bot'],c['top'],y1))
    ev("RR3D.RRD.ron.t=9.5"); pg.wait_for_timeout(800); ok('2 and stick back on top (event ends)',not ev("RR3D.RRD.ron"))
    ev("RR3D.dynNow('bolt')"); pg.wait_for_function("!!RR3D.RRD.bon",timeout=30000)
    ok('3 thunder first: no bolt yet',not ev("RR3D.RRD.bolt.mesh"))
    Q=ev("RR3D.RRD.bon"); ev("RR3D.RRD.bon.t=1.85"); pg.wait_for_timeout(700)
    if SHOTS: ev(f"(()=>{{const q={Q}; const dx=q.x-RR3D.P.x, dz=q.z-RR3D.P.z; RR3D.P.yaw=Math.atan2(dx,dz); RR3D.P.pitch=.25;}})()"); ev("RR3D.RRD.bon.t=1.9"); ev(CLR); pg.wait_for_timeout(600); pg.screenshot(path='dyn_rr_bolt.png'); fs.append('dyn_rr_bolt.png')
    ok('4 then the bolt goes up from the ground',ev("!!RR3D.RRD.bolt.mesh"))
    ev("if(RR3D.RRD.bon) RR3D.RRD.bon.t=3.2"); pg.wait_for_timeout(1000); ok('5 bolt cleared',not ev("RR3D.RRD.bolt.mesh") and not ev("RR3D.RRD.bon"))
    ev("RR3D.dynNow('leaf')"); pg.wait_for_function("!!RR3D.RRD.lon",timeout=30000); ev("RR3D.RRD.lon.t=7"); pg.wait_for_timeout(1200)
    ok('6 leaves rise back to the hanging forest',ev("RR3D.RRD.lf.im.visible"))
    if SHOTS:
        W=ev("RR3D.RRD.lon"); ev(f"(()=>{{const w={W}; Object.assign(RR3D.P,{{x:w.gx-120,y:(w.g+w.c[1])/2-40,z:w.gz-120,yaw:Math.PI/4,pitch:.45,vx:0,vy:0,vz:0}});}})()"); ev(CLR); pg.wait_for_timeout(2500); pg.screenshot(path='dyn_rr_leaf.png'); fs.append('dyn_rr_leaf.png')
    ok('7 no errors',not errs,errs[:3])
    if SHOTS and fs:
        ims=[Image.open(x).resize((640,360)) for x in fs]; S=Image.new('RGB',(640*len(ims),360)); [S.paste(im,(i*640,0)) for i,im in enumerate(ims)]; S.save('dyn_rr.png')
    print('SUMMARY',sum(1 for r in R if r[1]),'/',len(R)); b.close()
