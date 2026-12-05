"""2026-12-05 回饋（下車）：邀請視窗、E 的字、邊飛邊說話、帶路的銀河"""
from playwright.sync_api import sync_playwright
R=[]; ok=lambda n,c,x='': (R.append((n,bool(c))),print(('PASS ' if c else 'FAIL ')+n,'' if c else x,flush=True))
DF=eval([l for l in open('tfauna.py').read().splitlines() if l.startswith('BASE=')][0].split('=',1)[1])
def board(ids,st=2,tk=3): return "".join(f"state.discoveredLifeforms.push('{i}');state.passengers['{i}']={{stage:{st},talks:{tk},records:[],aboard:true,left:false,boardedJourney:1,zone:PASSENGERS['{i}'].zone}};" for i in ids)
CLR="closeAll();document.querySelectorAll('#layer .dlg,#layer .cine,#layer .ov,#announce,.toast').forEach(e=>e.remove())"
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    # 邀請視窗（2D 就看得到）
    pg=b.new_page(viewport={'width':1280,'height':800}); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)[:300]))
    pg.add_init_script("window.LOCK_TEST=1"); pg.goto('http://127.0.0.1:8766/'); pg.wait_for_timeout(1000); ev=pg.evaluate
    ev(DF.replace("state.currentPhase='outside'","state.currentPhase='docked'").replace("save();PANO.active","state.currentCarriage='cab';"+board(['pyro','felinia'])+"state.req={pyro:{st:'on',j:1}};save();PANO.active")); pg.wait_for_timeout(1200); ev(CLR)
    ev("exitChooser(()=>{})"); pg.wait_for_timeout(800)
    t=ev("document.querySelector('.comp-ov').innerText")
    ok('A1 invite window: one card per passenger with its picture + why to invite, and 自己下車', ev("document.querySelectorAll('.comp-ov .comp-card').length")==3 and ev("document.querySelectorAll('.comp-ov .comp-card .cc-pic img, .comp-ov .comp-card .cc-pic svg').length")>=2 and '自己下車' in t and '牠拜託過你的事' in t, t)
    ok('A2 the long paragraph is gone', '熟悉的乘客可以陪你走走' not in t and '車門' not in t)
    pg.screenshot(path='fb_invite.png'); ok('A3 no errors',not errs,errs[:2]); pg.close()
    # 3D：一起下車
    pg=b.new_page(viewport={'width':1280,'height':720}); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)[:300]))
    pg.add_init_script("window.LOCK_TEST=1;window.DF3D_TEST=true"); pg.goto('http://127.0.0.1:8766/'); pg.wait_for_timeout(1000); ev=pg.evaluate
    ev(DF.replace("save();PANO.active","state.companion='pyro';"+board(['pyro'])+"state.req={pyro:{st:'on',j:1}};save();PANO.active"))
    pg.wait_for_function("DF3D.ready||DF3D.failed",timeout=180000); pg.wait_for_timeout(1500); ev(CLR)
    ok('B1 arriving: lines appear while flying (spirit + the passenger) as a light line, not a dialogue box', ev("(()=>{ return new Promise(r=>{ const seen=[]; const t0=Date.now(); const iv=setInterval(()=>{ document.querySelectorAll('#layer .dlg').forEach(d=>d.remove()); const e=document.querySelector('.fc-say.on'); if(e&&!seen.includes(e.innerText)) seen.push(e.innerText); if(seen.length>=2||Date.now()-t0>30000){ clearInterval(iv); r(seen.length>=2&&seen.some(x=>x.includes('燼角巨獸'))); } },200); }); })()"))
    print('DBG',ev("[FC.k,FC.q.length,FC.busy,!!FC_M(),state.currentPhase,[...document.querySelectorAll('#layer > *')].map(e=>e.className).join(','),(document.querySelector('.fc-say')||{innerText:'none'}).innerText]"))
    pg.screenshot(path='fb_chat.png')
    ev("Object.assign(DF3D.P,{vx:0,vy:0,vz:0})")
    m=ev("(()=>{ const m=DF3D.marks.find(x=>x.id.startsWith('out-comp')); return m&&m.p; })()")
    if m: ev(f"Object.assign(DF3D.P,{{x:{m[0]}+2,z:{m[2]}+2}})"); pg.wait_for_timeout(1500)
    lab=ev("(document.querySelector('.si3d .si-pr:not([hidden])')||{innerText:''}).innerText")
    ok('C1 no E prompt next to the passenger (it talks by itself)', '燼角巨獸' not in lab, lab)
    sp=ev("(()=>{const m=DF3D.marks.find(m=>m.id==='out-tree'); return m&&m.p;})()")
    ev(f"Object.assign(DF3D.P,{{x:{sp[0]}+260,z:{sp[2]}+260,vx:0,vy:0,vz:0}})"); pg.wait_for_timeout(5000)
    rib=ev("(()=>{ const m=DF3D.marks.find(x=>x.cv); return m&&m.cv.rib?[m.cv.rib.visible,+m.cv.rib.material.opacity.toFixed(2)]:null; })()")
    ok('D1 the passenger leads the way: a milky-way ribbon links you to it', rib and rib[0] and rib[1]>.3, rib)
    pg.screenshot(path='fb_ribbon.png')
    ok('Z no errors',not errs,errs[:2]); pg.close()
    # 只有牠知道的地方：索拉水母帶路到「浮島漂走的痕跡」
    exec([l for l in open('ttrs3d.py').read().splitlines() if l.startswith('BASE=')][0])
    pg=b.new_page(viewport={'width':1280,'height':720}); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)[:300]))
    pg.add_init_script("window.LOCK_TEST=1;window.SI3D_TEST=true"); pg.goto('http://127.0.0.1:8766/'); pg.wait_for_timeout(1000); ev=pg.evaluate
    ev(BASE.replace("'timeriftSea'","'starIslands'")+"state.companion='sola';"+board(['sola'])+"state.places=[];state.req={};state.req2={};state.currentPhase='outside';state.currentCarriage='cab';save();PANO.active=null;RUNNING=true;render()")
    pg.wait_for_function("SI3D.ready||SI3D.failed",timeout=180000); pg.wait_for_timeout(1500); ev(CLR)
    sp=ev("SI3D.marks.find(m=>m.id==='out-drift').p")
    ev(f"Object.assign(SI3D.P,{{x:{sp[0]}+220,y:{sp[1]}+10,z:{sp[2]}+220,vx:0,vy:0,vz:0}})"); pg.wait_for_timeout(5000)
    rib=ev("(()=>{ const m=SI3D.marks.find(x=>x.cv); return m&&m.cv.rib?[m.cv.rib.visible,+m.cv.rib.material.opacity.toFixed(2)]:null; })()")
    ok('E1 索拉水母 leads you to the place only it knows, with the milky-way ribbon', rib and rib[0] and rib[1]>.3, rib)
    for k in range(10):
        f=1-(k+1)/10; ev(f"Object.assign(SI3D.P,{{x:{sp[0]}+220*{f}+6,z:{sp[2]}+220*{f}+6,vx:0,vy:0,vz:0}})"); pg.wait_for_timeout(1200); ev("document.querySelectorAll('#layer .dlg').forEach(d=>d.remove())")
    for _ in range(30):
        if ev("(state.places||[]).includes('sola')||!!document.querySelector('#layer .ov')"): break
        ev("document.querySelectorAll('#layer .dlg').forEach(d=>d.remove())"); pg.wait_for_timeout(1000)
    print('DBG3',ev("(()=>{const m=SI3D.marks.find(x=>x.cv); return [m.cv.pos,SI3D.P.x,SI3D.P.z,COMPV.busy,COMPV.done,placeSpot('sola')]})()"))
    ok('E2 arriving there opens it', ev("(state.places||[]).includes('sola')") or ev("!!document.querySelector('#layer .ov')"))
    ok('E3 no errors',not errs,errs[:2])
    print('SUMMARY',sum(1 for r in R if r[1]),'/',len(R)); b.close()
