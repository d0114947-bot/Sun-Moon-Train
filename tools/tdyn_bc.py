"""無界迴廊的動態：另一個你、側邊的門、樓梯重排"""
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
    pg.add_init_script("window.BC3D_TEST=true;window.LOCK_TEST=1"); pg.goto('http://127.0.0.1:8766/'); pg.wait_for_timeout(900); ev=pg.evaluate
    ev(BASE.replace("'timeriftSea'","'boundlessCorridor'")+"state.currentPhase='outside';state.currentCarriage='cab';save();PANO.active=null;RUNNING=true;render()")
    pg.wait_for_function("BC3D.ready||BC3D.failed",timeout=180000); pg.wait_for_timeout(2500); ev(CLR)
    ok('0 ready, dynamics built',ev("BC3D.ready&&!!BC3D.BCD.gh&&!!BC3D.BCD.door&&BC3D.BCD.st.steps.length===12"))
    fs=[]
    # 先在長廊裡飛一段，讓它記下路線
    ev("BC3D.BCD.rec=Array.from({length:120},(_,i)=>[Math.sin(i*.1)*5,6+Math.sin(i*.07)*3,200-i*1.2])")
    ev("Object.assign(BC3D.P,{x:0,y:6,z:150,yaw:Math.PI,pitch:0,vx:0,vy:0,vz:0})"); pg.wait_for_timeout(600)
    ev("BC3D.dynNow('ghost')"); pg.wait_for_function("!!BC3D.BCD.gon",timeout=30000); ev("BC3D.BCD.gon.t=3"); pg.wait_for_timeout(1500)
    gp=ev("BC3D.BCD.gh.g.position.toArray()"); ok('1 another you appears far down the corridor',ev("BC3D.BCD.gh.g.visible") and abs(gp[2]-150)>30,gp)
    if SHOTS: ev(CLR); pg.screenshot(path='dyn_bc_ghost.png'); fs.append('dyn_bc_ghost.png')
    ev(f"Object.assign(BC3D.P,{{x:{gp[0]},y:{gp[1]},z:{gp[2]}+6}})"); pg.wait_for_timeout(1500); ok('2 flying close: it scatters into light',ev("!!(BC3D.BCD.gon&&BC3D.BCD.gon.pop)") or not ev("BC3D.BCD.gon"))
    ev("Object.assign(BC3D.P,{x:0,y:6,z:150,yaw:Math.PI,pitch:0,vx:0,vy:0,vz:0})"); pg.wait_for_timeout(400)
    ev("BC3D.dynNow('door')"); pg.wait_for_function("!!BC3D.BCD.don",timeout=30000); ev("BC3D.BCD.don.t=3.5"); pg.wait_for_timeout(1500)
    ok('3 a side door opens with light and wind',ev("BC3D.BCD.door.dg.visible") and ev("BC3D.BCD.door.lp.material.opacity")>.3)
    ok('3b the corridor stone itself is not made transparent',not ev("(()=>{let t=false; const m=BC3D.BCD.st.steps[0].material; return m.transparent&&m.opacity<1;})()"))
    if SHOTS:
        z=ev("BC3D.BCD.don.z"); ev(f"Object.assign(BC3D.P,{{x:0,y:7,z:{z}+70,yaw:Math.PI,pitch:-.02}})"); ev("BC3D.BCD.don.t=3.5"); ev(CLR); pg.wait_for_timeout(1500); pg.screenshot(path='dyn_bc_door.png'); fs.append('dyn_bc_door.png')
    ev("BC3D.BCD.don.t=9.5"); pg.wait_for_timeout(800); ok('4 door closes and fades',not ev("BC3D.BCD.don") and not ev("BC3D.BCD.door.dg.visible"))
    o0=ev("BC3D.BCD.st.ori"); ev("BC3D.dynNow('stair')"); pg.wait_for_function("!!BC3D.BCD.son",timeout=30000); ev("BC3D.BCD.son.t=2"); pg.wait_for_timeout(1200)
    if SHOTS: ev("Object.assign(BC3D.P,{x:20,y:40,z:-10,yaw:Math.atan2(44,-60),pitch:-.08,vx:0,vy:0,vz:0})"); ev("BC3D.BCD.son.t=2"); ev(CLR); pg.wait_for_timeout(1500); pg.screenshot(path='dyn_bc_stair.png'); fs.append('dyn_bc_stair.png')
    ev("BC3D.BCD.son.t=6"); pg.wait_for_timeout(1000); ok('5 the staircase reassembles facing a new way',not ev("BC3D.BCD.son") and abs(ev("BC3D.BCD.st.ori")-o0)>1)
    ok('6 no errors',not errs,errs[:3])
    if SHOTS and fs:
        ims=[Image.open(x).resize((640,360)) for x in fs]; S=Image.new('RGB',(640*len(ims),360)); [S.paste(im,(i*640,0)) for i,im in enumerate(ims)]; S.save('dyn_bc.png')
    print('SUMMARY',sum(1 for r in R if r[1]),'/',len(R)); b.close()
