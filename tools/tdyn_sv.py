"""寂滅虛空的動態：遠方熄滅的小世界"""
import sys
from playwright.sync_api import sync_playwright
exec([l for l in open('ttrs3d.py').read().splitlines() if l.startswith('BASE=')][0])
R=[]; ok=lambda n,c,x='': (R.append((n,bool(c))),print(('PASS ' if c else 'FAIL ')+n,'' if c else x,flush=True))
CLR="closeAll();document.querySelectorAll('#layer .dlg,#layer .cine,#layer .ov,#announce,.toast').forEach(e=>e.remove())"
SHOTS='--shots' in sys.argv
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    pg=b.new_page(viewport={'width':1280,'height':720}); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)[:300])); pg.on('console',lambda m:errs.append(m.text[:300]) if m.type in('error','warning') and ('動態' in m.text or 'Error' in m.text) and 'GL Driver' not in m.text else None)
    pg.add_init_script("window.SV3D_TEST=true;window.LOCK_TEST=1"); pg.goto('http://127.0.0.1:8766/'); pg.wait_for_timeout(900); ev=pg.evaluate
    ev(BASE.replace("'timeriftSea'","'silentVoid'")+";state.ending=null;state.exitFrom='cab';state.currentPhase='outside';state.currentCarriage='cab';save();PANO.active=null;RUNNING=true;render()")
    pg.wait_for_function("SV3D.ready||SV3D.failed",timeout=180000); pg.wait_for_timeout(2500); ev(CLR)
    ok('0 ready, small far worlds built',ev("SV3D.ready&&SV3D.SVD.W.length>=8"))
    if SHOTS: pg.screenshot(path='dyn_sv_0.png')
    ev("SV3D.dynNow()"); pg.wait_for_function("!!SV3D.SVD.on",timeout=30000)
    ok('1 one of the worlds in front starts going out',ev("(()=>{ const w=SV3D.SVD.on.w, P=SV3D.P; const dx=w.g.position.x-P.x, dz=w.g.position.z-P.z; return dx*Math.sin(P.yaw)+dz*Math.cos(P.yaw)>0; })()"))
    ev("SV3D.SVD.on.t=3"); pg.wait_for_timeout(800); fl=ev("SV3D.SVD.on.w.halo.material.opacity"); ok('2 it flares once',fl>.6,fl)
    ev("SV3D.SVD.on.t=6"); pg.wait_for_timeout(800); ok('3 it shrinks away and breaks into drifting light',ev("SV3D.SVD.on.w.ball.scale.x")<.2 and ev("SV3D.SVD.on.w.pm.material.opacity")>.4)
    if SHOTS:
        wp=ev("SV3D.SVD.on.w.g.position.toArray()"); ev(f"Object.assign(SV3D.P,{{yaw:Math.atan2({wp[0]}-SV3D.P.x,{wp[2]}-SV3D.P.z),pitch:Math.atan2({wp[1]}-SV3D.P.y,Math.hypot({wp[0]}-SV3D.P.x,{wp[2]}-SV3D.P.z))*.8}})"); ev("SV3D.SVD.on.t=6"); ev(CLR); pg.wait_for_timeout(1500); pg.screenshot(path='dyn_sv_1.png')
    ev("SV3D.SVD.on.t=16.5"); pg.wait_for_timeout(800); ok('4 then it is dark',not ev("SV3D.SVD.on") and ev("SV3D.SVD.W.filter(w=>w.lit===0).length")==1)
    ok('5 it will light again much later',ev("SV3D.SVD.W.find(w=>w.lit===0).back")>ev("SV3D.SVD.next")-200)
    ok('6 no errors',not errs,errs[:3])
    print('SUMMARY',sum(1 for r in R if r[1]),'/',len(R)); b.close()
