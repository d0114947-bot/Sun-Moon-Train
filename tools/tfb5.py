"""2026-12-06：3D 的聲音跟著距離；熱點的光會閃但不過曝；車廂界染拿掉；開場轉慢"""
from playwright.sync_api import sync_playwright
R=[]; ok=lambda n,c,x='': (R.append((n,bool(c))),print(('PASS ' if c else 'FAIL ')+n,'' if c else x,flush=True))
DF=eval([l for l in open('tfauna.py').read().splitlines() if l.startswith('BASE=')][0].split('=',1)[1])
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    pg=b.new_page(viewport={'width':1280,'height':720}); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)[:300]))
    pg.add_init_script("window.LOCK_TEST=1;window.DF3D_TEST=true"); pg.goto('http://127.0.0.1:8766/'); pg.wait_for_timeout(1000); ev=pg.evaluate
    ev(DF.replace("save();PANO.active","state.companion=null;state.storyFlags.dimTold=1;state.storyFlags.dimSeen=1;save();PANO.active"))
    pg.wait_for_function("DF3D.ready||DF3D.failed",timeout=180000); pg.wait_for_timeout(1500); ev("closeAll()")
    A=ev("DF3D.amb.map(a=>a[0])"); ok('A1 the forest has sound sources (birds, stream…)', 'bird' in A and 'stream' in A, sorted(set(A)))
    ev("window.__t=[];const t0=SFX.tone.bind(SFX),n0=SFX.noise.bind(SFX);SFX.tone=(f,d,du,ty,v)=>{window.__t.push(['t',f,v]);return t0(f,d,du,ty,v)};SFX.noise=(du,a,b2,v)=>{window.__t.push(['n',a,v]);return n0(du,a,b2,v)};SFX.on=()=>true")
    bd=ev("DF3D.amb.find(a=>a[0]==='bird')")
    ev(f"window.__iv=setInterval(()=>{{ const b=DF3D.amb.find(a=>a[0]==='bird'); if(b) Object.assign(DF3D.P,{{x:b[1]+4,y:b[2],z:b[3]+4,vx:0,vy:0,vz:0}}); }},40)"); ev("window.__t=[]"); pg.wait_for_timeout(9000)
    near=ev("window.__t.filter(x=>x[0]==='t'&&x[1]>=2600&&x[1]<4000)"); ev("clearInterval(window.__iv)")
    ok('B1 close to a bird: you hear it chirp', len(near)>=2, len(near))
    ev("Object.assign(DF3D.P,{x:900,y:300,z:900,vx:0,vy:0,vz:0});window.__iv=setInterval(()=>Object.assign(DF3D.P,{x:900,y:300,z:900,vx:0,vy:0,vz:0}),40);window.__t=[]"); pg.wait_for_timeout(8000)
    far=ev("window.__t.filter(x=>x[0]==='t'&&x[1]>=2600&&x[1]<4000).length"); ev("clearInterval(window.__iv)")
    ok('B2 far away: silent', far==0, far)
    v1=ev("(()=>{ const s=DF3D.amb.find(a=>a[0]==='stream'&&a[1]===0); return s; })()")
    ev(f"window.__iv=setInterval(()=>Object.assign(DF3D.P,{{x:{v1[1]},y:6,z:{v1[3]}+3,vx:0,vy:0,vz:0}}),40);window.__t=[]"); pg.wait_for_timeout(6000)
    nv=ev("window.__t.filter(x=>x[0]==='n'&&x[1]===900).map(x=>x[2])"); ev("clearInterval(window.__iv)")
    ev(f"window.__iv=setInterval(()=>Object.assign(DF3D.P,{{x:{v1[1]},y:6,z:{v1[3]}+50,vx:0,vy:0,vz:0}}),40)"); pg.wait_for_timeout(2500); ev("window.__t=[]"); pg.wait_for_timeout(6000)
    fv=ev("window.__t.filter(x=>x[0]==='n'&&x[1]===900).map(x=>x[2])"); ev("clearInterval(window.__iv)")
    ok('B3 the stream is louder up close than a bit away', nv and (not fv or max(nv)>fv[-1]*1.5), (nv[:3],fv[:3]))
    # 熱點的光：會閃，有上限
    g=ev("(()=>{ const m=DF3D.marks.find(m=>m.glow&&(m.glow.mat||m.glow.halo)); if(!m) return null; const vals=[]; return new Promise(r=>{ let n=0; const iv=setInterval(()=>{ vals.push(m.glow.mat?m.glow.mat.uniforms.u.value:m.glow.halo.material.opacity); if(++n>=25){ clearInterval(iv); r(vals); } },200); }); })()")
    ok('C1 glowing hotspots flicker (the light changes over time)', g and max(g)-min(g)>.02, g and [round(min(g),3),round(max(g),3)])
    ok('C2 and never too bright', g and max(g)<=.6)
    ok('Z no errors',not errs,errs[:2]); pg.close()
    # 2D：車廂界染歸零；開場轉身變慢
    pg=b.new_page(); pg.add_init_script("window.LOCK_TEST=1"); pg.goto('http://127.0.0.1:8766/'); pg.wait_for_timeout(1000); ev=pg.evaluate
    ev("state.carPol={habitat:40,nature:20};save()"); pg.wait_for_timeout(2500)
    ok('D1 carriage taint is gone (old saves cleared too)', not any(v>0 for v in (ev("state.carPol")or{}).values()), ev("state.carPol"))
    ok('D2 the spirit gains taint more slowly', ev("TAINT_GAIN.moon.cross")<=5 and ev("TAINT_GAIN.sun.out")<=2)
    print('SUMMARY',sum(1 for r in R if r[1]),'/',len(R)); b.close()
