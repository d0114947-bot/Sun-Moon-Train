import sys
from playwright.sync_api import sync_playwright
from PIL import Image
tag=sys.argv[1]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    pg=b.new_page(viewport={'width':1280,'height':720}); ev=pg.evaluate; W=pg.wait_for_timeout; errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('console',lambda m:errs.append(m.text[:300]) if m.type=='error' and 'TUNNEL' not in m.text else None)
    pg.add_init_script("window.SI3D_TEST=true; window.LOCK_TEST=1"); pg.goto('http://127.0.0.1:8766/'); W(1000)
    base="document.querySelector('#mainscreen,#mainscreen-out')?.remove();closeAll();state=freshState();state.introDone=true;state.prologueDone=true;state.act3={entered:true,canDepart:true};state.journeyCount=6;state.currentLocation='starIslands';state.visitedLocations=['dawnForest','starIslands'];state.carSeen=TRAIN.slice();state.annSeen='x';state.storyFlags.metDragon=1;"
    ev(base+"state.currentPhase='docked';state.currentCarriage='habitat';save();PANO.active=null;RUNNING=true;render()"); W(800)
    ev("closeAll();document.querySelectorAll('#layer .dlg,#layer .cine,#announce').forEach(e=>e.remove());state.currentPhase='outside';render()")
    pg.wait_for_function("SI3D.ready||SI3D.failed",timeout=120000); W(3500)
    clr="closeAll();document.querySelectorAll('#layer .dlg,#layer .cine,#layer .ov,#announce,.toast').forEach(e=>e.remove())"
    ev(clr); P0=ev("({...SI3D.P})")
    views0=[("a",f"{{x:{P0['x']},y:{P0['y']},z:{P0['z']},yaw:{P0['yaw']},pitch:{P0['pitch']}}}"),
           ("b",f"{{x:{P0['x']},y:{P0['y']}+5,z:{P0['z']},yaw:{P0['yaw']},pitch:.55}}"),
           ("c","(()=>{const I=SI3D_LAYOUT.isl[SI3D_LAYOUT.main];return {x:I[0]+60,y:I[1]+60,z:I[2]+160,yaw:Math.PI+.35,pitch:-.2};})()"),
           ("d","{x:-1200,y:-170,z:600,yaw:.6,pitch:.15}")]
    views=[("c",views0[2][1]),("t","(()=>{const I=SI3D_LAYOUT.isl[SI3D_LAYOUT.main];const c=SI3D_LAYOUT.can.reduce((b,c)=>Math.hypot(c[0]-I[0],c[2]-I[2])<Math.hypot(b[0]-I[0],b[2]-I[2])?c:b);return {x:c[0]+45,y:c[1]-18,z:c[2]+45,yaw:Math.atan2(-45,-45),pitch:.18};})()")]
    shots=[]
    for side in ['a','b']:
        if side=='b':
            ev("SI3D.dimToggle()"); W(7000); ev(clr)
        for n,v in views:
            ev(f"Object.assign(SI3D.P,{v},{{vx:0,vy:0,vz:0}})"); W(3500); ev(clr); f=f'ss_{tag}_{side}_{n}.png'; pg.screenshot(path=f); shots.append(f)
    print('errs',errs[:3])
    ims=[Image.open(f).resize((640,360)) for f in shots]
    S2=Image.new('RGB',(1280,720)); [S2.paste(im,((i%2)*640,(i//2)*360)) for i,im in enumerate(ims)]; S2.save(f'st_{tag}.png')
    b.close()
