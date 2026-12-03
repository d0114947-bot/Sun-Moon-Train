import sys
from playwright.sync_api import sync_playwright
from PIL import Image
tag=sys.argv[1]
exec([l for l in open('ttrs3d.py').read().splitlines() if l.startswith('BASE=')][0])
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    pg=b.new_page(viewport={'width':1280,'height':720}); ev=pg.evaluate; W=pg.wait_for_timeout; errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('console',lambda m:errs.append(m.text[:300]) if m.type=='error' and 'TUNNEL' not in m.text else None)
    pg.add_init_script("window.TRS3D_TEST=true; window.LOCK_TEST=1"); pg.goto('http://127.0.0.1:8766/'); W(1000)
    ev(BASE+"state.currentPhase='outside';state.currentCarriage='cab';save();PANO.active=null;RUNNING=true;render()")
    pg.wait_for_function("TRS3D.ready||TRS3D.failed",timeout=120000); W(3000)
    clr="closeAll();document.querySelectorAll('#layer .dlg,#layer .cine,#layer .ov,#announce,.toast').forEach(e=>e.remove())"
    ev(clr); P0=ev("({...TRS3D.P})")
    views=[("a",f"{{x:{P0['x']},y:{P0['y']},z:{P0['z']},yaw:{P0['yaw']},pitch:{P0['pitch']}}}"),
           ("b",f"{{x:{P0['x']}+60,y:60,z:{P0['z']}-40,yaw:{P0['yaw']}+.4,pitch:-.18}}"),
           ("c","{x:-60,y:TRS3D.floorH(-60,230)+14,z:230,yaw:Math.PI,pitch:-.25}"),
           ("d","{x:-200,y:-120,z:-700,yaw:0,pitch:.1}")]
    shots=[]
    for side in ['moon','day']:
        if side=='day':
            ev("TRS3D.dimToggle()"); W(6000); ev(clr)
        for n,v in views:
            ev(f"Object.assign(TRS3D.P,{v},{{vx:0,vy:0,vz:0}})"); W(3000); f=f'ts_{tag}_{side}_{n}.png'; pg.screenshot(path=f); shots.append(f)
    print('errs',errs[:3])
    ims=[Image.open(f).resize((640,360)) for f in shots]
    for k in range(2):
        S2=Image.new('RGB',(1280,720)); [S2.paste(im,((i%2)*640,(i//2)*360)) for i,im in enumerate(ims[k*4:k*4+4])]; S2.save(f'ts_{tag}_sheet{k}.png')
    b.close()
