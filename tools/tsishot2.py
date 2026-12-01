from playwright.sync_api import sync_playwright
import math
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    pg=b.new_page(viewport={'width':1280,'height':720}); ev=pg.evaluate; W=pg.wait_for_timeout
    pg.add_init_script("window.SI3D_TEST=true; window.LOCK_TEST=1")
    pg.goto('http://127.0.0.1:8766/'); W(1000)
    ev("document.querySelector('#mainscreen,#mainscreen-out')?.remove();closeAll();state=freshState();state.introDone=true;state.prologueDone=true;state.act3={entered:true,canDepart:true};state.journeyCount=6;state.currentLocation='starIslands';state.visitedLocations=['dawnForest','starIslands'];state.carSeen=TRAIN.slice();state.annSeen='x';state.world=Object.assign(state.world||{},{dimension:'moon'});state.currentPhase='outside';save();PANO.active=null;RUNNING=true;render()")
    pg.wait_for_function("SI3D.ready",timeout=60000); W(2000); ev("closeAll();document.querySelectorAll('#layer .dlg,#layer .cine,#layer .ov').forEach(e=>e.remove())")
    def look(px,py,pz,tx,ty,tz,n):
        yaw=math.atan2(tx-px,tz-pz); pitch=math.atan2(ty-py,math.hypot(tx-px,tz-pz))
        ev(f"Object.assign(SI3D.P,{{x:{px},y:{py},z:{pz},yaw:{yaw},pitch:{pitch},vx:0,vy:0,vz:0}})"); W(1500); pg.screenshot(path=n)
    v=(-250,120,-250, 300,250,1400)
    look(*v,'si2_moon_wide.png')
    ev("SI3D.dimToggle()"); pg.wait_for_function("SI3D.dim.sun>.97",timeout=90000)
    look(*v,'si2_day_wide.png')
    look(-60,20,-40,150,30,500,'si2_day_low.png')
    b.close()
