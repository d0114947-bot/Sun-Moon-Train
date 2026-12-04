from playwright.sync_api import sync_playwright
R=[]
def ok(n,c,x=''): R.append(bool(c)); print(('PASS ' if c else 'FAIL ')+n,'' if c else x, flush=True)
def BASE(loc,dim): return f"document.querySelector('#mainscreen,#mainscreen-out')?.remove();closeAll();state=freshState();state.introDone=true;state.prologueDone=true;state.act3={{entered:true,canDepart:true}};state.journeyCount=8;state.currentLocation='{loc}';state.visitedLocations=['dawnForest','starIslands','reverseRealm','boundlessCorridor','timeriftSea'];state.carSeen=TRAIN.slice();state.annSeen='x';state.storyFlags.metDragon=1;state.currentPhase='outside';state.currentCarriage='cab';state.world=state.world||{{}};state.world.dimension='{dim}';save();PANO.active=null;RUNNING=true;render();"
def clean(ev): ev("closeAll();document.querySelectorAll('#layer .dlg,#layer .cine,#announce,.toast').forEach(e=>e.remove())")
with sync_playwright() as p:
    for loc,flag,mod,key,pos in [('timeriftSea','TRS3D_TEST','TRS3D','day',"{x:-40,y:30,z:250,yaw:Math.PI*1.1,pitch:.02}"),('boundlessCorridor','BC3D_TEST','BC3D','moon',"{x:40,y:60,z:330,yaw:Math.PI*.92,pitch:-.12}")]:
        b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
        pg=b.new_page(viewport={'width':1280,'height':720}); ev=pg.evaluate; W=pg.wait_for_timeout; errs=[]; logs=[]
        pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('console',lambda m:logs.append(m.text[:300]) if m.type=='error' else None)
        pg.add_init_script(f"window.{flag}=true;window.LOCK_TEST=1"); pg.goto('http://127.0.0.1:8766/'); W(1000)
        ev(BASE(loc,'moon')); W(500); clean(ev); ev("render()")
        pg.wait_for_function(f"{mod}.ready||{mod}.failed",timeout=150000); W(3000); clean(ev)
        ok(f'M1 {loc}: there is the top-right sun/moon icon in 3D',ev("!!document.querySelector('.si3d .si-dim.trm .sm-sun')"))
        d=ev(f"{mod}.dim"); exp_moon=1 if key=='moon' else 0
        ok(f'M2 {loc}: starts in the realm the train is in (moon)',(d['target']==exp_moon),d)
        ev(f"Object.assign({mod}.P,{pos},{{vx:0,vy:0,vz:0}})"); W(5000); pg.screenshot(path=f'dim_{loc}_moon.png')
        pg.keyboard.press("KeyM"); W(25000)
        d2=ev(f"{mod}.dim")
        ok(f'M3 {loc}: M switches to the other realm, smoothly',d2['target']!=d['target'] and abs(d2[key]-d2['target'])<.5,d2)
        ev(f"Object.assign({mod}.P,{pos},{{vx:0,vy:0,vz:0}})"); W(3000); pg.screenshot(path=f'dim_{loc}_sun.png')
        ev("document.querySelector('.si3d .si-dim').click()"); W(25000)
        ok(f'M4 {loc}: the button switches back',ev(f"{mod}.dim.target")==d['target'])
        ok(f'M5 {loc}: no page / shader errors',not errs and not any('Shader' in l for l in logs),(errs[:2],logs[:2]))
        b.close()
print('ALL PASS' if all(R) else 'SOME FAIL')
