# 4 個 3D 場景的起始畫面（日界、月界），用來跟插畫對照
from playwright.sync_api import sync_playwright
import sys
tag=sys.argv[1] if len(sys.argv)>1 else 'before'
only=sys.argv[2].split(',') if len(sys.argv)>2 else None
def BASE(loc,dim): return f"document.querySelector('#mainscreen,#mainscreen-out')?.remove();closeAll();state=freshState();state.introDone=true;state.prologueDone=true;state.act3={{entered:true,canDepart:true}};state.journeyCount=8;state.currentLocation='{loc}';state.visitedLocations=['dawnForest','starIslands','reverseRealm','boundlessCorridor','timeriftSea'];state.carSeen=TRAIN.slice();state.annSeen='x';state.storyFlags.metDragon=1;state.currentPhase='outside';state.currentCarriage='cab';state.world=state.world||{{}};state.world.dimension='{dim}';save();PANO.active=null;RUNNING=true;render();"
SC=[('starIslands','SI3D'),('reverseRealm','RR3D'),('timeriftSea','TRS3D'),('boundlessCorridor','BC3D')]
errs=[]
with sync_playwright() as p:
    for loc,mod in SC:
        if only and mod not in only: continue
        for dim in ('sun','moon'):
            b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
            pg=b.new_page(viewport={'width':1280,'height':720}); ev=pg.evaluate; W=pg.wait_for_timeout; E=[]; L=[]
            pg.on('pageerror',lambda e:E.append(str(e))); pg.on('console',lambda m:L.append(m.text[:200]) if m.type=='error' else None)
            pg.add_init_script(f"window.{mod}_TEST=true;window.LOCK_TEST=1"); pg.goto('http://127.0.0.1:8766/'); W(1000)
            ev(BASE(loc,dim)); pg.wait_for_function(f"{mod}.ready||{mod}.failed",timeout=150000); W(2500)
            ev("closeAll();document.querySelectorAll('#layer .dlg,#layer .cine,#announce,.toast').forEach(e=>e.remove())"); W(9000)
            pg.screenshot(path=f'p4_{tag}_{loc}_{dim}.png')
            if E or any('Shader' in l for l in L): errs.append((loc,dim,E[:2],[l for l in L if 'Shader' in l][:1]))
            b.close()
from PIL import Image
for loc,mod in SC:
    if only and mod not in only: continue
    a=Image.open(f'p4_{tag}_{loc}_sun.png').resize((640,360)); b2=Image.open(f'p4_{tag}_{loc}_moon.png').resize((640,360)); c=Image.new('RGB',(1280,360)); c.paste(a,(0,0)); c.paste(b2,(640,0)); c.save(f'p4c_{tag}_{loc}.png')
print('ERRS',errs)
