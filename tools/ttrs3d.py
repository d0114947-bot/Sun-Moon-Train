from playwright.sync_api import sync_playwright
import math
R=[]
def ok(n,c,x=''): R.append(c); print(('PASS ' if c else 'FAIL ')+n,'' if c else x, flush=True)
BASE="document.querySelector('#mainscreen,#mainscreen-out')?.remove();closeAll();state=freshState();state.introDone=true;state.prologueDone=true;state.act3={entered:true,canDepart:true};state.journeyCount=16;state.currentLocation='timeriftSea';state.visitedLocations=['dawnForest','starIslands','reverseRealm','boundlessCorridor','timeriftSea'];state.carSeen=TRAIN.slice();state.annSeen='x';state.storyFlags.metDragon=1;state.seedOpen=['seed_ancient_a','seed_ancient_b'];"
def drain(pg,ev,n=30):
    for _ in range(n):
        if not ev("!!document.querySelector('#layer .dlg')"): return
        pg.locator('#layer .dlg .box').last.click(); pg.wait_for_timeout(350)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    pg=b.new_page(viewport={'width':1280,'height':720}); ev=pg.evaluate; W=pg.wait_for_timeout; errs=[]; logs=[]
    pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('console',lambda m:logs.append(m.text[:400]) if m.type in('error','warning') and 'GPU stall' not in m.text else None)
    pg.add_init_script("window.TRS3D_TEST=true; window.LOCK_TEST=1")
    pg.goto('http://127.0.0.1:8766/'); W(1000)
    ev(BASE+"state.currentPhase='docked';state.currentCarriage='cab';save();PANO.active=null;RUNNING=true;render()"); W(800)
    ok('A0 the time-rift sea now has an outside (the cab door shows)',ev("hasOutside('timeriftSea')&&canOut()"),ev("[hasOutside('timeriftSea'),canOut(),hsList('cab').map(h=>h.id).join(','),state.currentCarriage,HS_SCENE()]"))
    ok('A1 no 3D while inside the train',not ev("TRS3D.on()"))
    ev("closeAll();document.querySelectorAll('#layer .dlg,#layer .cine,#announce').forEach(e=>e.remove());state.currentPhase='outside';render()"); W(500)
    ok('A2 3D overlay opens outside at the time-rift sea',ev("TRS3D.on()&&!SI3D.on()&&!RR3D.on()"))
    pg.wait_for_function("TRS3D.ready||TRS3D.failed",timeout=90000); W(2500)
    ok('A3 three.js scene ready',ev("TRS3D.ready&&!!document.querySelector('.trs3d canvas.si-cv')"),logs[:4])
    ids=ev("hsList('out:timeriftSea').filter(h=>!h.readout).map(h=>h.id).sort()"); mk=ev("TRS3D.marks.map(m=>m.id).sort()")
    ok('A4 every outside hotspot has a 3D marker',ids==mk,(ids,mk))
    ok('A6 at the train the beam does not reach (must fly to the lighthouse)',not ev("TRS3D.beamHit()"))
    W(4000); ok('A7 a hint says to follow the lighthouse light',ev("document.body.innerText.includes('跟著')"))
    ok('A5 the lighthouse is marked important before the quest',ev("TRS3D.marks.some(m=>m.id==='out-lh-trs'&&m.st==='important')"))
    pg.screenshot(path='trs_start.png')
    ev("closeAll();document.querySelectorAll('#layer .dlg,#layer .cine,#layer .ov').forEach(e=>e.remove())")
    P0=ev("TRS3D.P"); pg.keyboard.down('w'); W(4000); pg.keyboard.up('w'); W(300); P1=ev("TRS3D.P")
    ok('B1 W flies',abs(P1['z']-P0['z'])+abs(P1['x']-P0['x'])>.8 and ev("state.currentPhase")=='outside',(P0,P1))
    ev("Object.assign(TRS3D.P,{x:300,y:5,z:-300,vx:0,vy:-20,vz:0})"); pg.keyboard.down('c'); W(6000); pg.keyboard.up('c'); P=ev("TRS3D.P")
    ok('B2 can dive under the sea now',P['y']<-1,P)
    W(1500); ok('B2b underwater view switches on (water fog / light shafts)',ev("TRS3D.uw")>.5,ev("TRS3D.uw"))
    pg.screenshot(path='trs_under.png')
    ev("Object.assign(TRS3D.P,{x:300,y:-9999,z:-300,vx:0,vy:-200,vz:0})"); W(800); P=ev("TRS3D.P")
    ok('B2c the seafloor is the bottom boundary (cannot sink forever)',P['y']>=-200 and P['y']>=ev("TRS3D.floorH(%f,%f)"%(P['x'],P['z']))+2.5,P)
    z=ev("TRS3D.zoo"); ok('B2d the sea life is all ocean creatures (jellyfish, fish schools, mantas, whales, turtles, flying fish)',all(z[k]>0 for k in ['jelly','school','manta','whale','turtle','flyfish']),z)
    ev("Object.assign(TRS3D.P,{x:-200,y:-120,z:-700,vx:0,vy:0,vz:0});TRS3D.P.pitch=.1"); W(2500); pg.screenshot(path='trs_under2.png')
    ev("Object.assign(TRS3D.P,{x:-40,y:15,z:230,vx:0,vy:0,vz:0})"); W(800)
    ev("Object.assign(TRS3D.P,{x:99999,y:99999,z:-99999,vx:0,vy:0,vz:0})"); W(500); P=ev("TRS3D.P")
    ok('B3 bounds hold (side / top)',P['x']<=1300 and P['y']<=650 and P['z']>=-2000,P)
    ev("closeAll();document.querySelectorAll('#layer .dlg,#layer .cine,#layer .ov').forEach(e=>e.remove())")
    # 燈塔的光 → 海裂開
    ok('Q0 quest not done yet',not ev("TRS_Q.done()"))
    pg.wait_for_function("TRS3D.Q.st==='idle'&&TRS3D.Q.cool<=0",timeout=150000); ev("TRS3D._litNeed(.15);TRS3D._toBeam()")
    try: pg.wait_for_function("TRS3D.lit>0||TRS3D.Q.st==='open'",timeout=120000); litseen=True
    except Exception: litseen=False
    ok('Q0b entering the light shows a progress bar first (stay in the light)',litseen and ev("TRS3D.Q.st==='open'||(!document.querySelector('.trs-q').hidden&&document.querySelector('.trs-qt').textContent.includes('燈塔'))"),ev("[TRS3D.lit,TRS3D.Q]"))
    try: pg.wait_for_function("TRS3D.Q.st==='open'",timeout=120000); opened=True
    except Exception: opened=False
    ok('Q1 standing in the lighthouse beam cracks the sea open',opened,ev("[TRS3D.Q,TRS3D.beamHit(),TRS3D.P,TRS3D.T]"))
    if not opened: ev("TRS3D._open()")
    ok('Q2 the quest banner tells the task has started',ev("!document.querySelector('.trs-q').hidden&&document.querySelector('.trs-qt').textContent.includes('小任務')"))
    pg.wait_for_function("TRS3D.Q.open>.75",timeout=120000)
    ev("TRS3D._need(.6);TRS3D._lookEye()"); W(1500)
    pg.screenshot(path='trs_crack.png')
    try: pg.wait_for_function("TRS3D.Q.seen||TRS3D.Q.st!=='open'",timeout=60000); seen=True
    except Exception: seen=False
    ok('Q3 the silver-eyed shadow is in view and being recorded',seen,ev("TRS3D.Q"))
    pg.screenshot(path='trs_rec.png')
    for _ in range(40):
        if ev("TRS3D.Q.st!=='open'"): break
        ev("TRS3D._lookEye()"); W(1500)
    ok('Q4 recording finishes → the seed rises',ev("TRS3D.Q.st")in('rise','close','idle'),ev("TRS3D.Q"))
    try: pg.wait_for_function("!!document.querySelector('#layer .dlg')||TRS_Q.done()",timeout=150000)
    except Exception: pass
    drain(pg,ev)
    ok('Q5 the deep-sea seed gives the 暮種 clue (one time)',ev("TRS_Q.done()&&sq('c')===2&&!seedOpen('seed_ancient_c')"),ev("[state.storyFlags.trsDeep,sq('c')]"))
    ok('Q6 the journal records the sighting and the clue',ev("JSON.stringify(state.journal||state.log||'')").count('銀瞳長肢獸')>=1)
    n0=ev("JSON.stringify(state.journal||state.log||'').split('暮種的影子').length")
    ev("TRS3D._open()"); W(3000); drain(pg,ev)
    n1=ev("JSON.stringify(state.journal||state.log||'').split('暮種的影子').length")
    ok('Q7 the beam can crack the sea again, but the reward never repeats',n0==n1 and ev("TRS3D.Q.st")!='rise',(n0,n1,ev("TRS3D.Q")))
    z=ev("TRS3D.zoo"); ok('R1 the seafloor has an ecosystem (rocks, reefs, crabs, reef fish)',z['rocks']>20 and z['reef']>=9 and z['crab']>0 and z['school']>6,z)
    ev("Object.assign(TRS3D.P,{x:-60,y:TRS3D.floorH(-60,230)+14,z:230,vx:0,vy:0,vz:0});TRS3D.P.pitch=-.25;TRS3D.P.yaw=Math.PI"); W(3000); pg.screenshot(path='trs_reef.png')
    ev("Object.assign(TRS3D.P,{x:260,y:TRS3D.floorH(260,-180)+10,z:-180,vx:0,vy:0,vz:0});TRS3D.P.pitch=-.2;TRS3D.P.yaw=Math.PI"); W(3000); pg.screenshot(path='trs_reef2.png')
    ok('Z0 no page errors',not errs,errs[:3])
    ok('Z1 every 3D shader compiles',not any('Shader Error' in l for l in logs),[l[:300] for l in logs if 'Shader Error' in l][:2])
    b.close()
    # 插畫畫面（3D 不開）：在燈塔岩那裡整段用對話完成
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    pg=b.new_page(viewport={'width':1280,'height':720}); ev=pg.evaluate; W=pg.wait_for_timeout; errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.add_init_script("window.LOCK_TEST=1"); pg.goto('http://127.0.0.1:8766/'); W(1000)
    ev(BASE+"state.currentPhase='outside';state.currentCarriage='cab';save();PANO.active=null;RUNNING=true;render()"); W(800)
    ev("closeAll();document.querySelectorAll('#layer .dlg,#layer .cine,#announce').forEach(e=>e.remove())")
    ok('E1 without 3D the illustrated outside scene shows the new hotspots',not ev("TRS3D.on()") and ev("['out-lh-trs','out-wave-trs','out-train-trs','out-rift-trs','out-back-trs'].every(i=>!!document.querySelector('#scene [data-hs=\"'+i+'\"]'))"))
    pg.screenshot(path='trs_2d.png')
    ev("document.querySelector('#scene [data-hs=\"out-lh-trs\"]').click()"); W(800); drain(pg,ev,40)
    ok('E2 the 2D fallback runs the whole deep-sea event and gives the clue',ev("TRS_Q.done()&&sq('c')===2"),ev("[state.storyFlags.trsDeep,sq('c')]"))
    ev("closeAll();document.querySelector('#scene [data-hs=\"out-wave-trs\"]').click()"); W(600)
    ok('E3 the frozen-wave hotspot shows its text',ev("document.body.innerText.includes('停在半空中')"))
    ev("closeAll();state.companion='silvereye';render()"); W(500); ev("compTalk()"); W(500)
    ok('E4 companions have a line for the time-rift sea',ev("(document.querySelector('#layer .dlg .tx')||{}).textContent||''").find('裂縫')>=0)
    ok('E5 no page errors',not errs,errs[:3])
    b.close()
print('ALL PASS' if all(R) else 'SOME FAIL')
