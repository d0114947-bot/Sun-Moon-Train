from playwright.sync_api import sync_playwright
R=[]
def ok(n,c,x=''): R.append(bool(c)); print(('PASS ' if c else 'FAIL ')+n,'' if c else x, flush=True)
def BASE(loc,ph,car): return f"document.querySelector('#mainscreen,#mainscreen-out')?.remove();closeAll();state=freshState();state.introDone=true;state.prologueDone=true;state.act3={{entered:true,canDepart:true}};state.journeyCount=8;state.currentLocation='{loc}';state.visitedLocations=['dawnForest','starIslands','reverseRealm','boundlessCorridor','timeriftSea'];state.carSeen=TRAIN.slice();state.annSeen='x';state.storyFlags.metDragon=1;state.currentPhase='{ph}';state.currentCarriage='{car}';state.discoveredLifeforms.push('windkoi');state.passengers.windkoi={{stage:3,talks:6,records:[],aboard:true,zone:PASSENGERS.windkoi.zone}};state.req={{windkoi:{{st:'done',j:2,dj:3}}}};save();PANO.active=null;RUNNING=true;render();"
def clean(ev): ev("closeAll();document.querySelectorAll('#layer .dlg,#layer .cine,#announce,.toast').forEach(e=>e.remove())")
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    pg=b.new_page(viewport={'width':1280,'height':720}); ev=pg.evaluate; W=pg.wait_for_timeout; errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.add_init_script("window.LOCK_TEST=1"); pg.goto('http://127.0.0.1:8766/'); W(1000)
    def drain(n=40):
        seen=[]
        for _ in range(n):
            if ev("!!document.querySelector('#layer .dlg .chs button')"): seen.append(pg.inner_text('#layer .dlg')); ev("document.querySelector('#layer .dlg .chs button').click()"); W(350); continue
            if not ev("!!document.querySelector('#layer .dlg')"): W(600)
            if not ev("!!document.querySelector('#layer .dlg')"): return seen
            seen.append(pg.inner_text('#layer .dlg')); ev("document.querySelector('#layer .dlg .box')?.click()"); W(300)
        return seen
    ev(BASE('timeriftSea','docked','habitat')); W(600); clean(ev)
    ev("talk('windkoi')"); W(500); seen=drain()
    ok('Q1 after the first request is done, the passenger asks a second one (a 3D spot)',ev("req2On('windkoi')") and any('浪' in x for x in seen),seen[:2])
    ok('Q2 the request goes into the notebook',ev("reqSection()").count('停在半空的浪')>=1,ev("reqSection()")[-200:])
    q=ev("(()=>{const C=questCats(); const rc=C.find(c=>c.k==='req'); const x=rc&&rc.L.find(x=>x.id==='windkoi'&&x.t.includes('停在半空')); return x?[x.t,!!x.can,x.goT]:null;})()")
    ok('Q3 quest page: docked here, you can take it out right away',q and q[1] and q[2]=='帶牠一起下車',q)
    ev("exitChooser(()=>{})"); W(300)
    t=ev("[...document.querySelectorAll('#layer [data-comp]')].map(b=>b.textContent)")
    ok('Q4 when getting off, the passenger is marked ✦',any('✦' in x and '金羽' in x for x in t),t)
    clean(ev); ev("state.companion='windkoi';state.currentPhase='outside';render()"); W(800); clean(ev); ev("render()"); W(400)
    t0=ev("state.taint||0")
    ev("document.querySelector('#scene [data-hs=\"out-wave-trs\"]').click()"); W(1600); seen=drain()
    ok('Q5 take it to the spot and look: its lines, the request is done',ev("req2Of('windkoi').st")=='done' and any('浪頂上真的有風' in x for x in seen),(ev("JSON.stringify(req2Of('windkoi'))"),seen[-2:]))
    ok('Q6 done only once',(ev("document.querySelector('#scene [data-hs=\"out-wave-trs\"]').click()") or True) and ev("req2Of('windkoi').st")=='done')
    # 沒帶牠就不算
    ev(BASE('timeriftSea','outside','cab')+"state.req2={windkoi:{st:'on',j:8}};state.companion=null;render()"); W(600); clean(ev); ev("render()"); W(300)
    ev("document.querySelector('#scene [data-hs=\"out-wave-trs\"]').click()"); W(1800); drain()
    ok('Q7 going there without it does not count',ev("req2Of('windkoi').st")=='on')
    ok('Q8 old saves without req2 still fine',ev("(()=>{state.req2=undefined; return reqSection().length>=0;})()"))
    ok('Q9 no page errors',not errs,errs[:3])
    b.close()
    # 3D：飛近、按 E
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    pg=b.new_page(viewport={'width':1280,'height':720}); ev=pg.evaluate; W=pg.wait_for_timeout; errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.add_init_script("window.BC3D_TEST=true;window.LOCK_TEST=1"); pg.goto('http://127.0.0.1:8766/'); W(1000)
    ev(BASE('boundlessCorridor','outside','cab').replace('windkoi','skyfox')+"state.req2={skyfox:{st:'on',j:8}};state.companion='skyfox';render()"); W(500); clean(ev); ev("render()")
    pg.wait_for_function("BC3D.ready||BC3D.failed",timeout=150000); W(3000)
    ev("(()=>{const m=BC3D.marks.find(x=>x.id==='out-stair-bc'); Object.assign(BC3D.P,{x:m.p[0],y:m.p[1]+3,z:m.p[2]+12,vx:0,vy:0,vz:0});})()")
    try: pg.wait_for_function("BC3D.near&&BC3D.near.id==='out-stair-bc'",timeout=60000)
    except Exception: pass
    pg.keyboard.press('KeyE'); W(1500); seen=drain()
    ok('Q10 3D: fly to the four-way stairs with the sky fox, press E: done',ev("req2Of('skyfox').st")=='done',(ev("BC3D.near&&BC3D.near.id"),seen[-2:]))
    ok('Q11 no page errors (3D)',not errs,errs[:3])
    b.close()
print('ALL PASS' if all(R) else 'SOME FAIL')
