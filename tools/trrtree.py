import sys
from playwright.sync_api import sync_playwright
from PIL import Image
tag=sys.argv[1]
base=[l for l in open('trr3d.py').read().splitlines() if l.strip().startswith('base=')][0].strip(); exec(base)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    pg=b.new_page(viewport={'width':1280,'height':720}); ev=pg.evaluate; W=pg.wait_for_timeout; errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('console',lambda m:errs.append(m.text[:300]) if m.type=='error' and 'TUNNEL' not in m.text else None)
    pg.add_init_script("window.RR3D_TEST=true; window.LOCK_TEST=1"); pg.goto('http://127.0.0.1:8766/'); W(1000)
    ev(base+"state.currentPhase='outside';state.currentCarriage='habitat';save();PANO.active=null;RUNNING=true;render()")
    pg.wait_for_function("RR3D.ready||RR3D.failed",timeout=120000); W(2500)
    clr="closeAll();document.querySelectorAll('#layer .dlg,#layer .cine,#layer .ov,#announce,.toast').forEach(e=>e.remove())"
    ev(clr)
    S="RR3D_LAYOUT.start"
    views=[("a",f"{{x:{S}[0],y:{S}[1]+6,z:{S}[2]-20,yaw:0,pitch:-.1}}"),
           ("b",f"{{x:{S}[0]+40,y:{S}[1]+90,z:{S}[2]+200,yaw:.3,pitch:.05}}"),
           ("c","(()=>{const m=RR3D.marks.find(m=>m.id==='out-falls-rr').p;return {x:m[0]+4,y:m[1],z:m[2]-20,yaw:0,pitch:.1};})()"),
           ("d",f"{{x:{S}[0]-30,y:{S}[1]+25,z:{S}[2]+60,yaw:2.6,pitch:-.25}}")]
    TV="(()=>{const S=RR3D_LAYOUT.start, cs=RR3D_LAYOUT.can.filter(c=>c[1]<S[1]+150); const c=cs.reduce((b,c)=>Math.hypot(c[0]-S[0],c[2]-S[2])<Math.hypot(b[0]-S[0],b[2]-S[2])?c:b); return {x:c[0]+40,y:c[1]-10,z:c[2]+50,yaw:Math.atan2(-40,-50),pitch:.08};})()"
    TI="(()=>{const S=RR3D_LAYOUT.start, cs=RR3D_LAYOUT.can.filter(c=>c[1]>S[1]+150); const c=cs.reduce((b,c)=>Math.hypot(c[0]-S[0],c[2]-S[2])<Math.hypot(b[0]-S[0],b[2]-S[2])?c:b); return {x:c[0]+60,y:c[1]-40,z:c[2]+70,yaw:Math.atan2(-60,-70),pitch:.35};})()"
    views=[views[0],("t",TV),("i",TI),views[1]]
    shots=[]
    for side in ['day','moon']:
        if side=='moon':
            ev("RR3D.dimToggle()"); 
            try: pg.wait_for_function("RR3D.zoo.moon>.97",timeout=90000)
            except Exception: pass
            ev(clr)
        for n,v in views:
            ev(f"Object.assign(RR3D.P,{v},{{vx:0,vy:0,vz:0}})"); W(2500); f=f'rt_{tag}_{side}_{n}.png'; pg.screenshot(path=f); shots.append(f)
    print('errs',errs[:3])
    ims=[Image.open(f).resize((640,360)) for f in shots]
    for k in range(2):
        S2=Image.new('RGB',(1280,720)); [S2.paste(im,((i%2)*640,(i//2)*360)) for i,im in enumerate(ims[k*4:k*4+4])]; S2.save(f'rt_{tag}_sheet{k}.png')
    b.close()
