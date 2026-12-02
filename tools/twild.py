from playwright.sync_api import sync_playwright
import json
R=[]
def ok(n,c,x=''): R.append(c); print(('PASS ' if c else 'FAIL ')+n,'' if c else x, flush=True)
def BASE(loc,j=8): return f"document.querySelector('#mainscreen,#mainscreen-out')?.remove();closeAll();state=freshState();state.introDone=true;state.prologueDone=true;state.act3={{entered:true,canDepart:true}};state.journeyCount={j};state.currentLocation='{loc}';state.visitedLocations=['dawnForest','starIslands','reverseRealm','boundlessCorridor','timeriftSea'];state.carSeen=TRAIN.slice();state.annSeen='x';state.storyFlags.metDragon=1;state.currentPhase='outside';state.currentCarriage='cab';save();PANO.active=null;RUNNING=true;render();"
def drain(pg,ev,n=30):
    for _ in range(n):
        if not ev("!!document.querySelector('#layer .dlg')"): return
        pg.locator('#layer .dlg .box').last.click(); pg.wait_for_timeout(300)
def clean(ev): ev("closeAll();document.querySelectorAll('#layer .dlg,#layer .cine,#announce,.toast').forEach(e=>e.remove())")
SX={'dawnForest':'df','starIslands':'si','reverseRealm':'rr','timeriftSea':'trs'}
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    pg=b.new_page(viewport={'width':1280,'height':720}); ev=pg.evaluate; W=pg.wait_for_timeout; errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.add_init_script("window.LOCK_TEST=1"); pg.goto('http://127.0.0.1:8766/'); W(1000)
    for loc,sx in SX.items():
        ev(BASE(loc)); W(600); clean(ev); ev("render()"); W(300)
        vis=ev(f"['out-wild0-{sx}','out-wild1-{sx}','out-wild2-{sx}'].map(i=>!!document.querySelector('#scene [data-hs=\"'+i+'\"]'))")
        ok(f'W1 {loc}: two grown plants in the wild (no rare one without its sky)',vis==[True,True,False],vis)
        ws=ev("wildNow().map(w=>w.p)"); ok(f'W1b {loc}: they are two different plants',len(set(ws))==2,ws)
        p0=ws[0]; n0=ev(f"plantN('{p0}')"); g0=ev("(state.grown||[]).length")
        ev(f"document.querySelector('#scene [data-hs=\"out-wild0-{sx}\"]').click()"); W(600); drain(pg,ev); clean(ev); ev("render()"); W(300)
        ok(f'W2 {loc}: picking it puts a grown plant in the plant bag (greenhouse samples untouched)',ev(f"plantN('{p0}')")==n0+1 and ev("(state.grown||[]).length")==g0,(n0,ev(f"plantN('{p0}')")))
        ok(f'W3 {loc}: picked plant disappears for this stop',not ev(f"!!document.querySelector('#scene [data-hs=\"out-wild0-{sx}\"]')"))
    # 下一次停靠又長出新的
    ev(BASE('dawnForest',9)); W(500); clean(ev); ev("render()"); W(300)
    ok('W4 next stop: wild plants grow again',ev("!!document.querySelector('#scene [data-hs=\"out-wild0-df\"]')"))
    # 稀有：要對的星象，而且一生一次
    ev(BASE('starIslands',10)+"state.skyAt={j:10,type:'tide'}; render();"); W(500); clean(ev); ev("render()"); W(300)
    ok('W5 rare tidebloom appears only after watching the star-river tide on the way here',ev("!!document.querySelector('#scene [data-hs=\"out-wild2-si\"]')")and ev("wildAt(2)&&wildAt(2).p")=='tidebloom')
    ev("document.querySelector('#scene [data-hs=\"out-wild2-si\"]').click()"); W(600); drain(pg,ev); clean(ev)
    ev("state.journeyCount=14;state.skyAt={j:14,type:'tide'};render();"); W(500); clean(ev); ev("render()"); W(300)
    ok('W6 the rare one can only be picked once per place',ev("plantN('tidebloom')")==1 and not ev("!!document.querySelector('#scene [data-hs=\"out-wild2-si\"]')"),ev("plantN('tidebloom')"))
    # 看一看：第一次有小回報，只有一次
    ev(BASE('reverseRealm',8)); W(500); clean(ev); ev("render()"); W(300)
    m0=ev("matCount('dew')"); s0=ev("seedN('pearlgrain')")
    ok('L0 unvisited look-spots are highlighted',ev("hsState(HSDEF.find(h=>h.id==='out-falls-rr'))")=='important',ev("hsState(HSDEF.find(h=>h.id==='out-falls-rr'))"))
    ev("document.querySelector('#scene [data-hs=\"out-falls-rr\"]').click()"); W(1500)
    ok('L1 first look gives a small reward (dew + a seed) and a note',ev("matCount('dew')")==m0+3 and ev("seedN('pearlgrain')")==s0+1 and ev("JSON.stringify(state.journal||state.log||'')").count('往上流的瀑布')>=1,(m0,ev("matCount('dew')")))
    clean(ev); W(800); ev("document.querySelector('#scene [data-hs=\"out-falls-rr\"]').click()"); W(1500)
    ok('L2 looking again gives nothing more',ev("matCount('dew')")==m0+3)
    clean(ev); W(800); e0=len(errs); ev("document.querySelector('#scene [data-hs=\"out-lily-rr\"]').click()"); W(1500)
    ok('L3 the closing-lily spot now works (used to throw an error) and rewards once',len(errs)==e0 and ev("!!(state.lookGot||{})['out-lily-rr']"),errs[e0:])
    ev(BASE('timeriftSea',8)); W(500); clean(ev); ev("render()"); W(300); e0=len(errs)
    ev("document.querySelector('#scene [data-hs=\"out-rift-trs\"]').click()"); W(1500)
    ok('L4 the deep-rift spot now works and rewards once',len(errs)==e0 and ev("!!(state.lookGot||{})['out-rift-trs']"),errs[e0:])
    ok('Z0 no page errors',not errs,errs[:3])
    b.close()
    # 3D：時隙之海的長成植物長在海底的珊瑚礁上
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    pg=b.new_page(viewport={'width':1280,'height':720}); ev=pg.evaluate; W=pg.wait_for_timeout; errs=[]; logs=[]
    pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('console',lambda m:logs.append(m.text[:300]) if m.type=='error' else None)
    pg.add_init_script("window.TRS3D_TEST=true; window.LOCK_TEST=1"); pg.goto('http://127.0.0.1:8766/'); W(1000)
    ev(BASE('timeriftSea')); W(500); clean(ev); ev("render()")
    pg.wait_for_function("TRS3D.ready||TRS3D.failed",timeout=120000); W(3000)
    mk=ev("TRS3D.marks.filter(m=>m.id.startsWith('out-wild')).map(m=>[m.id,m.p[1],!!m.sp])")
    ok('T1 in 3D the wild plants sit on the seafloor reef (dive to reach) and show the plant itself',len(mk)>=2 and all(y<-150 and sp for _,y,sp in mk),mk)
    m=ev("TRS3D.marks.find(m=>m.id==='out-wild0-trs').p"); ev(f"Object.assign(TRS3D.P,{{x:{m[0]},y:{m[1]}+4,z:{m[2]}+12,vx:0,vy:0,vz:0}});TRS3D.P.yaw=Math.PI;TRS3D.P.pitch=-.3")
    W(4000); pg.screenshot(path='twild_reef.png')
    try: pg.wait_for_function("TRS3D.near&&TRS3D.near.id==='out-wild0-trs'",timeout=60000); near=True
    except Exception: near=False
    ok('T2 swimming up to it lets you pick it (E)',near,ev("TRS3D.near&&TRS3D.near.id"))
    ok('T3 no page errors / shader errors',not errs and not any('Shader' in l for l in logs),(errs[:2],logs[:2]))
    b.close()
print('ALL PASS' if all(R) else 'SOME FAIL')
