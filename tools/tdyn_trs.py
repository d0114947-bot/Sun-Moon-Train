"""時隙之海的動態：倒帶的海、凍住的閃電、偶爾開過的古列車"""
import sys
from playwright.sync_api import sync_playwright
from PIL import Image
exec([l for l in open('ttrs3d.py').read().splitlines() if l.startswith('BASE=')][0])
R=[]; ok=lambda n,c,x='': (R.append((n,bool(c))),print(('PASS ' if c else 'FAIL ')+n,'' if c else x,flush=True))
CLR="closeAll();document.querySelectorAll('#layer .dlg,#layer .cine,#layer .ov,#announce,.toast').forEach(e=>e.remove())"
SHOTS='--shots' in sys.argv
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    pg=b.new_page(viewport={'width':1280,'height':720}); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)[:300])); pg.on('console',lambda m:errs.append(m.text[:300]) if m.type in('error','warning') and ('動態' in m.text or 'Error' in m.text) and 'GL Driver' not in m.text else None)
    pg.add_init_script("window.TRS3D_TEST=true;window.LOCK_TEST=1"); pg.goto('http://127.0.0.1:8766/'); pg.wait_for_timeout(900); ev=pg.evaluate
    ev(BASE+"state.currentPhase='outside';state.currentCarriage='cab';save();PANO.active=null;RUNNING=true;render()")
    pg.wait_for_function("TRS3D.ready||TRS3D.failed",timeout=180000); pg.wait_for_timeout(2500); ev(CLR)
    ok('0 ready, dynamics built',ev("TRS3D.ready&&!!TRS3D.TRD.rw&&!!TRS3D.TRD.bolt&&!!TRS3D.TRD.tr"))
    ok('0b old train no longer runs all the time',not ev("TRS3D.TRD.ton") )
    fs=[]
    ev("Object.assign(TRS3D.P,{x:-40,y:30,z:200,yaw:Math.PI,pitch:-.25,vx:0,vy:0,vz:0})"); pg.wait_for_timeout(500)
    ev("TRS3D.dynNow('rewind')"); pg.wait_for_function("!!TRS3D.TRD.ron",timeout=30000); ev("TRS3D.TRD.ron.t=2.5"); pg.wait_for_timeout(1200)
    ok('1 a patch of sea rewinds (time ring + water drops)',ev("TRS3D.TRD.rw.g.visible") and ev("TRS3D.TRD.rw.rim.material.opacity")>.2 and ev("TRS3D.TRD.rw.drops.material.opacity")>.2)
    if SHOTS:
        r=ev("[TRS3D.TRD.ron.x,TRS3D.TRD.ron.z]"); ev(f"Object.assign(TRS3D.P,{{x:{r[0]},y:70,z:{r[1]}+120,yaw:Math.PI,pitch:-.45}})"); ev("TRS3D.TRD.ron.t=3"); ev(CLR); pg.wait_for_timeout(1500); pg.screenshot(path='dyn_trs_rw.png'); fs.append('dyn_trs_rw.png')
    ev("TRS3D.TRD.ron.t=10.5"); pg.wait_for_timeout(800); ok('2 then it ends',not ev("TRS3D.TRD.ron") and not ev("TRS3D.TRD.rw.g.visible"))
    ev("Object.assign(TRS3D.P,{x:-40,y:30,z:200,yaw:Math.PI,pitch:.05,vx:0,vy:0,vz:0})")
    ev("TRS3D.dynNow('bolt')"); pg.wait_for_function("!!TRS3D.TRD.bon",timeout=30000); ev("TRS3D.TRD.bon.t=20"); pg.wait_for_timeout(1200)
    ok('3 a lightning bolt hangs frozen halfway',ev("TRS3D.TRD.bolt.bm.opacity")>.5 and not ev("TRS3D.TRD.bolt.bot.visible"))
    if SHOTS: ev(CLR); pg.screenshot(path='dyn_trs_bolt.png'); fs.append('dyn_trs_bolt.png')
    ev("TRS3D.TRD.bon.t=TRS3D.TRD.bon.hold+.1"); pg.wait_for_timeout(1000)
    ok('4 then it finishes falling',ev("!TRS3D.TRD.bon||TRS3D.TRD.bolt.bot.visible"))
    ev("TRS3D.TRD.bon&&(TRS3D.TRD.bon.t=TRS3D.TRD.bon.hold+2)"); pg.wait_for_timeout(1000); ok('4b and fades out',not ev("TRS3D.TRD.bon"))
    ev("TRS3D.dynNow('train')"); pg.wait_for_function("!!TRS3D.TRD.ton",timeout=30000); ev("TRS3D.TRD.ton.t=40"); pg.wait_for_timeout(1200)
    ok('5 the old train comes across the horizon now and then',ev("(()=>{let g=null; return TRS3D.TRD.tr&&TRS3D.TRD.tr.fade.some(f=>f.m.opacity>.3);})()"))
    if SHOTS: ev("Object.assign(TRS3D.P,{x:0,y:30,z:-600,yaw:Math.PI,pitch:.02})"); ev("TRS3D.TRD.ton.t=42"); ev(CLR); pg.wait_for_timeout(1500); pg.screenshot(path='dyn_trs_train.png'); fs.append('dyn_trs_train.png')
    ev("TRS3D.TRD.ton.t=86"); pg.wait_for_timeout(800); ok('6 then it is gone again',not ev("TRS3D.TRD.ton"))
    ok('7 no errors',not errs,errs[:3])
    if SHOTS and fs:
        ims=[Image.open(x).resize((640,360)) for x in fs]; S=Image.new('RGB',(640*len(ims),360)); [S.paste(im,(i*640,0)) for i,im in enumerate(ims)]; S.save('dyn_trs.png')
    print('SUMMARY',sum(1 for r in R if r[1]),'/',len(R)); b.close()
