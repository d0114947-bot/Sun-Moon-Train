from playwright.sync_api import sync_playwright
src=open('theroes.py').read(); exec(src[src.find('def BASE'):src.find('\n',src.find('def BASE'))])
exec(open('tc1.py').read().split('def dr(pg')[1].join(['def dr(pg','']) if False else 'def dr(pg'+open('tc1.py').read().split('def dr(pg')[1].split('shots=[]')[0])
R=[]; ok=lambda n,c,x='': (R.append((n,bool(c))),print(('PASS ' if c else 'FAIL ')+n,x,flush=True))
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    pg=b.new_page(viewport={'width':1280,'height':720}); ev=pg.evaluate; errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)[:300]))
    pg.add_init_script("window.CHAP_TEST=1;window.DF3D_TEST=true;window.LOCK_TEST=1"); pg.goto('http://127.0.0.1:8766/'); pg.wait_for_timeout(1000)
    ev(BASE('dawnForest')+"state.currentPhase='outside';state.currentCarriage='cab';save();PANO.active=null;RUNNING=true;render()")
    pg.wait_for_function("DF3D.ready||DF3D.failed",timeout=150000); pg.wait_for_timeout(1500); dr(pg)
    ev("state.chap={said:{},arr:{},ended:[1,2],shown:[1,2],legacy:0};save();render()"); pg.wait_for_timeout(3000); dr(pg)
    ok('0 only chapter 3 meeting active (test override)',ev("chapMeetWait(3)&&!chapMeetWait(1)"))
    c=ev("DF3D.c3&&{n:DF3D.c3.ws.length}"); ok('1 pink mist trail laid out',c and c['n']>15,c)
    hud=ev("(document.getElementById('act3d')||{}).innerText||''"); ok('2 guide: follow the pink mist',('粉色' in hud),hud.replace('\n',' / '))
    n=c['n']
    for i in range(0,n,2):
        q=ev(f"DF3D.c3.ws[{i}]"); ev(f"Object.assign(DF3D.P,{{x:{q['x']},y:DF3D.gy({q['x']},{q['z']})+3,z:{q['z']},vx:0,vy:0,vz:0}})"); pg.wait_for_timeout(350)
    ok('3 following the mist advances',ev("DF3D.c3.prog")>=n-3,ev("DF3D.c3.prog"))
    h=ev("DF3D.marks.find(m=>m.id==='out-hero3-df').p")
    # rush in fast
    ev(f"Object.assign(DF3D.P,{{x:{h[0]}+30,y:DF3D.gy({h[0]}+30,{h[2]}+30)+3,z:{h[2]}+30,vx:-20,vy:0,vz:-20}})"); pg.wait_for_timeout(800)
    ev(f"Object.assign(DF3D.P,{{x:{h[0]}+20,y:DF3D.gy({h[0]}+20,{h[2]}+20)+3,z:{h[2]}+20,vx:-20,vy:0,vz:-20}})"); pg.wait_for_timeout(600)
    hud=ev("(document.querySelector('#act3d .tx')||{}).textContent||''"); ok('4 rushing in: it backs away, the guide says slow down',('太快' in hud) or ('往後一步' in hud),hud)
    ev("HSDEF.find(x=>x.id==='out-hero3-df').act()"); pg.wait_for_timeout(500); t=ev("ACT3D.say||''")
    ok('5 before trust: talking to it only gives a hint (not boarding yet)',ev("chapMeetWait(3)") and ('慢慢靠近' in t),t)
    # stand still near
    for k in range(80):
        ev(f"Object.assign(DF3D.P,{{x:{h[0]}+18,y:DF3D.gy({h[0]}+18,{h[2]}+18)+3,z:{h[2]}+18,vx:0,vy:0,vz:0}}); DF3D.P.yaw=Math.atan2(-18,-18)"); pg.wait_for_timeout(600)
        if ev("DF3D.c3.trust")>=1: break
    ok('6 staying still close by fills trust',ev("DF3D.c3.trust")>=1,ev("DF3D.c3.trust"))
    pg.screenshot(path='c3_trust.png'); hud=ev("(document.getElementById('act3d')||{}).innerText||''"); ok('7 then it comes close; guide tells you to talk',('靠了過來' in hud),hud.replace('\n',' / '))
    ev("HSDEF.find(x=>x.id==='out-hero3-df').act()"); t=dr(pg,40000); ok('8 after trust: meeting proceeds (boarding scene)',('粉白' in t) or ('霧' in t),t[:80])
    ok('Z no page errors',not errs,errs[:3]); b.close()
print('ALL PASS' if all(x for _,x in R) else 'SOME FAIL', sum(x for _,x in R),'/',len(R))
