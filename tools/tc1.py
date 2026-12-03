from playwright.sync_api import sync_playwright
from PIL import Image
src=open('theroes.py').read(); exec(src[src.find('def BASE'):src.find('\n',src.find('def BASE'))])
R=[]; ok=lambda n,c,x='': (R.append((n,bool(c))),print(('PASS ' if c else 'FAIL ')+n,x,flush=True))
def dr(pg,ms=25000):
    ev=pg.evaluate; t=0; txt=[]
    while t<ms:
        if ev("!!document.querySelector('#layer .dlg,#layer .cine,#layer .board')"):
            txt.append(ev("(document.querySelector('#layer .dlg,#layer .cine,#layer .board')||{}).innerText||''"))
            if ev("!!document.querySelector('#layer .dlg .chs button')"): ev("[...document.querySelectorAll('#layer .dlg .chs button')].pop().click()")
            elif ev("!!document.querySelector('#layer .board')"): ev("document.querySelector('#layer .board #hi,#layer .board button')?.click()")
            else: ev("document.querySelector('#layer .cine')?.click();document.querySelector('#layer .dlg .box')?.click();document.querySelector('#layer .dlg')?.click()")
            pg.wait_for_timeout(450); t+=450
        else:
            pg.wait_for_timeout(700); t+=700
            if not ev("!!document.querySelector('#layer .dlg,#layer .cine,#layer .board')"): break
    return ' | '.join(txt)
shots=[]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    pg=b.new_page(viewport={'width':1280,'height':720}); ev=pg.evaluate; errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)[:300]))
    pg.add_init_script("window.CHAP_TEST=1;window.DF3D_TEST=true;window.LOCK_TEST=1"); pg.goto('http://127.0.0.1:8766/'); pg.wait_for_timeout(1000)
    ev(BASE('dawnForest')+"state.currentPhase='outside';state.currentCarriage='cab';save();PANO.active=null;RUNNING=true;render()")
    pg.wait_for_function("DF3D.ready||DF3D.failed",timeout=150000); pg.wait_for_timeout(2000); dr(pg)
    ok('0 chapter 1 meeting is waiting here',ev("chapMeetWait(1)"))
    pg.wait_for_timeout(2500)
    c=ev("DF3D.c1&&{n:DF3D.c1.prints.length,prog:DF3D.c1.prog}"); ok('1 footprints are laid out from the train to the old tree',c and c['n']>40,c)
    hud=ev("(document.getElementById('act3d')||{}).innerText||''"); on=ev("!!document.querySelector('#act3d.on')")
    print('busy:',ev("[...document.querySelectorAll('#layer .dlg,#layer .cine,#layer .ov')].map(e=>e.className).join(',')"))
    ok('2 guide panel shows: title + what to do + count',on and '會走路的老樹' in hud and '腳印' in hud and '跟著它走' in hud,hud.replace('\n',' / '))
    ok('3 the old generic guide dots are off for this target',ev("ACT3D.suppress.has('out-hero1-df')"))
    pp=ev("DF3D.c1.prints[0]"); ev(f"Object.assign(DF3D.P,{{x:{pp['x']}-4,y:DF3D.gy({pp['x']},{pp['z']})+2,z:{pp['z']}+6,vx:0,vy:0,vz:0}}); DF3D.P.yaw=Math.atan2(DF3D.c1.prints[6].x-DF3D.P.x,DF3D.c1.prints[6].z-DF3D.P.z); DF3D.P.pitch=-.3")
    pg.wait_for_timeout(3500); pg.screenshot(path='c1_a.png'); shots.append('c1_a.png')
    n=c['n']; texts=set()
    for i in range(0,n,3):
        q=ev(f"DF3D.c1.prints[{i}]"); nx=ev(f"DF3D.c1.prints[{min(n-1,i+5)}]")
        ev(f"Object.assign(DF3D.P,{{x:{q['x']},y:DF3D.gy({q['x']},{q['z']})+2,z:{q['z']},vx:0,vy:0,vz:0}}); DF3D.P.yaw=Math.atan2(({nx['x']})-({q['x']}),({nx['z']})-({q['z']})); DF3D.P.pitch=-.28"); pg.wait_for_timeout(450)
        texts.add(ev("(document.querySelector('#act3d .tx')||{}).textContent||''"))
        if i in (int(n*.45)//3*3,): pg.wait_for_timeout(2500); pg.screenshot(path='c1_b.png'); shots.append('c1_b.png')
    pr=ev("DF3D.c1.prog"); ok('4 walking along lights up the trail (progress follows you)',pr>=n-4,(pr,n))
    ok('5 the guide text changes as you go (several story lines)',len([t for t in texts if t])>=3,texts)
    h=ev("DF3D.marks.find(m=>m.id==='out-hero1-df').p"); ev(f"Object.assign(DF3D.P,{{x:{h[0]}-4,y:DF3D.gy({h[0]}-4,{h[2]}+5)+2,z:{h[2]}+5,vx:0,vy:0,vz:0}}); DF3D.P.yaw=Math.atan2(4,-5); DF3D.P.pitch=.05")
    pg.wait_for_timeout(3500); hud=ev("(document.getElementById('act3d')||{}).innerText||''")
    ok('6 at the old tree: tells you how to greet it',('E' in hud or '點一下' in hud) and '打招呼' in hud,hud.replace('\n',' / '))
    pg.screenshot(path='c1_c.png'); shots.append('c1_c.png')
    ev("HSDEF.find(x=>x.id==='out-hero1-df').act()"); t=dr(pg,40000)
    ok('7 greeting it: the old tree boards (chapter hero met)',not ev("chapMeetWait(1)") and ev("aboard('treeling')"),t[:120])
    pg.wait_for_timeout(1500); hud=ev("(document.getElementById('act3d')||{}).innerText||''"); ok('8 the panel says it followed you, then goes away',('跟著你走回了列車' in hud) or not ev("!!document.querySelector('#act3d.on')"),hud)
    pg.wait_for_timeout(5000); ok("9 footprints cleared, guide dots restored",ev("!DF3D.c1.g")and not ev("ACT3D.suppress.has('out-hero1-df')"))
    ok('Z no page errors',not errs,errs[:3]); b.close()
ims=[Image.open(f).resize((640,360)) for f in shots]; S=Image.new('RGB',(1280,720)); [S.paste(im,((i%2)*640,(i//2)*360)) for i,im in enumerate(ims[:4])]; S.save('c1_sheet.png')
print('ALL PASS' if all(x for _,x in R) else 'SOME FAIL', sum(x for _,x in R),'/',len(R))
