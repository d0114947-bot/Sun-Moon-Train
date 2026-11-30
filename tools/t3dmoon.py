from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    pg=b.new_page(viewport={'width':1280,'height':720}); ev=pg.evaluate; W=pg.wait_for_timeout; errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.add_init_script("window.ACT1_TEST=true; window.SL3D_TEST=true; window.ACT1_SPEED=5")
    pg.goto('http://127.0.0.1:8766/'); W(800); pg.click('#ms-work'); W(1500); pg.click('#ms-new')
    pg.wait_for_function("SL3D.ready",timeout=60000); pg.wait_for_function("ACT1._dbg().stage==='tut'&&!ACT1._dbg().lock",timeout=90000)
    def put(x,y,z,yaw=0,pitch=0,w=1500): ev(f"Object.assign(ACT1.api.P,{{x:{x},y:{y},z:{z},yaw:{yaw},pitch:{pitch},vx:0,vy:0,vz:0}})"); W(w)
    put(200,-40,845,3.6,.25); pg.screenshot(path='m_fall_a.png'); W(3000); pg.screenshot(path='m_fall_b.png')
    ev("state.world=Object.assign(state.world||{},{dimension:'moon'})"); put(0,8,0,0,0,4000); pg.screenshot(path='m_moon_start.png')
    put(0,40,200,0,-.35,1500); pg.screenshot(path='m_moon_down.png')
    put(200,-40,845,3.6,.25); pg.screenshot(path='m_moon_fall.png')
    print('errors',errs[:3]); b.close()
