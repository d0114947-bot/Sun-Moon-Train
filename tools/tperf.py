import json
from playwright.sync_api import sync_playwright
exec([l for l in open('tint.py').read().splitlines() if l.startswith('INIT=')][0]) if False else None
src=open('tint.py').read(); exec(src[src.index('INIT="""'):src.index('def errh')])
exec([l for l in open('ttrs3d.py').read().splitlines() if l.startswith('BASE=')][0])
MODS={'timeriftSea':('TRS3D','LS'),'reverseRealm':('RR3D','LSX'),'boundlessCorridor':('BC3D','LSX'),'starIslands':('SI3D','LSX')}
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    pg=b.new_page(viewport={'width':1280,'height':720})
    pg.add_init_script(INIT+''.join(f"window.{m[0]}_TEST=true;" for m in MODS.values())); pg.goto('http://127.0.0.1:8766/'); pg.wait_for_timeout(900); ev=pg.evaluate
    ev(BASE+"state.currentPhase='docked';state.currentCarriage='cab';save();PANO.active=null;RUNNING=true;render()")
    def dc():
        ev("window.__f0=0;window.__d0=window.__dc;window.__t0=performance.now();(function f(){ if(window.__f0<6){ window.__f0++; requestAnimationFrame(f);} })()"); pg.wait_for_function("window.__f0>=6",timeout=60000)
        return ev("Math.round((window.__dc-window.__d0)/6)")
    for loc,(M,K) in MODS.items():
        ev(f"state.currentPhase='docked';render();state.currentLocation='{loc}';state.exitFrom='cab';state.currentPhase='outside';save();render()")
        pg.wait_for_function(f"{M}.ready||{M}.failed",timeout=120000); pg.wait_for_timeout(2500)
        a=dc(); n=ev(f"(()=>{{let m=0,c=0;{M}.{K}.root.traverse(o=>{{if(o.isMesh||o.isPoints||o.isLine){{m++; if(o.castShadow)c++;}}}});return [m,c]}})()")
        ev(f"{M}.{K}.root.visible=false"); bb=dc(); ev(f"{M}.{K}.root.visible=true")
        print(loc,'total',a,'without landscape',bb,'landscape meshes/casters',n,flush=True)
    b.close()
