"""星河浮島的動態：彗星、浮島剝落、星河光浪"""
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
    pg.add_init_script("window.SI3D_TEST=true;window.LOCK_TEST=1"); pg.goto('http://127.0.0.1:8766/'); pg.wait_for_timeout(900); ev=pg.evaluate
    ev(BASE.replace("'timeriftSea'","'starIslands'")+"state.currentPhase='outside';state.currentCarriage='cab';save();PANO.active=null;RUNNING=true;render()")
    pg.wait_for_function("SI3D.ready||SI3D.failed",timeout=180000); pg.wait_for_timeout(2500); ev(CLR)
    ok('0 ready, dynamics built',ev("SI3D.ready&&!!SI3D.SID.com&&!!SI3D.SID.wave"))
    fs=[]
    ev("SI3D.dynNow('comet')"); pg.wait_for_function("!!SI3D.SID.con",timeout=30000); ev("SI3D.SID.con.t=30"); pg.wait_for_timeout(1500)
    d=ev("(()=>{const O=SI3D.SID.con; const d=O.A.clone().lerp(O.B,O.t/O.dur).normalize(); return [d.x,d.y,d.z];})()")
    ev(f"Object.assign(SI3D.P,{{yaw:Math.atan2({d[0]},{d[2]}),pitch:Math.min(.85,Math.asin({d[1]})*.9)}})"); pg.wait_for_timeout(1500)
    ok('1 comet crosses the sky (head + two tails visible)',ev("SI3D.SID.com.head.visible&&SI3D.SID.com.tA.visible&&SI3D.SID.com.tB.visible"))
    if SHOTS: ev(CLR); pg.screenshot(path='dyn_si_comet.png'); fs.append('dyn_si_comet.png')
    ev("SI3D.SID.con.t=SI3D.SID.con.dur"); pg.wait_for_timeout(800); ok('2 comet ends',not ev("SI3D.SID.con"))
    ev("Object.assign(SI3D.P,{x:200,y:300,z:1200,vx:0,vy:0,vz:0})"); pg.wait_for_timeout(500); ev("SI3D.dynNow('chunk')"); pg.wait_for_function("!!SI3D.SID.kon",timeout=30000)
    ok('3 a piece breaks off an island',ev("!!SI3D.SID.kon.m.parent"))
    ev("SI3D.SID.kon.t=9"); pg.wait_for_timeout(1200)
    if SHOTS:
        q=ev("SI3D.SID.kon.m.position.toArray()"); ev(f"(()=>{{const q={q}; const K=SI3D.SID.kon, o=K.out; Object.assign(SI3D.P,{{x:q[0]+o.x*170-o.z*60,y:q[1]+30,z:q[2]+o.z*170+o.x*60,yaw:Math.atan2(-o.x*170+o.z*60,-o.z*170-o.x*60),pitch:-.12,vx:0,vy:0,vz:0}});}})()"); ev(CLR); pg.wait_for_timeout(2500); pg.screenshot(path='dyn_si_chunk.png'); fs.append('dyn_si_chunk.png')
    ok('4 it drifts away from where it was',ev("SI3D.SID.kon.m.position.distanceTo(SI3D.SID.kon.p0)")>10)
    ev("SI3D.SID.kon.t=48.5"); pg.wait_for_timeout(1000); ok('5 and is cleaned up',not ev("SI3D.SID.kon"))
    ev("SI3D.dynNow('wave')"); pg.wait_for_function("!!SI3D.SID.won",timeout=30000); ev("SI3D.SID.won.t=6"); pg.wait_for_timeout(1200)
    ok('6 a light wave travels down the star river',ev("SI3D.SID.wave.W[0].visible"))
    if SHOTS:
        q=ev("SI3D.SID.wave.W[13].position.toArray()"); ev(f"(()=>{{const q={q}; Object.assign(SI3D.P,{{x:q[0]+10,y:q[1]+90,z:q[2]-160,yaw:0,pitch:-.45,vx:0,vy:0,vz:0}});}})()"); ev(CLR); pg.wait_for_timeout(2500); pg.screenshot(path='dyn_si_wave.png'); fs.append('dyn_si_wave.png')
    ok('7 no errors',not errs,errs[:3])
    if SHOTS and fs:
        ims=[Image.open(x).resize((640,360)) for x in fs]; S=Image.new('RGB',(640*len(ims),360)); [S.paste(im,(i*640,0)) for i,im in enumerate(ims)]; S.save('dyn_si.png')
    print('SUMMARY',sum(1 for r in R if r[1]),'/',len(R)); b.close()
