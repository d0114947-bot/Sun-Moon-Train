import sys
from playwright.sync_api import sync_playwright
from PIL import Image
src=open('theroes.py').read(); exec(src[src.find('def BASE'):src.find('\n',src.find('def BASE'))])
exec('def dr(pg'+open('tc1.py').read().split('def dr(pg')[1].split('shots=[]')[0])
R=[]; ok=lambda n,c,x='': (R.append((n,bool(c))),print(('PASS ' if c else 'FAIL ')+n,x,flush=True))
which=sys.argv[1:] or ['2','4','6','5']
shots=[]
HUD="(document.getElementById('act3d')||{}).innerText||''"
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    def start(mod,loc,n,extra=''):
        pg=b.new_page(viewport={'width':1280,'height':720}); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)[:300]))
        pg.add_init_script(f"window.CHAP_TEST=1;window.{mod}_TEST=true;window.LOCK_TEST=1"); pg.goto('http://127.0.0.1:8766/'); pg.wait_for_timeout(1000)
        ended=list(range(1,n)); ev=pg.evaluate
        ev(BASE(loc)+f"state.chap={{said:{{}},arr:{{}},ended:{ended},shown:{ended},legacy:0}};"+extra+"state.currentPhase='outside';state.currentCarriage='cab';save();PANO.active=null;RUNNING=true;render()")
        pg.wait_for_function(f"{mod}.ready||{mod}.failed",timeout=180000); pg.wait_for_timeout(2500); dr(pg); return pg,errs
    if '2' in which:
        pg,errs=start('SI3D','starIslands',2); ev=pg.evaluate
        ok('2.0 chapter 2 meeting waits here',ev("chapMeetWait(2)"))
        pg.wait_for_timeout(1500); h=ev(HUD); ok('2.1 guide: dive into the cloud sea',('雲海' in h),h.replace('\n',' / '))
        ev("SI3D.marks.find(m=>m.id==='out-hero2-si').act&&0"); ev("HSDEF.find(x=>x.id==='out-hero2-si').act()"); pg.wait_for_timeout(400)
        ok('2.2 talking too early only gives a hint',ev("chapMeetWait(2)") and '游一段' in ev("ACT3D.say||''"))
        for k in range(160):
            ev("(()=>{const m=SI3D.marks.find(m=>m.id==='out-hero2-si'); const w=m.hv.wp||[0,0,0]; Object.assign(SI3D.P,{x:m.obj.position.x+w[0]+6,y:m.obj.position.y+w[1]+4,z:m.obj.position.z+w[2]+6,vx:0,vy:0,vz:0});})()"); pg.wait_for_timeout(250)
            if ev("SI3D.act&&SI3D.act.swim>=1"): break
            if k==20: pg.screenshot(path='ch2.png'); shots.append('ch2.png')
        ok('2.3 swimming beside the whale fills up',ev("SI3D.act.swim")>=1,ev("SI3D.act.swim"))
        h=ev(HUD); ok('2.4 then: answer it',('回應' in h),h.replace('\n',' / '))
        ev("HSDEF.find(x=>x.id==='out-hero2-si').act()"); t=dr(pg,40000); ok('2.5 meeting proceeds',not ev("chapMeetWait(2)"),t[:60])
        ok('2.Z no page errors',not errs,errs[:2]); pg.close()
    if '4' in which:
        pg,errs=start('RR3D','reverseRealm',4); ev=pg.evaluate
        ok('4.0 chapter 4 meeting waits here',ev("chapMeetWait(4)"))
        h=ev("RR3D.marks.find(m=>m.id==='out-hero4-rr').p"); ev(f"Object.assign(RR3D.P,{{x:{h[0]}+60,y:{h[1]}+12,z:{h[2]}+60,vx:0,vy:0,vz:0}}); RR3D.P.yaw=Math.atan2(-60,-60); RR3D.P.pitch=-.1"); pg.wait_for_timeout(3000)
        hh=ev(HUD); ok('4.1 guide: brush off the glowing spores (0/6)',('孢子' in hh and '0／6' in hh),hh.replace('\n',' / '))
        pg.screenshot(path='ch4.png'); shots.append('ch4.png')
        ev("HSDEF.find(x=>x.id==='out-hero4-rr').act()"); pg.wait_for_timeout(400); ok('4.2 too early: only a hint',ev("chapMeetWait(4)"))
        for i in range(6):
            q=ev(f"(()=>{{const o=RR3D.act.sh.it[{i}]; return [o.x,o.y,o.z];}})()"); ev(f"Object.assign(RR3D.P,{{x:{q[0]},y:{q[1]},z:{q[2]},vx:0,vy:0,vz:0}})"); pg.wait_for_timeout(1200)
        ok('4.3 all six spores brushed off → it wakes up',ev("MEET_STATE[4]")=='awake',ev("RR3D.act.sh&&RR3D.act.sh.got"))
        ev("HSDEF.find(x=>x.id==='out-hero4-rr').act()"); t=dr(pg,40000); ok('4.4 meeting proceeds',not ev("chapMeetWait(4)"),t[:60])
        ok('4.Z no page errors',not errs,errs[:2]); pg.close()
    if '6' in which:
        pg,errs=start('TRS3D','timeriftSea',6); ev=pg.evaluate
        ok('6.0 chapter 6 meeting waits here',ev("chapMeetWait(6)"))
        h=ev("TRS3D.marks.find(m=>m.id==='out-hero6-trs').p"); ev(f"Object.assign(TRS3D.P,{{x:{h[0]}+70,y:{h[1]}+6,z:{h[2]}+70,vx:0,vy:0,vz:0}}); TRS3D.P.yaw=Math.atan2(-70,-70); TRS3D.P.pitch=0"); pg.wait_for_timeout(3000)
        hh=ev(HUD); ok('6.1 guide: gather the memory shards (0/6)',('碎片' in hh and '0／6' in hh),hh.replace('\n',' / '))
        pg.screenshot(path='ch6.png'); shots.append('ch6.png')
        for i in range(6):
            q=ev(f"(()=>{{const o=TRS3D.act.sh.it[{i}]; return [o.x,o.y,o.z];}})()"); ev(f"Object.assign(TRS3D.P,{{x:{q[0]},y:{q[1]},z:{q[2]},vx:0,vy:0,vz:0}})"); pg.wait_for_timeout(1200)
        ok('6.2 all six shards gathered',ev("MEET_STATE[6]")=='gathered',ev("TRS3D.act.sh&&TRS3D.act.sh.got"))
        ev("HSDEF.find(x=>x.id==='out-hero6-trs').act()"); t=dr(pg,40000); ok('6.3 meeting proceeds',not ev("chapMeetWait(6)"),t[:60])
        ok('6.Z no page errors',not errs,errs[:2]); pg.close()
    if '5' in which:
        pg=b.new_page(viewport={'width':1280,'height':720}); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)[:300])); ev=pg.evaluate; W=pg.wait_for_timeout
        s2=open('tbcshot.py').read(); a=s2.find('    def cinetext'); z=s2.find('    pg.wait_for_function("BC3D.ready')
        exec([l for l in open('tbc.py').read().splitlines() if l.startswith('BASE=')][0].replace('BASE=','BCB='))
        BASE_SAVE=BASE; BASE=BCB
        pg.add_init_script("window.CHAP_TEST=1;window.BC3D_TEST=true;window.LOCK_TEST=1"); pg.goto('http://127.0.0.1:8766/'); W(1000)
        exec('\n'.join(l[4:] for l in s2[a:z].splitlines()))
        BASE=BASE_SAVE
        pg.wait_for_function("BC3D.ready||BC3D.failed",timeout=180000); W(3000); dr(pg)
        ev("state.chap={said:{},arr:{},ended:[1,2,3,4],shown:[1,2,3,4],legacy:0};save();render()"); W(2000); dr(pg)
        ok('5.0 chapter 5 meeting waits here',ev("chapMeetWait(5)"))
        h=ev(HUD); ok('5.1 guide: go into the dark corridor',('沒有燈' in h),h.replace('\n',' / '))
        ev("Object.assign(BC3D.P,{x:0,y:7,z:-262,vx:0,vy:0,vz:0}); BC3D.P.yaw=Math.PI"); W(1500)
        # wait for a 'look' phase, then move → should be pushed back
        for k in range(60):
            if ev("BC3D.act&&BC3D.act.ph")=='look': break
            W(300)
        W(700); z0=ev("BC3D.P.z"); ev("BC3D.P.vz=-20"); W(900); z1=ev("BC3D.P.z")
        ok('5.2 moving while the shadows look back pushes you back',z1>z0+10 or ev("BC3D.act.caught")>0,(round(z0),round(z1)))
        pg.screenshot(path='ch5.png'); shots.append('ch5.png')
        # walk only in 'walk' phases
        for k in range(200):
            if ev("MEET_STATE[5]")=='crossed': break
            if ev("BC3D.act.ph")=='walk' and ev("BC3D.act.tm")>.6: ev("BC3D.P.z-=8; BC3D.P.vx=BC3D.P.vy=BC3D.P.vz=0")
            else: ev("BC3D.P.vx=BC3D.P.vy=BC3D.P.vz=0")
            W(250)
        ok('5.3 crossing the dark corridor without being seen',ev("MEET_STATE[5]")=='crossed',ev("BC3D.P.z"))
        ev("HSDEF.find(x=>x.id==='out-hero5-bc').act()"); t=dr(pg,40000); ok('5.4 meeting proceeds',not ev("chapMeetWait(5)"),t[:60])
        ok('5.Z no page errors',not errs,errs[:2]); pg.close()
    b.close()
if shots:
    ims=[Image.open(f).resize((640,360)) for f in shots]; S=Image.new('RGB',(1280,720)); [S.paste(im,((i%2)*640,(i//2)*360)) for i,im in enumerate(ims[:4])]; S.save('ch_sheet.png')
print('ALL PASS' if all(x for _,x in R) else 'SOME FAIL', sum(x for _,x in R),'/',len(R))
