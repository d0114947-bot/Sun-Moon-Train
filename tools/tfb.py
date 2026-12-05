"""2026-12-05 回饋：值勤號碼連續、…"""
from playwright.sync_api import sync_playwright
R=[]; ok=lambda n,c,x='': (R.append((n,bool(c))),print(('PASS ' if c else 'FAIL ')+n,'' if c else x,flush=True))
B0="document.querySelector('#mainscreen,#mainscreen-out')?.remove();closeAll();state=freshState();state.introDone=true;state.prologueDone=true;state.act3={entered:true,canDepart:true,introduced:true,xyMet:1};state.carSeen=TRAIN.slice();state.annSeen='x';state.storyFlags.metDragon=1;state.storyFlags.dutyLearned=0;"
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':1280,'height':720}); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)[:300]))
    pg.add_init_script("window.LOCK_TEST=1"); pg.goto('http://127.0.0.1:8766/'); pg.wait_for_timeout(1000); ev=pg.evaluate
    # 值勤：第一站時只有界染、廣播、車門…號碼要連續
    ev(B0+"state.journeyCount=0;state.currentLocation='dawnForest';state.visitedLocations=['dawnForest'];state.currentPhase='docked';state.currentCarriage='cab';save();PANO.active=null;RUNNING=true;render()"); pg.wait_for_timeout(1800); ev("closeAll()")
    ev("state.duty.scan=true;state.spirit.contamination={value:5};save();render()"); pg.wait_for_timeout(1500)
    nums=ev("[...document.querySelectorAll('#scene [data-hs] .step b')].map(b=>b.textContent)")
    ok('A1 after step 1 (scan), the next badge is 2, not 4', nums==['2'], nums)
    # 乘客想要的植物：一定是現在拿得到的
    ev("state.journeyCount=3;state.visitedLocations=['dawnForest'];state.discoveredLifeforms.push('leviathaurora');state.passengers.leviathaurora={stage:2,talks:2,records:[],aboard:true,left:false,boardedJourney:1,zone:PASSENGERS.leviathaurora.zone};state.seedBag={};state.pods=[null,null,null,null];state.wish=null;window.tellLater=()=>{};wishRoll()")
    ok('B1 only been to the forest: it does not ask for a star-island flower it cannot get', not ev("state.wish"), ev("state.wish"))
    ev("state.visitedLocations.push('starIslands');wishRoll()")
    ok('B2 after the star islands: it asks for its favourite (shellbloom)', ev("state.wish&&state.wish.p")=='shellbloom', ev("state.wish"))
    ev("state.wish={id:'leviathaurora',p:'starbell',j:1};wishRoll()")
    ok('B3 old save wanting something unreachable: replaced', ev("state.wish&&state.wish.p")!='starbell', ev("state.wish"))
    # 突發事件的應變視窗
    ev("closeAll();state.wish=null;state.currentPhase='voyage';state.voyage={from:'dawnForest',to:'starIslands',progress:.3,evt:true};state.discoveredLifeforms.push('felinia');state.passengers.felinia={stage:2,talks:3,records:[],aboard:true,left:false,boardedJourney:1,zone:PASSENGERS.felinia.zone};save();render();crStart('A01',{real:true,sev:2});state.crisis.intel=2;state.crisis.stage='W2';save();crPanel()"); pg.wait_for_timeout(700)
    t=ev("document.querySelector('.crov').innerText")
    ok('C1 the panel says how urgent it is and what to do first', '還有時間準備' in t and '先「觀察」' in t and '弄清楚是什麼' in t, t[:300])
    ok('C2 options that cannot be used are not shown', not ev("!!document.querySelector('.crov [data-cr][disabled]')") and '需要' not in t)
    ev("document.querySelector('.crov [data-cr=\"observe\"]').click()"); pg.wait_for_timeout(900)
    ok('C3 the result goes to the dialogue box below, not into the window', ev("!!document.querySelector('#layer .dlg')") and not ev("!!document.querySelector('#layer .crov')"))
    for _ in range(8):
        if ev("!!document.querySelector('#layer .dlg')"): ev("document.querySelector('#layer .dlg').click()"); pg.wait_for_timeout(300)
    pg.wait_for_timeout(700); ok('C4 then the panel comes back', ev("!!document.querySelector('#layer .crov')"))
    ev("closeAll();state.crisis.stage='W4';state.crisis.intel=3;save();crPanel()"); pg.wait_for_timeout(600)
    t=ev("document.querySelector('.crov').innerText"); ok('C5 broken out: says it already happened, lists the useful ones with what they do', '已經發生了' in t and '有用的做法' in t and '就這樣應對' in t, t[:400])
    ev("closeAll();state.crisis=null;save()")
    # 駕駛室：A／D 轉身
    ev("closeAll();state.currentPhase='docked';state.voyage=null;state.currentCarriage='cab';state.cview=0;save();render()"); pg.wait_for_timeout(800); ev("closeAll()")
    pg.keyboard.press('d'); pg.wait_for_timeout(900); v1=ev("state.cview"); pg.keyboard.press('a'); pg.wait_for_timeout(900)
    ok('D1 A/D turn around in the cab too', v1==1 and ev("state.cview")==0, [v1,ev("state.cview")])
    # 到站後碰晶盤：先問曦淵，才出現列車狀態
    ev("state.act5={boarded:true,done:true,said:{}};state.act6={woke:true,started:true,resolved:true,said:{after:1,taint:1,id:1,mind:1,calmed:1,burst:1},done:false};state.carPol={habitat:20};state.materials={mosslight:2};save();render()"); pg.wait_for_timeout(1500)
    ev("hsClick('cab-disc',document.querySelector('[data-hs=\"cab-disc\"]')||document.body)"); pg.wait_for_timeout(700)
    print('DBG',ev("[act6On(),act6CrDirect(),(document.querySelector('#layer .dlg')||{innerText:''}).innerText.slice(0,80)]"))
    ok('E1 touching the disc after arriving: you ask 曦淵 first (no sudden window)', ev("!!document.querySelector('#layer .dlg')") and not ev("!!document.querySelector('#layer .crov')"))
    for _ in range(8):
        if ev("!!document.querySelector('#layer .dlg')"): ev("document.querySelector('#layer .dlg').click()"); pg.wait_for_timeout(300)
    pg.wait_for_timeout(600); ok('E2 then the status window, with a line saying what it is', ev("!!document.querySelector('#layer .crov')") and '需要照顧' in ev("document.querySelector('.crov').innerText"), ev("[...document.querySelectorAll('#layer > *')].map(e=>e.className+':'+e.innerText.slice(0,60))"))
    ev("closeAll();state.act6.done=true;state.carPol={};save()")
    # 星河浮島：可以靠近淨化的星光泉
    ev("closeAll();state.currentLocation='starIslands';state.visitedLocations.push('starIslands');state.currentPhase='outside';TAINT.add(20);save();render()"); pg.wait_for_timeout(800); ev("closeAll()")
    t0=ev("TAINT.val()"); ok('F1 the star spring is there (2D too)', ev("!!document.querySelector('#scene [data-hs=\"out-pure-si\"]')"))
    ev("hsClick('out-pure-si',document.querySelector('[data-hs=\"out-pure-si\"]'))"); pg.wait_for_timeout(500)
    for _ in range(6):
        if ev("!!document.querySelector('#layer .dlg')"): ev("document.querySelector('#layer .dlg').click()"); pg.wait_for_timeout(300)
    t1=ev("TAINT.val()"); ok('F2 it lowers the taint', t1<t0, (t0,t1,ev("[state.storyFlags.siPure,stopKey(),typeof siPurify,(HSDEF.find(h=>h.id==='out-pure-si').lock||(()=>null))(),state.log.slice(-1)[0].t]")))
    ev("hsClick('out-pure-si',document.querySelector('[data-hs=\"out-pure-si\"]'))"); pg.wait_for_timeout(500); ok('F3 only once per stop', ev("TAINT.val()")==t1)
    ev("closeAll();state.currentPhase='docked';save();render()")
    print('SUMMARY',sum(1 for r in R if r[1]),'/',len(R)); b.close()
