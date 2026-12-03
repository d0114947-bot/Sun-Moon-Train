from playwright.sync_api import sync_playwright
RRB=eval([l for l in open('trr3d.py').read().splitlines() if l.strip().startswith('base=')][0].strip().split('=',1)[1])
R=[]; ok=lambda n,c,x='': (R.append((n,bool(c))),print(('PASS ' if c else 'FAIL ')+n,x,flush=True))
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    def dr(pg,ms=20000):
        ev=pg.evaluate; t=0; txt=[]
        while t<ms:
            if ev("!!document.querySelector('#layer .dlg,#layer .cine')"):
                txt.append(ev("(document.querySelector('#layer .dlg,#layer .cine')||{}).innerText||''"))
                if ev("!!document.querySelector('#layer .dlg .chs button')"): ev("[...document.querySelectorAll('#layer .dlg .chs button')].pop().click()")
                else: ev("document.querySelector('#layer .cine')?.click();document.querySelector('#layer .dlg .box')?.click();document.querySelector('#layer .dlg')?.click()")
                pg.wait_for_timeout(500); t+=500
            else:
                pg.wait_for_timeout(600); t+=600
                if not ev("!!document.querySelector('#layer .dlg,#layer .cine')"): break
        return ' '.join(txt)
    # ---- 甲 ----
    pg=b.new_page(viewport={'width':1280,'height':720}); ev=pg.evaluate; errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)[:300]))
    pg.add_init_script("window.RR3D_TEST=true;window.LOCK_TEST=1"); pg.goto('http://127.0.0.1:8766/'); pg.wait_for_timeout(1000)
    ev(RRB+"state.seedQ={a:1};state.currentPhase='outside';state.currentCarriage='habitat';save();PANO.active=null;RUNNING=true;render()")
    pg.wait_for_function("RR3D.ready||RR3D.failed",timeout=150000); pg.wait_for_timeout(2500); dr(pg)
    ok('A0 goal text mentions catching the light',ev("SEEDQ.a.goal[1]").find('接住')>=0)
    ev("HSDEF.find(x=>x.id==='out-sqa-rr').act()"); t=dr(pg); ok('A1 top light: not yet — asks to catch the rising light first',ev("sq('a')")==1 and '接住' in t,t[-60:])
    # fly up along the tallest fall
    f=ev("RR3D_LAYOUT.falls.reduce((a,b)=>b[3]>a[3]?b:a)")
    got=0
    for step in range(220):
        u=(step%40)/40
        ev(f"Object.assign(RR3D.P,{{x:{f[0]},y:{f[1]}+({f[3]}-{f[1]})*{u},z:{f[2]}+({f[4]}-{f[2]})*{u},vx:0,vy:0,vz:0}})"); pg.wait_for_timeout(350)
        got=ev("state.storyFlags.sqaMotes||0")
        if got>=7: break
    ok('A2 flying along the waterfall catches 7 rising lights',got>=7,got)
    pg.wait_for_timeout(800); dr(pg)
    ev("HSDEF.find(x=>x.id==='out-sqa-rr').act()"); t=dr(pg); ok('A3 then the top light responds (seed A advances)',ev("sq('a')")==2,t[-50:])
    ok('A4 one-time: motes no longer counted',ev("state.storyFlags.sqaMotes")==7)
    ok('A5 no page errors',not errs,errs[:2]); pg.screenshot(path='sp_rr.png'); pg.close()
    # ---- 乙 ----
    pg=b.new_page(viewport={'width':1280,'height':720}); ev=pg.evaluate; errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)[:300])); W=pg.wait_for_timeout
    src=open('tbcshot.py').read(); a=src.find('    def cinetext'); z=src.find('    pg.wait_for_function("BC3D.ready')
    exec([l for l in open('tbc.py').read().splitlines() if l.startswith('BASE=')][0])
    pg.add_init_script("window.CHAP_TEST=1;window.BC3D_TEST=true;window.LOCK_TEST=1"); pg.goto('http://127.0.0.1:8766/'); W(1000)
    exec('\n'.join(l[4:] for l in src[a:z].splitlines()))
    pg.wait_for_function("BC3D.ready||BC3D.failed",timeout=150000); W(3000); dr(pg)
    ev("state.seedQ=Object.assign(state.seedQ||{},{b:1});save()")
    if ev("BC3D.dim.target")==1: ev("BC3D.dimToggle()"); W(1500)
    ev("HSDEF.find(x=>x.id==='out-sqb-bc').act()"); t=dr(pg); ok('B1 day realm: the door stays cold and silent',ev("sq('b')")==1 and '月光' in t,t[-60:])
    ev("BC3D.dimToggle()"); W(2500); ev("HSDEF.find(x=>x.id==='out-sqb-bc').act()"); t=dr(pg); ok('B2 moon realm: the door opens, seed B advances',ev("sq('b')")==2,t[-50:])
    ok('B3 no page errors',not errs,errs[:2]); pg.close()
    b.close()
print('ALL PASS' if all(x for _,x in R) else 'SOME FAIL', sum(x for _,x in R),'/',len(R))
