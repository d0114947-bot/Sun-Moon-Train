"""2026-12-05 回饋：日界／月界由劇情發現、另一面才有的採集點"""
from playwright.sync_api import sync_playwright
R=[]; ok=lambda n,c,x='': (R.append((n,bool(c))),print(('PASS ' if c else 'FAIL ')+n,'' if c else x,flush=True))
DF=eval([l for l in open('tfauna.py').read().splitlines() if l.startswith('BASE=')][0].split('=',1)[1])
def drain(pg,ms=15000):
    ev=pg.evaluate; t=0; seen=''
    while t<ms:
        if ev("!!document.querySelector('#layer .dlg')"): seen+=ev("document.querySelector('#layer .dlg').innerText")+'|'; ev("document.querySelector('#layer .dlg .box')?.click()"); pg.wait_for_timeout(120); ev("document.querySelector('#layer .dlg')?.click()"); pg.wait_for_timeout(200); t+=320
        else:
            pg.wait_for_timeout(500); t+=500
            if not ev("!!document.querySelector('#layer .dlg')") and seen: return seen
    return seen
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    pg=b.new_page(viewport={'width':1280,'height':720}); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)[:300]))
    pg.add_init_script("window.LOCK_TEST=1;window.DF3D_TEST=true;window.DIM_TEST=1"); pg.goto('http://127.0.0.1:8766/'); pg.wait_for_timeout(1000); ev=pg.evaluate
    ev(DF.replace("save();PANO.active","state.companion=null;delete state.storyFlags.dimTold;delete state.storyFlags.dimSeen;state.forage=null;save();PANO.active"))
    pg.wait_for_function("DF3D.ready||DF3D.failed",timeout=180000); pg.wait_for_timeout(1500)
    ev("closeAll();document.querySelectorAll('#layer .dlg,#layer .cine,#layer .ov').forEach(e=>e.remove())")
    s=drain(pg,30000)
    ok('A1 after flying a bit: the spirit remembers — the same place has another side (V / top-right)', '另一面' in s and ('V' in s), s[:300])
    ok('A2 the sun/moon toggle glows', ev("!!document.querySelector('.si3d .si-dim.call')"))
    ids=ev("DF3D.marks.map(m=>m.id)"); ok('B1 one forage spot is not on this side', not any(i.startswith('out-f1') for i in ids) and any(i.startswith('out-f0') for i in ids), ids)
    pg.keyboard.press('KeyV'); pg.wait_for_timeout(2500); s=drain(pg,20000)
    ok('B2 after switching: "only on this side" line', '只在這一面' in s, s[:200])
    ids=ev("DF3D.marks.map(m=>m.id)"); ok('B3 the other-side forage spot appears', any(i.startswith('out-f1') for i in ids), ids)
    ok('B4 toggle stops glowing', not ev("!!document.querySelector('.si3d .si-dim.call')"))
    # 飛翔的聲音
    ev("window.__nz=[];const n0=SFX.noise.bind(SFX);SFX.noise=(d,a,b,v)=>{window.__nz.push(a);return n0(d,a,b,v)};SFX.on=()=>true;window.__iv=setInterval(()=>{Object.assign(DF3D.P,{y:80,vx:18,vz:0,vy:0,bst:0})},30)")
    print('DBG2',ev("(()=>{ try{ const M=[SI3D,RR3D,TRS3D,BC3D,DF3D,SV3D].find(m=>{ try{ return m.on()&&m.ready; }catch(e){ return false; } }); return [SFX.on(),!!M,M&&JSON.stringify(M.P),RUNNING]; }catch(e){ return 'ERR '+e; } })()"))
    pg.wait_for_timeout(9000); n1=ev("window.__nz.filter(a=>a===760).length")
    ok('C1 flying: wing flaps', n1>=1, [n1,ev("[RUNNING,document.hidden,state.currentPhase,!!document.querySelector('#layer .dlg,#layer .cine,#layer .ov:not(.closing)'),[...document.querySelectorAll('#layer > *')].map(e=>e.className).join(','),typeof FLYSND,FLYSND.last]")])
    ev("clearInterval(window.__iv);window.__nz=[];window.__iv=setInterval(()=>{Object.assign(DF3D.P,{y:80,vx:40,vz:0,vy:0,bst:1})},30)")
    pg.wait_for_timeout(9000); z=ev("window.__nz"); ev("clearInterval(window.__iv)")
    ok('C2 dashing: a different, rushing wind sound', 2600 in z and 1900 in z and z.count(760)<=1, z[:10])
    # 隱藏的地方：先「牠往那邊過去」，再出現只有圖的發現畫面
    pg2=b.new_page(viewport={'width':1280,'height':720}); pg2.add_init_script("window.LOCK_TEST=1"); pg2.goto('http://127.0.0.1:8766/'); pg2.wait_for_timeout(1000); e2=pg2.evaluate
    e2(DF.replace("state.currentLocation='dawnForest'","state.currentLocation='starIslands'").replace("save();PANO.active","state.visitedLocations.push('starIslands');state.discoveredLifeforms.push('sola');state.passengers.sola={stage:2,talks:3,records:[],aboard:true,left:false,boardedJourney:1,zone:PASSENGERS.sola.zone};state.companion='sola';state.hiddenFound={};save();PANO.active")); pg2.wait_for_timeout(1200)
    e2("closeAll();document.querySelectorAll('#layer .dlg,#layer .cine,#layer .ov').forEach(e=>e.remove())"); print('hid',e2("hiddenNow()&&hiddenNow().id"))
    e2("hiddenOpen()"); pg2.wait_for_timeout(600)
    ok('D1 first: the passenger heads over there (a line), no window yet', '游過去' in e2("(document.querySelector('#layer .dlg')||{innerText:''}).innerText") and not e2("!!document.querySelector('#layer .ov.hidov')"))
    for _ in range(6):
        if e2("!!document.querySelector('#layer .dlg')"): e2("document.querySelector('#layer .dlg').click()"); pg2.wait_for_timeout(300)
    pg2.wait_for_timeout(1500); t=e2("(document.querySelector('#layer .ov.hidov')||{innerText:''}).innerText")
    ok('D2 then the find: picture with the text under it, no dark panel, no memory-crystal line', e2("!!document.querySelector('#layer .ov.hidov .hid-pic img')") and '隱藏的潮池' in t and '回憶水晶' not in t and '游過去' not in t, t)
    ok('D3 picture comes before the title', e2("(()=>{ const p=document.querySelector('#layer .ov.hidov .panel'); return p.firstElementChild.classList.contains('hid-pic'); })()"))
    pg2.close()
    ok('Z no errors',not errs,errs[:2])
    print('SUMMARY',sum(1 for r in R if r[1]),'/',len(R)); b.close()
