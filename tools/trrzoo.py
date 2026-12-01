from playwright.sync_api import sync_playwright
import math
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    pg=b.new_page(viewport={'width':1280,'height':720}); ev=pg.evaluate; W=pg.wait_for_timeout
    pg.add_init_script("window.RR3D_TEST=true; window.LOCK_TEST=1")
    pg.goto('http://127.0.0.1:8766/'); W(1000)
    ev("document.querySelector('#mainscreen,#mainscreen-out')?.remove();closeAll();state=freshState();state.introDone=true;state.prologueDone=true;state.act3={entered:true,canDepart:true};state.journeyCount=9;state.currentLocation='reverseRealm';state.visitedLocations=['dawnForest','starIslands','reverseRealm'];state.carSeen=TRAIN.slice();state.annSeen='x';state.currentPhase='outside';save();PANO.active=null;RUNNING=true;render()")
    pg.wait_for_function("RR3D.ready",timeout=60000); W(2000); ev("closeAll();document.querySelectorAll('#layer .dlg,#layer .cine,#layer .ov').forEach(e=>e.remove())")
    def look(px,py,pz,tx,ty,tz,n):
        yaw=math.atan2(tx-px,tz-pz); pitch=math.atan2(ty-py,math.hypot(tx-px,tz-pz))
        ev(f"Object.assign(RR3D.P,{{x:{px},y:{py},z:{pz},yaw:{yaw},pitch:{pitch},vx:0,vy:0,vz:0}})"); W(1200); pg.screenshot(path=n)
    walk=ev("RR3D.zoo.walk")
    for kind in ['rabbit','fox','deer']:
        w=[a for a in walk if a[3]==kind][0]
        look(w[0]-30,w[2]+6,w[1]-30,w[0],w[2]+1,w[1],'zoo_'+kind+'.png')
    ev("RR3D.dimToggle()"); pg.wait_for_function("RR3D.zoo.moon>.97",timeout=90000)
    S=ev("RR3D_LAYOUT.start")
    look(S[0],S[1]+60,S[2]-40,S[0]+100,S[1]+160,S[2]+500,'zoo_moon_sky.png')
    look(S[0]+60,S[1]+20,S[2]+120,S[0]+200,S[1]+40,S[2]+500,'zoo_moon_low.png')
    b.close()
