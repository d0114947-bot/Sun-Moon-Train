from playwright.sync_api import sync_playwright
R=[]
def ok(n,c,x=''): R.append(c); print(('PASS ' if c else 'FAIL ')+n,'' if c else x, flush=True)
def BASE(loc): return f"document.querySelector('#mainscreen,#mainscreen-out')?.remove();closeAll();state=freshState();state.introDone=true;state.prologueDone=true;state.act3={{entered:true,canDepart:true}};state.journeyCount=8;state.currentLocation='{loc}';state.visitedLocations=['dawnForest','starIslands','reverseRealm','boundlessCorridor','timeriftSea'];state.carSeen=TRAIN.slice();state.annSeen='x';state.storyFlags.metDragon=1;state.currentPhase='outside';state.currentCarriage='cab';save();PANO.active=null;RUNNING=true;"
def clean(ev): ev("closeAll();document.querySelectorAll('#layer .dlg,#layer .cine,#announce,.toast').forEach(e=>e.remove())")
FORCE="['out-hero1-df','out-hero2-si','out-hero3-df','out-hero4-rr','out-hero6-trs'].forEach(i=>{const h=HSDEF.find(x=>x.id===i); if(h) h.show=()=>true;});"
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    pg=b.new_page(viewport={'width':1280,'height':720}); ev=pg.evaluate; W=pg.wait_for_timeout; errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.add_init_script("window.LOCK_TEST=1"); pg.goto('http://127.0.0.1:8766/'); W(1000)
    for loc,ids in [('dawnForest',['out-hero1-df','out-hero3-df']),('starIslands',['out-hero2-si']),('reverseRealm',['out-hero4-rr']),('timeriftSea',['out-hero6-trs'])]:
        ev(BASE(loc)+FORCE+"render()"); W(800); clean(ev); ev("render()"); W(1500)
        got=ev("(ids)=>ids.map(i=>{const e=document.querySelector('#scene [data-hs=\"'+i+'\"] .spr img'); return !!e&&e.naturalWidth>0;})",ids)
        ok(f'H1 {loc}: the hero shows as its own figure in the illustration',all(got),got)
        pg.screenshot(path=f'hero2d_{loc}.png')
    ok('H2 no page errors (2D)',not errs,errs[:3])
    b.close()
    for loc,flag,mod,hid,setp in [('starIslands','SI3D_TEST','SI3D','out-hero2-si','[m.p[0],m.p[1]+25,m.p[2]+200]'),('reverseRealm','RR3D_TEST','RR3D','out-hero4-rr','[m.p[0],m.p[1]+18,m.p[2]+70]'),('timeriftSea','TRS3D_TEST','TRS3D','out-hero6-trs','[m.p[0],m.p[1]+6,m.p[2]+60]')]:
        b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
        pg=b.new_page(viewport={'width':1280,'height':720}); ev=pg.evaluate; W=pg.wait_for_timeout; errs=[]; logs=[]
        pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('console',lambda m:logs.append(m.text[:300]) if m.type=='error' else None)
        pg.add_init_script(f"window.{flag}=true; window.LOCK_TEST=1"); pg.goto('http://127.0.0.1:8766/'); W(1000)
        ev(BASE(loc)+FORCE+"state.seedQ={a:1};render()"); W(500); clean(ev); ev("render()")
        pg.wait_for_function(f"{mod}.ready||{mod}.failed",timeout=150000); W(3000)
        has=ev(f"(()=>{{const m={mod}.marks.find(x=>x.id==='{hid}'); return !!(m&&m.hv)&&!m.orb.visible;}})()")
        ok(f'H3 {loc} 3D: the hero is a real figure, not a glowing dot',has)
        ev(f"(()=>{{const m={mod}.marks.find(x=>x.id==='{hid}'); const q={setp}; Object.assign({mod}.P,{{x:q[0],y:q[1],z:q[2],vx:0,vy:0,vz:0}}); {mod}.P.yaw=Math.PI; {mod}.P.pitch=-.08;}})()")
        W(9000); pg.screenshot(path=f'hero3d_{loc}.png')
        if loc=='reverseRealm':
            W(20000); pg.screenshot(path='hero3d_reverseRealm_up.png')
            ok('S1 the light at the top of the upward waterfall is there in 3D (a column of light, not a dot)',ev("(()=>{const m=RR3D.marks.find(x=>x.id==='out-sqa-rr'); return !!(m&&m.hv)&&!m.orb.visible;})()"))
            ev("(()=>{const m=RR3D.marks.find(x=>x.id==='out-sqa-rr'); Object.assign(RR3D.P,{x:m.p[0],y:m.p[1]+10,z:m.p[2]+110,vx:0,vy:0,vz:0}); RR3D.P.yaw=Math.PI; RR3D.P.pitch=.15;})()")
            W(9000); pg.screenshot(path='sq3d_falls.png')
        ok(f'H4 {loc} 3D: no page or shader errors',not errs and not any('Shader' in l for l in logs),(errs[:2],[l for l in logs if 'Shader' in l][:1]))
        b.close()
print('ALL PASS' if all(R) else 'SOME FAIL')
