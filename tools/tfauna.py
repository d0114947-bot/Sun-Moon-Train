from playwright.sync_api import sync_playwright
import sys
tag=sys.argv[1]
BASE="document.querySelector('#mainscreen,#mainscreen-out')?.remove();closeAll();state=freshState();state.introDone=true;state.prologueDone=true;state.act3={entered:true,canDepart:true};state.journeyCount=8;state.currentLocation='dawnForest';state.visitedLocations=['dawnForest'];state.carSeen=TRAIN.slice();state.annSeen='x';state.currentPhase='outside';state.currentCarriage='cab';state.world=state.world||{};state.world.dimension='sun';save();PANO.active=null;RUNNING=true;render();"
R=[]
def ok(n,c,x=''): R.append(bool(c)); print(('PASS ' if c else 'FAIL ')+n,'' if c else x, flush=True)
# 找第一隻某種動物，站到牠旁邊看牠（停住牠，免得跑掉）
POS={'Q':"A.Q&&A.Q.g.parent===F.day",'Qn':"A.Q&&A.Q.g.parent===F.night",'rab':"A.rab",'fly':"A.fly&&A.W.g.parent===F.day",'moth':"A.fly&&A.W.g.parent===F.night",'bird':"A.bird",'jel':"A.jel",'owl':"A.owl"}
def where(ev,k):
    return ev(f"""(()=>{{ const F=DF3D.fauna; const A=F.list.find(A=>{POS[k]}); if(!A) return null; const o=A.Q?A.Q.g:A.W?A.W.g:A.g||A.hd.parent; const v=o.getWorldPosition(o.position.clone()); A.frz=1; return [v.x,v.y,v.z]; }})()""")
errs=[]; logs=[]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    pg=b.new_page(viewport={'width':1280,'height':720}); ev=pg.evaluate; W=pg.wait_for_timeout
    pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('console',lambda m:logs.append(m.text[:300]) if m.type=='error' else None)
    pg.add_init_script("window.DF3D_TEST=true;window.LOCK_TEST=1"); pg.goto('http://127.0.0.1:8766/'); W(1000)
    ev(BASE); pg.wait_for_function("DF3D.ready||DF3D.failed",timeout=150000); W(2000)
    ev("closeAll();document.querySelectorAll('#layer .dlg,#layer .cine,#announce,.toast,.si-lbs').forEach(e=>e.remove())")
    F=ev("(()=>{const F=DF3D.fauna; const c={}; F.list.forEach(A=>{const k=A.Q?(A.Q.g.parent===F.day?'deer':'fox'):A.rab?'rabbit':A.fly?(A.W.g.parent===F.day?'butterfly':'moth'):A.bird?'bird':A.jel?'jelly':'owl'; c[k]=(c[k]||0)+1;}); return c;})()")
    print(F)
    ok('A1 day animals: deer, rabbits, butterflies, birds',all(F.get(k,0)>0 for k in ['deer','rabbit','butterfly','bird']),F)
    ok('A2 moon animals: star foxes, glowing jellies, moon moths, owls',all(F.get(k,0)>0 for k in ['fox','jelly','moth','owl']),F)
    ok('A3 by day only the earth animals are out',ev("DF3D.fauna.day.visible&&!DF3D.fauna.night.visible"))
    def shoot(k,dist,h,name,yaw=None):
        q=where(ev,k)
        if not q: print('none',k); return
        ev(f"Object.assign(DF3D.P,{{x:{q[0]}+{dist},y:{q[1]}+{h},z:{q[2]}+{dist}*.4,vx:0,vy:0,vz:0}}); DF3D.P.yaw=Math.atan2({q[0]}-DF3D.P.x,{q[2]}-DF3D.P.z); DF3D.P.pitch=Math.atan2(({q[1]}+1)-(DF3D.P.y+2.6),Math.hypot({q[0]}-DF3D.P.x,{q[2]}-DF3D.P.z))*.6;")
        W(5000); pg.screenshot(path=f'fa_{tag}_{name}.png')
    shoot('Q',-34,2,'deer'); shoot('rab',-10,1.5,'rabbit'); shoot('fly',-7,1,'butterfly'); 
    # flowers / ferns close-up
    ev("Object.assign(DF3D.P,{x:-60,y:DF3D.gy(-60,40)+3,z:40,vx:0,vy:0,vz:0,yaw:2.2,pitch:-.25})"); W(5000); pg.screenshot(path=f'fa_{tag}_plants.png')
    p0=ev("[DF3D.fauna.list.find(A=>A.Q).x,DF3D.fauna.list.find(A=>A.Q).z]")
    ev(f"Object.assign(DF3D.P,{{x:{p0[0]}+8,y:DF3D.gy({p0[0]}+8,{p0[1]})+2,z:{p0[1]},vx:0,vy:0,vz:0}})"); W(4000)
    m=ev("(()=>{const A=DF3D.fauna.list.find(A=>A.Q); return [A.mode, Math.hypot(A.x-DF3D.P.x,A.z-DF3D.P.z)];})()")
    ok('A4 fly close to a deer: it runs away',m[0]=='flee' or m[1]>20,m)
    pg.keyboard.press('KeyM'); W(25000)
    ok('A5 moon: the creatures change',ev("!DF3D.fauna.day.visible&&DF3D.fauna.night.visible"))
    shoot('Qn',-24,2,'fox'); shoot('jel',-12,1,'jelly'); shoot('moth',-8,1,'moth')
    t=ev("DF3D.TREE"); ev(f"Object.assign(DF3D.P,{{x:{t[0]}+20,y:95,z:{t[2]}+170,vx:0,vy:0,vz:0,yaw:Math.PI,pitch:.05}})"); W(5000); pg.screenshot(path=f'fa_{tag}_owlsky.png')
    ev("Object.assign(DF3D.P,{x:-20,y:5,z:-10,vx:0,vy:0,vz:0,yaw:2.6,pitch:-.3})"); W(5000); pg.screenshot(path=f'fa_{tag}_moonwater.png')
    ok('A6 no page / shader errors',not errs and not any('Shader' in l for l in logs),(errs[:2],logs[:3]))
    b.close()
from PIL import Image
names=['deer','rabbit','butterfly','plants','fox','jelly','moth','owlsky','moonwater']
import os
ims=[Image.open(f'fa_{tag}_{n}.png').resize((640,360)) for n in names if os.path.exists(f'fa_{tag}_{n}.png')]
for i in range(0,len(ims),4):
    c=Image.new('RGB',(1280,720)); [c.paste(im,((j%2)*640,(j//2)*360)) for j,im in enumerate(ims[i:i+4])]; c.save(f'fa_{tag}_sheet{i//4}.png')
print('ALL PASS' if all(R) else 'SOME FAIL')
