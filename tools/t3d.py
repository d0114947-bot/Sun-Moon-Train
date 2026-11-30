from playwright.sync_api import sync_playwright
import sys
R=[]
def ok(n,c,x=''): R.append(c); print(('PASS ' if c else 'FAIL ')+n,'' if c else x, flush=True)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    pg=b.new_page(viewport={'width':1280,'height':720}); ev=pg.evaluate; W=pg.wait_for_timeout; errs=[]; logs=[]
    pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('console',lambda m:logs.append(m.text))
    pg.add_init_script("window.ACT1_TEST=true; window.SL3D_TEST=true; window.ACT1_SPEED=5")
    pg.goto('http://127.0.0.1:8766/'); W(800)
    pg.click('#ms-work'); W(1500); pg.click('#ms-new'); W(600)
    try: pg.wait_for_function("SL3D.ready||SL3D.failed",timeout=60000)
    except Exception: pass
    ok('S1 three.js loaded, 3D ready',ev("SL3D.ready"),[l for l in logs if '3D' in l or 'rror' in l][:5])
    ok('S2 webgl canvas inside #act1, under the 2D canvas',ev("!!document.querySelector('#act1 > canvas.a1-3d') && document.querySelector('#act1').firstElementChild.classList.contains('a1-3d')"))
    pg.wait_for_function("ACT1._dbg().fade<.05",timeout=90000); W(1500)
    pg.screenshot(path='s3d_wake.png')
    def put(x,y,z,yaw=0,pitch=0):
        ev(f"Object.assign(ACT1.api.P,{{x:{x},y:{y},z:{z},yaw:{yaw},pitch:{pitch},vx:0,vy:0,vz:0}})"); W(1200)
    pg.wait_for_function("ACT1._dbg().stage==='tut'&&!ACT1._dbg().lock",timeout=90000)
    put(0,8,0); pg.screenshot(path='s3d_start.png')
    put(0,30,520,0,-.25); pg.screenshot(path='s3d_edge.png')
    put(-200,-250,820,2.6,0); pg.screenshot(path='s3d_below.png')
    put(0,60,-300,3.1416,0); pg.screenshot(path='s3d_back.png')
    put(0,10,3000); P=ev("ACT1.api.P"); ok('B1 old far-away position is put back before the edge / inside bounds',P['z']<=850,P)
    put(0,-2000,700); P=ev("ACT1.api.P"); ok('B2 cannot fall below the end of the waterfall',P['y']>=-520,P)
    put(9000,10,0); P=ev("ACT1.api.P"); ok('B3 side wall',P['x']<=6000,P)
    put(0,2000,0); P=ev("ACT1.api.P"); ok('B4 ceiling',P['y']<=600,P)
    put(0,-100,640); pg.keyboard.down('s'); W(2500); pg.keyboard.up('s'); P=ev("ACT1.api.P"); ok('B5 below sea level, flying back cannot go into the cliff',P['z']>=603.9 and P['y']<0,P)
    put(0,-100,700); W(600); P=ev("ACT1.api.P"); ok('B6 past the edge the spirit can stay below the waterline',P['y']<-50,P)
    put(0,0.5,100); W(800); P=ev("ACT1.api.P"); ok('B7 over the ocean the water still lifts the spirit',P['y']>=1.39,P)
    ok('E no page errors',not errs,errs[:3])
    b.close()
print('ALL PASS' if all(R) else 'SOME FAIL')
