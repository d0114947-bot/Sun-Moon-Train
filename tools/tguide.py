from playwright.sync_api import sync_playwright
R=[]
def ok(n,c,x=''): R.append(bool(c)); print(('PASS ' if c else 'FAIL ')+n,'' if c else x, flush=True)
def BASE(loc): return f"document.querySelector('#mainscreen,#mainscreen-out')?.remove();closeAll();state=freshState();state.introDone=true;state.prologueDone=true;state.act3={{entered:true,canDepart:true}};state.journeyCount=8;state.currentLocation='{loc}';state.visitedLocations=['dawnForest','starIslands','reverseRealm','boundlessCorridor','timeriftSea'];state.carSeen=TRAIN.slice();state.annSeen='x';state.storyFlags.metDragon=1;state.currentPhase='outside';state.currentCarriage='cab';save();PANO.active=null;RUNNING=true;"
def clean(ev): ev("closeAll();document.querySelectorAll('#layer .dlg,#layer .cine,#announce,.toast').forEach(e=>e.remove())")
with sync_playwright() as p:
    for loc,flag,mod,extra,tid in [('reverseRealm','RR3D_TEST','RR3D',"state.seedQ={a:1};",'out-sqa-rr'),('boundlessCorridor','BC3D_TEST','BC3D',"state.seedQ={b:1};",'out-sqb-bc')]:
        b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
        pg=b.new_page(viewport={'width':1280,'height':720}); ev=pg.evaluate; W=pg.wait_for_timeout; errs=[]
        pg.on('pageerror',lambda e:errs.append(str(e)))
        pg.add_init_script(f"window.{flag}=true;window.LOCK_TEST=1"); pg.goto('http://127.0.0.1:8766/'); W(1000)
        ev(BASE(loc)+extra+"render()"); W(500); clean(ev); ev("render()")
        pg.wait_for_function(f"{mod}.ready||{mod}.failed",timeout=150000); W(4000); clean(ev)
        tg=ev(f"(()=>{{const S=window.{'RR3D_SCENE' if mod=='RR3D' else 'BC3D_SCENE'}; return null;}})()")
        st=ev(f"guide3DTarget({mod}.marks,{mod}.LOC)&&guide3DTarget({mod}.marks,{mod}.LOC).id")
        ok(f'G1 {loc}: the guide picks the main-story spot here',st==tid,st)
        vis=ev(f"(()=>{{let n=0; {mod}.marks; const sc=[...document.querySelectorAll('canvas')]; return 0;}})()")
        dots=ev("(()=>{ const all=[]; for(const k of ['SI3D_SCENE','RR3D_SCENE','TRS3D_SCENE','BC3D_SCENE']) if(window[k]&&window[k].userData.g3d) all.push(...window[k].userData.g3d.dots); return all.filter(s=>s.visible).map(s=>+s.material.opacity.toFixed(3)); })()")
        ok(f'G2 {loc}: a faint trail of light points that way',len(dots)>=4 and max(dots)<.45,dots)
        pg.screenshot(path=f'guide_{loc}.png')
        ev("act('goal')"); W(2500)
        dots2=ev("(()=>{ const all=[]; for(const k of ['RR3D_SCENE','BC3D_SCENE']) if(window[k]&&window[k].userData.g3d) all.push(...window[k].userData.g3d.dots); return all.filter(s=>s.visible).map(s=>+s.material.opacity.toFixed(3)); })()")
        ok(f'G3 {loc}: clicking the goal makes the trail brighter (no 2D arrow over the 3D view)',dots2 and max(dots2)>max(dots or [0]) and not ev("!!document.querySelector('.garr')"),(dots,dots2))
        pg.screenshot(path=f'guide_{loc}_boost.png')
        ev(f"(()=>{{const m={mod}.marks.find(x=>x.id==='{tid}'); Object.assign({mod}.P,{{x:m.p[0]+4,y:m.p[1]+2,z:m.p[2]+6,vx:0,vy:0,vz:0}});}})()"); W(24000)
        dots3=ev("(()=>{ const all=[]; for(const k of ['RR3D_SCENE','BC3D_SCENE']) if(window[k]&&window[k].userData.g3d) all.push(...window[k].userData.g3d.dots); return all.filter(s=>s.visible).length; })()")
        ok(f'G4 {loc}: close to it, the trail disappears',dots3==0,dots3)
        ok(f'G5 {loc}: no page errors',not errs,errs[:3])
        b.close()
print('ALL PASS' if all(R) else 'SOME FAIL')
