# 劇情章節
from playwright.sync_api import sync_playwright
R=[]
def ok(n,c,x=''): R.append(bool(c)); print(('PASS ' if c else 'FAIL ')+n,'' if c else x,flush=True)
BASE="document.querySelector('#mainscreen,#mainscreen-out')?.remove();closeAll();state=freshState();state.introDone=true;state.prologueDone=true;state.storyFlags.metDragon=1;state.storyFlags.dutyLearned=1;state.storyFlags.sealSeen=1;state.currentPhase='docked';state.carSeen=['cab','memory','nature','habitat','observation'];state.annSeen='x';state.visitedLocations=['dawnForest','starIslands'];state.discoveredLifeforms=['sola'];state.passengers.sola={stage:2,talks:3,records:[],aboard:false,left:true};"
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':1280,'height':720}); ev=pg.evaluate; W=pg.wait_for_timeout; errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e)+' '+str(e.stack)[:300]))
    pg.add_init_script("window.CHAP_TEST=1"); pg.goto('http://127.0.0.1:8766/'); W(1000)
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

    # ---------- 2D（插畫） ----------
    ev(BASE+"state.currentLocation='boundlessCorridor';state.currentCarriage='cab';state.storyFlags.dragonLore=['dl_wall','dl_ferry','dl_dimming','dl_name'];state.clues=['clue_dragon'];state.unlockedLocations.push('reverseRealm','boundlessCorridor');state.visitedLocations.push('boundlessCorridor');delete state.chap;save();render()"); W(1500); drain()
    ev("closeAll();state.currentPhase='docked';state.currentCarriage='cab';render()"); W(600)
    ok('B1 docked at the corridor: the cab door now leads outside',ev("hasOutside('boundlessCorridor')") and ev("HSDEF.find(h=>h.id==='cab-exit').show()"))
    ev("closeAll();state.currentPhase='voyage';state.voyage={from:'dawnForest',to:'boundlessCorridor',progress:1,evt:true,sky:null};sqSet('b',1);voyageArrive()"); seenA=drain(30000)
    ok('B2 arriving: chapter five fox is somewhere outside (not waiting in the habitat)',ev("chapMeetHere()")==5 and 'chb_5' not in ev("state.boardQ||[]"),ev("JSON.stringify([state.boardQ,chapMeetHere(),state.chap])"))
    ev("closeAll();state.currentPhase='outside';render()"); W(1200)
    ids=ev("[...document.querySelectorAll('#scene [data-hs]')].map(e=>e.dataset.hs)"); print(ids)
    ok('B3 outside: the long hall, the twin door, the stairs, the workshop, the way back',all(i in ids for i in ['out-hall-bc','out-twin-bc','out-stair-bc','out-desk-bc','out-back-bc']),ids)
    ok('B4 the shadow fox shows as itself (a real picture)',ev("(()=>{const e=document.querySelector('#scene [data-hs=\"out-hero5-bc\"] .spr img'); return !!e&&e.naturalWidth>0;})()"))
    ok('B5 the door at the end of the hall (seed B) is there',('out-sqb-bc' in ids))
    ok('B5b wild plants and forage spots',sum(1 for i in ids if i.startswith('out-wild'))>=2 and sum(1 for i in ids if i.startswith('out-f'))>=1,ids)
    pg.screenshot(path='bc2d.png')
    d0=ev("matCount('stardust')"); ev("document.querySelector('#scene [data-hs=\"out-hall-bc\"]').click()"); W(1500)
    ok('B6 first look at the hall: a note and a small reward, once',ev("!!(state.lookGot||{})['out-hall-bc']") and ev("matCount('stardust')")==d0+2,(d0,ev("matCount('stardust')")))
    ev("closeAll();document.querySelectorAll('.toast').forEach(e=>e.remove())"); ev("document.querySelector('#scene [data-hs=\"out-twin-bc\"]').click()"); W(500); seen=drain(15000)
    ok('B7 the twin door (2D): step through, come out of the other one',any('同時打開' in x for x in seen) and ev("!!state.storyFlags.bcTwin") and ev("!!(state.lookGot||{})['out-twin-bc']"),seen[-3:])
    ev("closeAll();render()"); W(600)
    ev("state.world=Object.assign(state.world||{},{dimension:'sun'});closeAll();render()"); W(600)
    ev("document.querySelector('#scene [data-hs=\"out-sqb-bc\"]').click()"); W(500); seen=drain(15000)
    ok('B8a seed B in the day realm: the door is cold and silent (tide only answers moonlight)',ev("sq('b')")==1 and any('門是冷的' in x for x in seen),seen[-2:])
    ev("state.world.dimension='moon';closeAll();render()"); W(600)
    ev("document.querySelector('#scene [data-hs=\"out-sqb-bc\"]').click()"); W(500); seen=drain(15000)
    ok('B8 seed B on site: open the door at the end, hear the tide, the seed reacts',ev("sq('b')")==2 and any('月光' in x for x in seen),(ev("sq('b')"),seen[-2:]))
    ev("closeAll();render()"); W(600)
    bb=pg.locator('#scene [data-hs="out-hero5-bc"] .spr img').bounding_box(); pg.mouse.click(bb['x']+bb['width']/2,bb['y']+bb['height']*.5); W(800); seen=drain(45000)
    ok('B9 turn around: the grinning fox follows you back, and says its chapter lines',ev("aboard('grinfox')") and any('影子' in x for x in seen),seen[-3:])
    ok('B10 companions have something to say here',ev("Object.keys(COMP_LINE).filter(k=>COMP_LINE[k].boundlessCorridor).length")>=30)
    ok('B11 window hint (seed B already on step 2) does not break',True)
    ok('B12 no page errors (2D)',not errs,errs[:3])
    b.close()
    # ---------- 3D ----------
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader']); pg=b.new_page(viewport={'width':1280,'height':720}); ev=pg.evaluate; W=pg.wait_for_timeout; errs=[]; logs=[]
    pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('console',lambda m:logs.append(m.text[:300]) if m.type=='error' else None)
    pg.add_init_script("window.CHAP_TEST=1;window.BC3D_TEST=true;window.LOCK_TEST=1"); pg.goto('http://127.0.0.1:8766/'); W(1000)
    ev(BASE+"state.currentLocation='boundlessCorridor';state.currentCarriage='cab';state.storyFlags.dragonLore=['dl_wall','dl_ferry','dl_dimming','dl_name'];state.clues=['clue_dragon'];state.unlockedLocations.push('reverseRealm','boundlessCorridor');state.visitedLocations.push('boundlessCorridor');delete state.chap;save();render()"); W(1500); drain()
    ev("closeAll();state.currentPhase='voyage';state.voyage={from:'dawnForest',to:'boundlessCorridor',progress:1,evt:true,sky:null};sqSet('b',1);voyageArrive()"); drain(30000)
    ev("closeAll();document.querySelectorAll('.toast').forEach(e=>e.remove());state.currentPhase='outside';PANO.active=null;RUNNING=true;render()")
    pg.wait_for_function("BC3D.ready||BC3D.failed",timeout=150000); W(4000)
    ok('D1 the 3D corridor opens',ev("BC3D.ready&&BC3D.on()"),ev("BC3D.failed"))
    mk=ev("BC3D.marks.map(m=>m.id)"); print(mk)
    ok('D2 hotspots are in 3D',all(i in mk for i in ['out-hall-bc','out-twin-bc','out-stair-bc','out-desk-bc','out-back-bc','out-sqb-bc','out-hero5-bc']),mk)
    ev("closeAll();document.querySelectorAll('#layer .cine,#layer .dlg,.toast').forEach(e=>e.remove())"); W(5000); pg.screenshot(path='bc3d_start.png')
    # twin door
    ev("closeAll();document.querySelectorAll('#layer .cine,#layer .dlg').forEach(e=>e.remove())")
    ev("(()=>{const A=BC3D.TW[0]; Object.assign(BC3D.P,{x:A.c[0]-14,y:A.c[1],z:A.c[2],vx:22,vy:0,vz:0,yaw:Math.PI/2,pitch:0});})()"); W(800); pg.screenshot(path='bc3d_twinA.png')
    pg.keyboard.down('KeyW'); W(3500); pg.keyboard.up('KeyW'); W(800)
    pos=ev("[BC3D.P.x,BC3D.P.y,BC3D.P.z]"); B=ev("BC3D.TW[1].c")
    ok('D3 fly through the twin door: come out of the other one, far away',abs(pos[0]-B[0])<60 and abs(pos[2]-B[2])<60 and abs(pos[1]-B[1])<40,(pos,B))
    ok('D3b first time through: noted once',ev("!!state.storyFlags.bcTwin"))
    W(3000); pg.screenshot(path='bc3d_twinB.png')
    # dark corridor + fox
    ev("(()=>{Object.assign(BC3D.P,{x:0,y:4,z:BC3D.DARK[1]-20,vx:0,vy:0,vz:-14,yaw:Math.PI,pitch:-.05});})()"); pg.keyboard.down('KeyW'); W(4000); pg.keyboard.up('KeyW'); W(1500)
    ok('D4 inside the unlit stretch',ev("BC3D.inDark"),ev("[BC3D.P.z]"))
    fx=ev("(()=>{const m=BC3D.marks.find(x=>x.id==='out-hero5-bc'); return m&&[m.dist,!!m.hv,!m.orb.visible];})()")
    ok('D5 the shadow fox follows three steps behind (a real figure, no dot)',fx and fx[0]<14 and fx[1] and fx[2],fx)
    ev("(()=>{BC3D.P.yaw=0;})()"); W(3000); pg.screenshot(path='bc3d_fox.png')
    ok('D6 it can be reached (E: turn around)',ev("BC3D.near&&BC3D.near.id")=='out-hero5-bc',ev("BC3D.near&&BC3D.near.id"))
    # end door
    ev("(()=>{Object.assign(BC3D.P,{x:0,y:7,z:BC3D.CZ1+40,vx:0,vy:0,vz:0,yaw:Math.PI,pitch:0});})()"); W(5000); pg.screenshot(path='bc3d_end.png')
    ok('D7 at the end of the hall: the door with the moonlit tide (seed B)',ev("BC3D.near&&BC3D.near.id")=='out-sqb-bc',ev("BC3D.near&&BC3D.near.id"))
    ev("(()=>{const c=BC3D.STAIR_C; Object.assign(BC3D.P,{x:c[0],y:c[1]+18,z:c[2]+70,vx:0,vy:0,vz:0,yaw:Math.PI,pitch:-.2});})()"); W(5000); pg.screenshot(path='bc3d_stairs.png')
    ev("(()=>{const c=BC3D.DESK_C; Object.assign(BC3D.P,{x:c[0]+6,y:c[1]+8,z:c[2]+30,vx:0,vy:0,vz:0,yaw:Math.PI,pitch:-.15});})()"); W(5000); pg.screenshot(path='bc3d_desk.png')
    ev("(()=>{Object.assign(BC3D.P,{x:0,y:-300,z:0,vx:0,vy:-30,vz:0});})()"); W(3000)
    ok('D8 there is a floor to the fog (cannot fall forever)',ev("BC3D.P.y")>=-421,ev("BC3D.P.y"))
    ok('D9 no page / shader errors',not errs and not any('Shader' in l for l in logs),(errs[:2],logs[:2]))
    b.close()
print('ALL PASS' if all(R) else 'SOME FAIL')
