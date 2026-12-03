from playwright.sync_api import sync_playwright
import sys
tag=sys.argv[1]
BASE="document.querySelector('#mainscreen,#mainscreen-out')?.remove();closeAll();state=freshState();state.introDone=true;state.prologueDone=true;state.act3={entered:true,canDepart:true};state.journeyCount=8;state.currentLocation='dawnForest';state.visitedLocations=['dawnForest'];state.carSeen=TRAIN.slice();state.annSeen='x';state.currentPhase='outside';state.currentCarriage='cab';state.world=state.world||{};state.world.dimension='sun';save();PANO.active=null;RUNNING=true;render();"
V=[('path',"{x:-50,y:8,z:95,yaw:2.75,pitch:-.25}"),('path2',"{x:-82,y:4,z:150,yaw:2.8,pitch:-.18}"),('pathtop',"{x:-60,y:30,z:80,yaw:2.8,pitch:-.7}"),('moon',"{x:-50,y:8,z:95,yaw:2.75,pitch:-.25}")]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    pg=b.new_page(viewport={'width':1280,'height':720}); ev=pg.evaluate; W=pg.wait_for_timeout
    pg.add_init_script("window.DF3D_TEST=true;window.LOCK_TEST=1"); pg.goto('http://127.0.0.1:8766/'); W(1000)
    ev(BASE); pg.wait_for_function("DF3D.ready||DF3D.failed",timeout=150000); W(2000)
    ev("closeAll();document.querySelectorAll('#layer .dlg,#layer .cine,#announce,.toast,.si-lbs').forEach(e=>e.remove())")
    for n,v in V:
        if n=='moon': ev("DF3D.dimToggle()"); W(8000)
        ev(f"Object.assign(DF3D.P,{v},{{vx:0,vy:0,vz:0}})"); W(7000); pg.screenshot(path=f'dfp_{tag}_{n}.png')
    b.close()
from PIL import Image
ims=[Image.open(f'dfp_{tag}_{n}.png').resize((640,360)) for n,_ in V]
c=Image.new('RGB',(1280,720)); [c.paste(im,((i%2)*640,(i//2)*360)) for i,im in enumerate(ims)]; c.save(f'dfp_{tag}.png')
