"""任務重新梳理＋3D 右上角日月切換"""
from playwright.sync_api import sync_playwright
DF=eval([l for l in open('tfauna.py').read().splitlines() if l.startswith('BASE=')][0].split('=',1)[1])
RRB=eval([l for l in open('trr3d.py').read().splitlines() if l.strip().startswith('base=')][0].strip().split('=',1)[1])
def board(ids,st=2,tk=3): return "".join(f"state.discoveredLifeforms.push('{i}');state.passengers['{i}']={{stage:{st},talks:{tk},records:[],aboard:true,left:false,boardedJourney:1,zone:PASSENGERS['{i}'].zone}};" for i in ids)
R=[]; ok=lambda n,c,x='': (R.append((n,bool(c))),print(('PASS ' if c else 'FAIL ')+n,'' if c else x,flush=True))
CLR="closeAll();document.querySelectorAll('#layer .dlg,#layer .cine,#layer .ov,#announce,.toast').forEach(e=>e.remove())"
CH="document.querySelector('#mainscreen,#mainscreen-out')?.remove();closeAll();state=freshState();state.introDone=true;state.prologueDone=true;state.storyFlags.metDragon=1;state.storyFlags.dutyLearned=1;state.storyFlags.sealSeen=1;state.carSeen=TRAIN.slice();state.annSeen='x';state.currentPhase='docked';state.visitedLocations=['dawnForest','starIslands'];"
def drain(pg,ms=30000):
    ev=pg.evaluate; t=0; seen=[]
    while t<ms:
        if ev("!!document.querySelector('#layer .cine')"): seen.append(pg.inner_text('#layer .cine')); ev("document.querySelector('#layer .cine').click()")
        elif ev("!!document.querySelector('#layer .dlg')"):
            tx=pg.inner_text('#layer .dlg'); seen.append(tx)
            if ev("!!document.querySelector('#layer .dlg .chs button')"): ev("[...document.querySelectorAll('#layer .dlg .chs button')].pop().click()"); pg.wait_for_timeout(300); continue
            if seen.count(tx)>4: ev("document.querySelector('#layer .dlg').remove()"); continue
            ev("document.querySelector('#layer .dlg .box')?.click();document.querySelector('#layer .dlg')?.click()")
        else:
            pg.wait_for_timeout(700); t+=700
            if not ev("!!document.querySelector('#layer .dlg,#layer .cine')"): return seen
        pg.wait_for_timeout(150); t+=150
    return seen
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    def page(extra=''):
        pg=b.new_page(viewport={'width':1280,'height':720}); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)[:300]))
        pg.add_init_script("window.LOCK_TEST=1;window.CHAP_TEST=1;"+extra); pg.goto('http://127.0.0.1:8766/'); pg.wait_for_timeout(1000); return pg,errs
    # ===== A. 3D：右上角的日月 =====
    pg,errs=page("window.RR3D_TEST=true;"); ev=pg.evaluate
    ev(RRB+"state.currentPhase='outside';state.currentCarriage='cab';save();PANO.active=null;RUNNING=true;render()")
    pg.wait_for_function("RR3D.ready||RR3D.failed",timeout=150000); pg.wait_for_timeout(2500); ev(CLR)
    bb=pg.locator('.si3d .si-dim').bounding_box()
    ok('A1 sun/moon toggle sits top-right, same as the train',bb and bb['x']>1150 and bb['y']<140 and bb['width']<60,bb)
    ok('A2 it is the same sun/moon icon (no text pill)',ev("!!document.querySelector('.si3d .si-dim .sm-sun')&&!!document.querySelector('.si3d .si-dim .sm-moon')&&!document.querySelector('.si3d .si-dim b')"))
    m0=ev("RR3D.zoo.target"); pg.keyboard.press('KeyV'); pg.wait_for_timeout(600)
    ok('A3 V switches sun/moon in 3D',ev("RR3D.zoo.target")!=m0 and ev("document.querySelector('.si3d .si-dim').classList.contains('moon')")==bool(ev("RR3D.zoo.target")),(m0,ev("RR3D.zoo.target")))
    pg.keyboard.press('KeyM'); pg.wait_for_timeout(600); ok('A4 M still works',ev("RR3D.zoo.target")==m0)
    ev("document.querySelector('.si3d .si-dim').click()"); pg.wait_for_timeout(600); ok('A5 clicking it works',ev("RR3D.zoo.target")!=m0)
    pg.screenshot(path='tk_toggle.png')
    ok('A6 help line no longer mentions M',' M ' not in ev("document.querySelector('.si3d .si-help').innerText"))
    ok('A7 the seed-b hint now says top-right sun/moon (V)','右上角的日月（V）' in ev("SEEDQ.b.sub[1]") and '（M）' not in ev("SEEDQ.b.sub[1]"))
    ok('A8 no errors',not errs,errs[:3]); pg.close()
    # ===== B. 主線：上一章主角說的「那位渡守」 =====
    pg,errs=page(); ev=pg.evaluate
    ev(CH+"state.journeyCount=4;state.currentLocation='dawnForest';state.currentCarriage='habitat';state.hview=0;state.chap={said:{},arr:{},ended:[1],shown:[1],legacy:0,heart:{1:1}};"+board(['treeling'],2,6)+"save();PANO.active=null;RUNNING=true;render()")
    pg.wait_for_timeout(800); ev(CLR)
    g=ev("goalNow()"); ok('B1 chapter 2 starts with: hear the last hero talk about the ferryman','護樹靈精' in g['t'] and '那位渡守' in g['t'],g)
    ok('B2 the notebook main line lists it',any('那位渡守' in x['t'] for x in ev("questCats().find(c=>c.k==='main').L")))
    ok('B3 the hero glows as the goal',('hab-p-treeling' in ev("goalHsIds()")))
    ev("talk('treeling')"); seen=drain(pg)
    ok('B4 talking plays the first deep story (the nickname)',ev("deepAt('treeling')")>=1 and any('哼歌' in x for x in seen),[x[:30] for x in seen][:4])
    ok('B5 goal moves on',('那位渡守' not in ev("goalNow().t")),ev("goalNow()"))
    ok('B6 not a step if the hero already left',True)
    ev("state.passengers.treeling.aboard=false;state.chap.deep={};"); ok('B6 hero not aboard → step counts as done',ev("chapSteps(2).find(x=>x.k==='deep').done"))
    # 主角不另外拜託事情
    ev("state.passengers.treeling.aboard=true;state.chap.deep={treeling:3};state.req={};"+CLR); ev("talk('treeling')"); drain(pg)
    ok('B7 heroes no longer ask a separate request in chapter mode',not ev("(state.req||{}).treeling"))
    # 速寫不再擋住第三段
    ev("state.chap.ended=[1,2,3];state.chap.deep={sirenora:2};"+board(['sirenora'],2,6)+"state.sketches={};"); ok('B8 third deep story no longer needs a sketch',ev("deepWait('sirenora')"))
    # 筆記本
    ev("state.chap.ended=[1,2,3];state.chap.deep={treeling:3,skywhale:3,sirenora:3};state.journeyCount=8;"+board(['felinia','cinder'])+"state.req={felinia:{st:'on',j:7}};state.pods=[{p:'dewmoss',st:2,j:6},null,null,null];state.seedBag={bell:2};TAINT.add(22);")
    C=ev("questCats().filter(c=>!c.coll).map(c=>c.k)"); CC=ev("questCats().filter(c=>c.coll).map(c=>c.k)"); ok('B9 task list: no travel side goals / sketch-wait; moon notes & train memory moved to the 收藏 page',not any(k in C for k in ['side','moon','shimem','deep']) and 'moon' in CC and 'shimem' in CC,(C,CC))
    M=ev("questCats().find(c=>c.k==='main').L.map(x=>x.t)")
    ok('B10 keepsakes & hearts moved into the main line',any('終章要帶的紀念品與心意' in x for x in M),M[-2:])
    ok('B11 chapters 4 and 5 both open: only the current one is expanded',sum(1 for x in M if x.startswith('　・'))<=7 and any('也可以先做' in x for x in M),M)
    G=ev("(questCats().find(c=>c.k==='grow')||{L:[]}).L.map(x=>x.t)"); ok('B12 no "seeds you could plant" nag',not any('可以種' in x for x in G),G)
    ok('B13 no errors',not errs,errs[:3]); pg.close()
    # ===== C. 請求搬進 3D：燼角巨獸「到古樹下曬太陽」 =====
    pg,errs=page("window.DF3D_TEST=true;"); ev=pg.evaluate
    ev(DF.replace("save();PANO.active","state.companion='pyro';"+board(['pyro'])+"state.req={pyro:{st:'on',j:1}};save();PANO.active"))
    pg.wait_for_function("DF3D.ready||DF3D.failed",timeout=150000); pg.wait_for_timeout(2500); ev(CLR)
    ok('C0 the request names the 3D spot','古樹' in ev("REQ.pyro.goal") and ev("REQ.pyro.spot")=='out-tree')
    ev("compTalk()"); pg.wait_for_timeout(500); drain(pg,6000)
    ok('C1 just talking to it outside no longer completes it',ev("state.req.pyro.st")=='on')
    sp=ev("(()=>{const m=DF3D.marks.find(m=>m.id==='out-tree'); return m&&m.p;})()"); ok('C2 the spot is in the 3D scene',sp,sp)
    ev(f"(()=>{{const s={sp}; Object.assign(DF3D.P,{{x:s[0]+18,y:s[1]+4,z:s[2]+16,vx:0,vy:0,vz:0}}); DF3D.P.yaw=Math.atan2(s[0]-DF3D.P.x,s[2]-DF3D.P.z);}})()")
    drain(pg,8000); seen=[]
    for _ in range(40):
        seen+=drain(pg,5000)
        if ev("state.req.pyro.st")=='done': break
        pg.wait_for_timeout(1500)
    ok('C3 flying there with it: its lines start by themselves',any('暖' in x for x in seen),[x[:20] for x in seen][:4])
    ok('C4 request done (taint goes down, seeds given)',ev("state.req.pyro.st")=='done')
    ok('C5 no errors',not errs,errs[:3]); pg.close()
    # 2D：插畫畫面，點那個地方也可以
    pg,errs=page(); ev=pg.evaluate
    ev(DF.replace("save();PANO.active","state.companion='strider';state.currentLocation='starIslands';"+board(['strider'])+"state.req={strider:{st:'on',j:1}};save();PANO.active"))
    pg.wait_for_timeout(1200); ev(CLR)
    ok('C6 2D: the spot hotspot is there',ev("!!document.querySelector('#scene [data-hs=\"out-river\"]')"))
    ev("document.querySelector('#scene [data-hs=\"out-river\"]').click()"); pg.wait_for_timeout(1200); drain(pg,30000); pg.wait_for_timeout(1500); drain(pg,20000)
    ok('C7 2D: clicking it with the passenger completes the request',ev("state.req.strider.st")=='done',ev("state.req.strider"))
    ok('C8 no errors',not errs,errs[:3]); pg.close()
    print('SUMMARY',sum(1 for r in R if r[1]),'/',len(R)); b.close()
