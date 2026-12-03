import sys
from playwright.sync_api import sync_playwright
from PIL import Image
tag=sys.argv[1]
src=open('tbc.py').read(); exec([l for l in src.splitlines() if l.startswith('BASE=')][0])
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    pg=b.new_page(viewport={'width':1280,'height':720}); ev=pg.evaluate; W=pg.wait_for_timeout; errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('console',lambda m:errs.append(m.text[:300]) if m.type=='error' and 'TUNNEL' not in m.text else None)
    pg.add_init_script("window.CHAP_TEST=1;window.BC3D_TEST=true;window.LOCK_TEST=1"); pg.goto('http://127.0.0.1:8766/'); W(1000)
    def cinetext():
        return pg.inner_text('#layer .cine') if ev("!!document.querySelector('#layer .cine')") else ''
    def drain(ms=20000):
        t=0; seen=[]
        while t<ms:
            if ev("!!document.querySelector('#layer .cine')"): seen.append(cinetext()); ev("document.querySelector('#layer .cine').click()")
            elif ev("!!document.querySelector('#layer .dlg')"):
                tx=pg.inner_text('#layer .dlg'); seen.append(tx)
                if ev("!!document.querySelector('#layer .dlg .chs button')"): ev("[...document.querySelectorAll('#layer .dlg .chs button')].pop().click()"); W(300); continue
                if seen.count(tx)>3: ev("document.querySelector('#layer .dlg').remove()"); continue
                ev("document.querySelector('#layer .dlg .box')?.click();document.querySelector('#layer .dlg')?.click()")
            elif ev("!!document.querySelector('#layer .board')"): ev("document.querySelector('#layer .board #hi')?.click()")
            else:
                W(500); t+=500
                if not ev("!!document.querySelector('#layer .dlg,#layer .cine,#layer .board')"): W(1200); t+=1200
                if not ev("!!document.querySelector('#layer .dlg,#layer .cine,#layer .board')"): return seen
            W(150); t+=150
        return seen
    ev(BASE+"state.currentLocation='boundlessCorridor';state.currentCarriage='cab';state.storyFlags.dragonLore=['dl_wall','dl_ferry','dl_dimming','dl_name'];state.clues=['clue_dragon'];state.unlockedLocations.push('reverseRealm','boundlessCorridor');state.visitedLocations.push('boundlessCorridor');delete state.chap;save();render()"); W(1500); drain()
    ev("closeAll();state.currentPhase='voyage';state.voyage={from:'dawnForest',to:'boundlessCorridor',progress:1,evt:true,sky:null};sqSet('b',1);voyageArrive()"); drain(30000)
    ev("closeAll();document.querySelectorAll('.toast').forEach(e=>e.remove());state.currentPhase='outside';PANO.active=null;RUNNING=true;render()")
    pg.wait_for_function("BC3D.ready||BC3D.failed",timeout=150000); W(4000)
    clr="closeAll();document.querySelectorAll('#layer .dlg,#layer .cine,#layer .ov,#announce,.toast').forEach(e=>e.remove())"
    ev(clr); P0=ev("({...BC3D.P})")
    views=[("a",f"{{x:{P0['x']},y:{P0['y']},z:{P0['z']},yaw:{P0['yaw']},pitch:{P0['pitch']}}}"),
           ("b","(()=>{const c=BC3D.STAIR_C;return {x:c[0],y:c[1]+18,z:c[2]+70,yaw:Math.PI,pitch:-.2};})()"),
           ("c","(()=>{const c=BC3D.DESK_C;return {x:c[0]+6,y:c[1]+8,z:c[2]+30,yaw:Math.PI,pitch:-.15};})()"),
           ("d","{x:0,y:7,z:BC3D.CZ1+40,yaw:Math.PI,pitch:0}")]
    shots=[]
    for side in ['day','moon']:
        if side=='moon':
            ev("BC3D.dimToggle()"); W(7000); ev(clr)
        for n,v in views:
            ev(f"Object.assign(BC3D.P,{v},{{vx:0,vy:0,vz:0}})"); W(3500); ev(clr); f=f'bs_{tag}_{side}_{n}.png'; pg.screenshot(path=f); shots.append(f)
    print('errs',errs[:3])
    ims=[Image.open(f).resize((640,360)) for f in shots]
    for k in range(2):
        S2=Image.new('RGB',(1280,720)); [S2.paste(im,((i%2)*640,(i//2)*360)) for i,im in enumerate(ims[k*4:k*4+4])]; S2.save(f'bs_{tag}_sheet{k}.png')
    b.close()
