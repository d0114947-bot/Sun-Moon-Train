from playwright.sync_api import sync_playwright
R=[]
def ok(n,c,x=''): R.append(c); print(('PASS ' if c else 'FAIL ')+n,'' if c else x, flush=True)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    pg=b.new_page(viewport={'width':1280,'height':720}); ev=pg.evaluate; W=pg.wait_for_timeout; errs=[]; logs=[]
    pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('console',lambda m:logs.append(m.text[:400]) if m.type in('error','warning') and 'TUNNEL' not in m.text and 'GPU stall' not in m.text else None)
    pg.add_init_script("window.SI3D_TEST=true; window.LOCK_TEST=1")
    pg.goto('http://127.0.0.1:8766/'); W(1000)
    base="document.querySelector('#mainscreen,#mainscreen-out')?.remove();closeAll();state=freshState();state.introDone=true;state.prologueDone=true;state.act3={entered:true,canDepart:true};state.journeyCount=6;state.currentLocation='starIslands';state.visitedLocations=['dawnForest','starIslands'];state.carSeen=TRAIN.slice();state.annSeen='x';state.storyFlags.metDragon=1;"
    ev(base+"state.currentPhase='docked';state.currentCarriage='habitat';save();PANO.active=null;RUNNING=true;render()"); W(800)
    ok('A1 no 3D while inside the train',not ev("SI3D.on()"))
    ev("closeAll();document.querySelectorAll('#layer .dlg,#layer .cine,#announce').forEach(e=>e.remove());state.currentPhase='outside';render()"); W(500)
    ok('A2 3D overlay opens when outside at the star islands',ev("SI3D.on()"))
    pg.wait_for_function("SI3D.ready||SI3D.failed",timeout=60000); W(2500)
    ok('A3 three.js scene ready',ev("SI3D.ready&&!!document.querySelector('.si3d canvas.si-cv')"),logs[:4])
    ids=ev("hsList('out:starIslands').filter(h=>!h.readout).map(h=>h.id).sort()"); mk=ev("SI3D.marks.map(m=>m.id).sort()")
    ok('A4 every outside hotspot has a 3D marker',ids==mk,(ids,mk))
    pg.screenshot(path='si_start.png')
    z=ev("SI3D.zoo"); ok('Z1 islands have hills/peaks/valleys/ridges, debris and jumping/flying creatures',set(z['kinds'])>={'hill','peak','valley','ridge'} and len(z['gaz'])>=10 and z['hop']>=15 and z['flock']>=4 and z['dfly']>=20 and z['rays']>=4 and z['debris']>200,z)
    ev("SI3D._jumpSoon()")
    try: pg.wait_for_function("SI3D.zoo.gaz.some(g=>g[3])",timeout=90000); jumped=True
    except Exception: jumped=False
    ok('Z2 a crystal gazelle leaps between islands',jumped)
    mt=ev("SI3D.maxTop()"); ok('Z3 some mountains are very tall, but still under the ceiling',650<mt<1450,mt)
    d0=ev("SI3D.dim"); pg.keyboard.press('m')
    try: pg.wait_for_function(f"Math.abs(SI3D.dim.sun-{1-d0['target']})<.03",timeout=90000)
    except Exception: pass
    d1=ev("SI3D.dim"); ok('W1 M switches between 日界 (white) and 月界',d1['target']==1-d0['target'] and abs(d1['sun']-d1['target'])<.03,(d0,d1))
    if d1['target']==1: pg.keyboard.press('m'); pg.wait_for_function("SI3D.dim.sun<.03",timeout=90000)
    # 往前飛：按 W 不會回列車
    pg.keyboard.down('w'); W(1500); pg.keyboard.up('w'); W(300)
    ok('B1 W flies (does not go back to the train)',ev("state.currentPhase")=='outside' and ev("SI3D.on()"))
    P=ev("SI3D.P"); ok('B2 the spirit moved',abs(P['z']-ev("SI3D_LAYOUT.train[2]+8"))>5 or abs(P['x']-ev("SI3D_LAYOUT.train[0]+16"))>5,P)
    pg.screenshot(path='si_fly.png')
    # 飛到一個採集點旁邊，按 E
    f=ev("(()=>{ const m=SI3D.marks.find(m=>m.id.startsWith('out-f0')); return m&&m.p; })()")
    if f:
        before=ev("JSON.stringify(state.forage&&state.forage.spots.map(s=>s.taken))")
        ev(f"Object.assign(SI3D.P,{{x:{f[0]}+3,y:{f[1]}+1,z:{f[2]}-3,vx:0,vy:0,vz:0}})"); W(900)
        ok('C1 near the forage spot the prompt appears',ev("!document.querySelector('.si-pr').hidden&&SI3D.near&&SI3D.near.id.startsWith('out-f')"),ev("SI3D.near&&SI3D.near.id"))
        pg.screenshot(path='si_near.png')
        pg.keyboard.press('e'); W(1200)
        after=ev("JSON.stringify(state.forage&&state.forage.spots.map(s=>s.taken))")
        ok('C2 pressing E takes the forage spot (original logic)',before!=after,(before,after))
        W(800); ok('C3 the taken spot\'s marker goes away',not any(m.startswith('out-f0') for m in ev("SI3D.marks.map(m=>m.id)")))
    else: ok('C0 forage marker exists',False)
    # 飛出邊界
    ev("Object.assign(SI3D.P,{x:99999,y:-9999,z:99999,vx:0,vy:0,vz:0})"); W(500); P=ev("SI3D.P")
    ok('D1 bounds hold (side / bottom at the star river)',P['x']<=3200 and P['y']>=-200 and P['z']<=7000,P)
    # 一直往前飛：被柔性邊界擋住
    ev("closeAll();document.querySelectorAll('#layer .dlg,#layer .cine,#layer .ov').forEach(e=>e.remove())"); W(300)
    ok('D0 no dialog blocks the flight controls',not ev("!!document.querySelector('#layer .dlg,#layer .cine,#layer .ov')"))
    ev("Object.assign(SI3D.P,{x:0,y:300,z:6500,yaw:0,pitch:0,vx:0,vy:0,vz:0})"); pg.keyboard.down('w'); pg.keyboard.down('Shift'); W(4000); pg.keyboard.up('Shift'); pg.keyboard.up('w'); P=ev("SI3D.P")
    ok('D3 flying forward forever stops at the boundary (and was really flying)',6500<P['z']<=6700,P)
    pg.screenshot(path='si_wall.png')
    # 一直往下降：停在星河上空
    ev("Object.assign(SI3D.P,{x:-1200,y:-170,z:600,yaw:0,pitch:0,vx:0,vy:-40,vz:0})"); pg.keyboard.down('c'); W(6000); pg.keyboard.up('c'); P=ev("SI3D.P")
    ok('D4 descending forever stops above the star river (and really went down)',-190<=P['y']<-170.5,P)
    pg.screenshot(path='si_floor.png')
    # 站在島上不會穿過去
    ev("Object.assign(SI3D.P,{x:SI3D_LAYOUT.isl[SI3D_LAYOUT.main][0],y:-30,z:SI3D_LAYOUT.isl[SI3D_LAYOUT.main][2]+5,vx:0,vy:0,vz:0})"); W(500); P=ev("SI3D.P")
    ok('D2 cannot be inside an island (pushed out on top)',P['y']>1,P)
    # 回列車（先把採集跳出的視窗關掉）
    ev("closeAll();document.querySelectorAll('#layer .dlg,#layer .cine').forEach(e=>e.remove())"); W(400)
    pg.keyboard.press('r'); W(1500)
    ok('E1 R goes back to the train (original back hotspot)',ev("state.currentPhase")=='docked',ev("state.currentPhase"))
    ok('E2 overlay closes inside the train',not ev("SI3D.on()"))
    # 同行乘客＋地點事件（索拉：浮島漂走的痕跡）
    ev("state.passengers.sola={stage:2,talks:2,records:[],aboard:true,left:false,boardedJourney:2,zone:PASSENGERS.sola.zone};state.discoveredLifeforms.push('sola');state.companion='sola';state.currentPhase='outside';render()"); W(1500)
    mk=ev("SI3D.marks.map(m=>m.id)")
    ok('G1 the companion and the place event have 3D markers',any(m.startswith('out-comp') for m in mk) and 'out-drift' in mk,mk)
    d=ev("SI3D.marks.find(m=>m.id==='out-drift').p")
    ev(f"Object.assign(SI3D.P,{{x:{d[0]}-4,y:{d[1]}+1,z:{d[2]},vx:0,vy:0,vz:0}})"); W(900)
    ok('G2 near the drift trace the prompt picks it over the companion',ev("SI3D.near&&SI3D.near.id")=='out-drift',ev("SI3D.near&&SI3D.near.id"))
    pg.screenshot(path='si_drift.png')
    pg.keyboard.press('e'); W(1500)
    ok('G3 E opens the original place event',ev("!!document.querySelector('#layer .dlg,#layer .cine,#layer .ov')") or 'sola' in (ev("state.places")or[]))
    ok('F no page errors',not errs,errs[:3])
    b.close()
print('ALL PASS' if all(R) else 'SOME FAIL')
