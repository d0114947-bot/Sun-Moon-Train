# 上車之後（2026-12-05）：不介紹車、四處走走、驚喜遇到曦淵、一個一個問、晶盤叫醒車廂、索拉水母在棲息車廂
from playwright.sync_api import sync_playwright
S='/tmp/claude-0/-home-claude/abce22cd-6235-5141-b5ff-f91aa22653ed/scratchpad'
def ok(n,c,x=''): print(('PASS ' if c else 'FAIL ')+n,'' if c else x,flush=True)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader'])
    pg=b.new_page(viewport={'width':1280,'height':720}); ev=pg.evaluate; W=pg.wait_for_timeout; errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.add_init_script("window.ACT1_TEST=true; window.XY_FAST=true")
    def until(js,ms=20000):
        try: pg.wait_for_function(js,timeout=ms); return True
        except Exception: return False
    def adv(n=60):
        seen=''
        for _ in range(n):
            if ev("!!document.querySelector('#layer .dlg')"):
                seen+=ev("document.querySelector('#layer .dlg').innerText")+'|'
                if ev("!!document.querySelector('#layer .dlg .chs button')"): ev("document.querySelector('#layer .dlg .chs button').click()"); W(700)
                else: ev("document.querySelector('#layer .dlg .box')?.click()"); W(90); ev("document.querySelector('#layer .dlg .box')?.click()"); W(150)
            elif ev("!!document.querySelector('#layer .cine')"): ev("document.querySelector('#layer .cine').click()"); W(200)
            elif ev("!!document.querySelector('#layer .ov.board #hi')"): ev("document.querySelector('#layer .ov.board #hi').click()"); W(300)
            else: break
        return seen
    def talk(quiet=3000,total=30000):
        out=''; idle=0; t=0
        while t<total and idle<quiet:
            if ev("!!document.querySelector('#layer .dlg,#layer .cine,#layer .ov.board')"): out+=adv(); idle=0
            else: W(250); idle+=250; t+=250
        return out
    pg.goto('http://127.0.0.1:8766/'); W(900)
    ev("ACT1.active()&&ACT1.exit();closeAll();document.querySelector('#mainscreen')?.remove();state=freshState();normalizeState();state.chapter='act1';state.act1={stage:'free',ended:true,tut:6};state.world={location:'sleeping_land',dimension:'unresolved'};state.act2={completed:true};state.act3={trainSeen:true,obs:['carving'],entered:true,introduced:false,canDepart:false,inForest:true};state.currentCarriage='habitat';state.currentPhase='docked';state.currentLocation='dawnForest';state.visitedLocations=['dawnForest'];state.introDone=true;save();RUNNING=true;render();act3TrainIntro()")
    s=talk(2500,20000)
    ok('B1 no inscription introducing the train', '庇護所' not in s and '古老的文字' not in s, s[:200])
    ok('B2 the spirit just looks around', '四處走走' in s and ev("state.act3.look"))
    ok('B3 goal: walk around', '走走' in ev("goalNow().t"))
    ev("state.currentCarriage='memory';render()"); W(1500); s=talk(1500,6000)
    ok('B4 next carriage: no carriage introduction, no call yet', not ev("state.act3.xyCall") and s=='', s[:200])
    ev("state.currentCarriage='nature';render()"); W(1500); s=talk(2000,20000)
    ok('B5 after walking a little: a voice — another life! — called to the cab', ev("state.act3.xyCall") and '別的生命' in s and '駕駛室' in s and '想問' in s, s)
    ok('B6 goal: 往車頭走', ev("goalNow().t")=='往車頭走')
    ev("goalPoint()"); W(900); lab=ev("(document.querySelector('.garr span')||{}).textContent||''")
    ok('B7 guide arrow says just 往車頭走 (short), rococo arrow', lab=='往車頭走' and ev("!!document.querySelector('.garr svg.roc')"), lab)
    pg.screenshot(path='pro_arrow.png'); ev("garrClear()")
    ev("state.currentCarriage='cab';render()"); W(1200)
    asked=[]
    for _ in range(80):
        if ev("!!document.querySelector('#layer .xy-ask .chs button')"):
            n=ev("document.querySelectorAll('#layer .xy-ask .chs button').length"); asked.append(n); pg.screenshot(path='pro_ask.png') if n==5 else None
            ev("document.querySelector('#layer .xy-ask .chs button').click()"); W(500)
        elif ev("!!document.querySelector('#layer .dlg')"): ev("document.querySelector('#layer .dlg .box')?.click()"); W(90); ev("document.querySelector('#layer .dlg .box')?.click()"); W(150)
        else:
            W(500)
            if ev("state.act3.xyAsked&&!document.querySelector('#layer .dlg')"): break
    ok('C1 meets 曦淵 and asks the questions one by one (5 → 1)', asked[:5]==[5,4,3,2,1], asked)
    ok('C2 then: put your hand on the disc', ev("state.act3.xyAsked") and ev("goalNow().t")=='把手放上控制晶盤')
    ok('C3 not introduced / train not awake yet', not ev("state.act3.introduced"))
    ok('C4 the disc shows the badge', ev("!!document.querySelector('#scene [data-hs=\"cab-disc\"] .step')"))
    ev("hsClick('cab-disc',document.querySelector('[data-hs=\"cab-disc\"]')||document.body)"); W(400)
    bb=ev("(()=>{const m=document.querySelector('.xy-map.wake'); if(!m) return null; const r=m.getBoundingClientRect(); return [r.left+r.width/2,r.top+r.height/2,getComputedStyle(m.querySelector('.xy-car span')).display]})()")
    ok('D1 the little train is in the middle of the screen, no names', bb and abs(bb[0]-640)<40 and abs(bb[1]-360)<60 and bb[2]=='none', bb)
    ok('D2 no black screen', not ev("!!document.querySelector('#layer .cine')"))
    W(500); pg.screenshot(path='pro_wake.png')
    ok('D3 cars light up one by one', until("document.querySelectorAll('.xy-map.wake .xy-car.lit').length>=3",8000))
    s=talk(2500,30000)
    ok('D4 woke; 曦淵 notices a light in the habitat', ev("state.act3.introduced") and '棲息車廂' in s, s[-200:])
    ok('D5 goal: go to the habitat', '棲息車廂' in ev("goalNow().t"))
    W(3000); ok('E1 索拉水母 does not appear in the cab', not ev("state.act5&&state.act5.boarded"))
    ev("state.currentCarriage='habitat';render()"); W(800); s=talk(3000,40000); s+=talk(3000,30000)
    ok('E2 in the habitat: it drifts in and boards', ev("state.act5.boarded") and ev("state.passengers.sola&&state.passengers.sola.aboard"))
    ok('E3 its name is 索拉水母', ev("PASSENGERS.sola.name")=='索拉水母')
    ok('E4 wish: go tell 曦淵', ev("state.act5.done") and '告訴曦淵' in s, s[-200:])
    ev("state.currentCarriage='cab';render()"); W(800); talk(1500,6000)
    ev("hsClick('cab-disc',document.querySelector('[data-hs=\"cab-disc\"]')||document.body)"); s=''; black=False
    for _ in range(60):
        if ev("!!document.querySelector('#layer .cine:not(.clear)')"): black=True
        s+=talk(1500,5000)
        if ev("state.act6&&state.act6.woke&&!document.querySelector('#layer .dlg,#layer .cine')"): break
    ok('F1 the wish goes into the disc; ready for the first trip', ev("state.act6.woke") and '界染度' in s, s[-200:])
    ok('F2 no black screen there either', not black)
    ok('Z no page errors', not errs, errs[:3])
    b.close()
