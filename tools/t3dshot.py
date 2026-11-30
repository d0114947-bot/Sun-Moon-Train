from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    pg=b.new_page(viewport={'width':1280,'height':720}); ev=pg.evaluate; W=pg.wait_for_timeout
    pg.add_init_script("window.ACT1_TEST=true; window.SL3D_TEST=true; window.ACT1_SPEED=5")
    pg.goto('http://127.0.0.1:8766/'); W(800); pg.click('#ms-work'); W(1500); pg.click('#ms-new')
    pg.wait_for_function("SL3D.ready",timeout=60000); pg.wait_for_function("ACT1._dbg().stage==='tut'&&!ACT1._dbg().lock",timeout=90000)
    ev("Object.assign(ACT1.api.P,{x:200,y:-40,z:845,yaw:3.6,pitch:.25,vx:0,vy:0,vz:0})"); W(1500)
    pg.screenshot(path='s3d_outside.png'); b.close()
