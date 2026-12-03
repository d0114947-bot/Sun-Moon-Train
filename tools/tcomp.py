import sys
from playwright.sync_api import sync_playwright
from PIL import Image
DF=eval([l for l in open('tfauna.py').read().splitlines() if l.startswith('BASE=')][0].split('=',1)[1])
RRB=eval([l for l in open('trr3d.py').read().splitlines() if l.strip().startswith('base=')][0].strip().split('=',1)[1])
SIB="document.querySelector('#mainscreen,#mainscreen-out')?.remove();closeAll();state=freshState();state.introDone=true;state.prologueDone=true;state.act3={entered:true,canDepart:true};state.journeyCount=6;state.currentLocation='starIslands';state.visitedLocations=['dawnForest','starIslands'];state.carSeen=TRAIN.slice();state.annSeen='x';state.storyFlags.metDragon=1;"
def board(ids): return "".join(f"state.passengers['{i}']={{stage:2,talks:3,records:[],aboard:true,left:false,boardedJourney:1,zone:PASSENGERS['{i}'].zone}};" for i in ids)
R=[]; ok=lambda n,c,x='': (R.append((n,bool(c))),print(('PASS ' if c else 'FAIL ')+n,x,flush=True))
shots=[]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    def page(mod):
        pg=b.new_page(viewport={'width':1280,'height':720}); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)[:300]))
        pg.add_init_script(f"window.{mod}_TEST=true;window.LOCK_TEST=1"); pg.goto('http://127.0.0.1:8766/'); pg.wait_for_timeout(1000); return pg,errs
    clr="closeAll();document.querySelectorAll('#layer .dlg,#layer .cine,#announce,.toast,.si-lbs .x').forEach(e=>e.remove())"
    CV="(M=>{const m=M.marks.find(m=>m.cv); if(!m) return null; const c=m.cv; return {id:c.id,ok:c.ok,pos:c.pos,sh:c.sh.visible,bub:c.bub.visible,fly:c.fly,P:[M.P.x,M.P.y,M.P.z]};})"
    # A: 晨曦森林・燼風帆獸（走路的；有「帶我下車」的請求）
    pg,errs=page('DF3D'); ev=pg.evaluate
    ev(DF.replace("save();PANO.active","state.companion='cinder';"+board(['cinder'])+"state.req={cinder:{st:'on',j:1}};save();PANO.active"))
    pg.wait_for_function("DF3D.ready||DF3D.failed",timeout=150000); pg.wait_for_timeout(2500); ev(clr)
    ev("Object.assign(DF3D.P,{x:-50,y:4,z:60,yaw:2.75,pitch:-.15,vx:0,vy:0,vz:0})"); pg.wait_for_timeout(6000)
    c=ev(CV+"(DF3D)"); ok('A1 companion is visible in 3D (its own image)',c and c['ok'] and c['id']=='cinder',c)
    ok('A2 walker stands on the ground (ground shadow shown)',c and c['sh'],c)
    ok('A3 has something to say here → "!" bubble',c and c['bub'])
    ok('A4 stays near the player',c and ((c['pos'][0]-c['P'][0])**2+(c['pos'][2]-c['P'][2])**2)**.5<16)
    pg.screenshot(path='cp_df.png'); shots.append('cp_df.png'); ok('A5 no page errors',not errs,errs[:2]); pg.close()
    # B: 逆生之境・溯泉長吻獸（請求：帶牠到往上流的瀑布）
    pg,errs=page('RR3D'); ev=pg.evaluate
    ev(RRB+"state.companion='rivertrunk';"+board(['rivertrunk'])+"state.req2={rivertrunk:{st:'on',j:1}};state.currentPhase='outside';state.currentCarriage='habitat';save();PANO.active=null;RUNNING=true;render()")
    pg.wait_for_function("RR3D.ready||RR3D.failed",timeout=150000); pg.wait_for_timeout(2500); ev(clr)
    sp=ev("(()=>{const m=RR3D.marks.find(m=>m.id===REQ2.rivertrunk.spot); return m&&m.p;})()"); ok('B0 request spot exists in 3D',sp,sp)
    ev(f"(()=>{{const s={sp}; Object.assign(RR3D.P,{{x:s[0]+160,y:s[1]+10,z:s[2]+60,vx:0,vy:0,vz:0}}); RR3D.P.yaw=Math.atan2(s[0]-RR3D.P.x,s[2]-RR3D.P.z);}})()"); pg.wait_for_timeout(7000)
    c=ev(CV+"(RR3D)"); dpl=((c['P'][0]-sp[0])**2+(c['P'][2]-sp[2])**2)**.5; dco=((c['pos'][0]-sp[0])**2+(c['pos'][2]-sp[2])**2)**.5
    ok('B1 far away: companion walks ahead toward the spot (leading)',dco<dpl-3,(round(dpl),round(dco)))
    ok('B2 "!" shown while the request is pending',c['bub'])
    pg.screenshot(path='cp_rr_lead.png'); shots.append('cp_rr_lead.png')
    ev(f"(()=>{{const s={sp}; Object.assign(RR3D.P,{{x:s[0]+20,y:s[1]+4,z:s[2]+18,vx:0,vy:0,vz:0}}); RR3D.P.yaw=Math.atan2(s[0]-RR3D.P.x,s[2]-RR3D.P.z);}})()")
    try: pg.wait_for_selector('#layer .dlg',timeout=40000); got=True
    except Exception: got=False
    ok('B3 arriving: the request dialogue starts by itself',got)
    pg.screenshot(path='cp_rr_arrive.png'); shots.append('cp_rr_arrive.png')
    for _ in range(140):
        if not ev("!!document.querySelector('#layer .dlg,#layer .cine')"):
            if ev("(state.req2||{}).rivertrunk&&state.req2.rivertrunk.st")=='done': break
            pg.wait_for_timeout(1000); continue
        if ev("!!document.querySelector('#layer .dlg .chs button')"): ev("[...document.querySelectorAll('#layer .dlg .chs button')].pop().click()")
        else: ev("document.querySelector('#layer .cine')?.click();document.querySelector('#layer .dlg .box')?.click();document.querySelector('#layer .dlg')?.click()")
        pg.wait_for_timeout(600)
    pg.wait_for_timeout(1500); st=ev("(state.req2||{}).rivertrunk&&state.req2.rivertrunk.st")
    ok('B4 request completed once (status done)',st=='done',st)
    c=ev(CV+"(RR3D)"); ok('B5 after done: no more "!"',not c['bub'])
    ok('B6 no page errors',not errs,errs[:2]); pg.close()
    # C: 星河浮島・索拉（會飛的）
    pg,errs=page('SI3D'); ev=pg.evaluate
    ev(SIB+"state.companion='sola';"+board(['sola'])+"state.currentPhase='outside';state.currentCarriage='habitat';save();PANO.active=null;RUNNING=true;render()")
    pg.wait_for_function("SI3D.ready||SI3D.failed",timeout=150000); pg.wait_for_timeout(6000); ev(clr)
    c=ev(CV+"(SI3D)"); ok('C1 flyer floats (no ground shadow)',c and c['ok'] and c['fly'] and not c['sh'],c)
    pg.screenshot(path='cp_si.png'); shots.append('cp_si.png'); ok('C2 no page errors',not errs,errs[:2]); pg.close()
    b.close()
ims=[Image.open(f).resize((640,360)) for f in shots]; S=Image.new('RGB',(1280,720)); [S.paste(im,((i%2)*640,(i//2)*360)) for i,im in enumerate(ims[:4])]; S.save('cp_sheet.png')
print('ALL PASS' if all(x for _,x in R) else 'SOME FAIL', sum(x for _,x in R),'/',len(R))
