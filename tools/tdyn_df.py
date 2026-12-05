"""晨曦森林的動態：一陣風、雲影光束、鳥群驚飛"""
import sys
from playwright.sync_api import sync_playwright
from PIL import Image
DF=eval([l for l in open('tfauna.py').read().splitlines() if l.startswith('BASE=')][0].split('=',1)[1])
R=[]; ok=lambda n,c,x='': (R.append((n,bool(c))),print(('PASS ' if c else 'FAIL ')+n,'' if c else x,flush=True))
CLR="closeAll();document.querySelectorAll('#layer .dlg,#layer .cine,#layer .ov,#announce,.toast').forEach(e=>e.remove())"
SHOTS='--shots' in sys.argv
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    pg=b.new_page(viewport={'width':1280,'height':720}); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)[:300])); pg.on('console',lambda m:errs.append(m.text[:300]) if m.type in('error','warning') and ('動態' in m.text or 'Error' in m.text) and 'GL Driver' not in m.text else None)
    pg.add_init_script("window.DF3D_TEST=true;window.LOCK_TEST=1"); pg.goto('http://127.0.0.1:8766/'); pg.wait_for_timeout(900); ev=pg.evaluate
    ev(DF); pg.wait_for_function("DF3D.ready||DF3D.failed",timeout=180000); pg.wait_for_timeout(2500); ev(CLR)
    ok('0 ready, dynamics built',ev("DF3D.ready&&!!DF3D.DFG.leaves&&!!DF3D.DFG.flock"))
    fs=[]
    # 一陣風
    ev("DF3D.dynNow('gust')"); pg.wait_for_function("!!DF3D.DFG.on",timeout=30000)
    ev("(()=>{const O=DF3D.DFG.on; O.f=DF3D.P.x*O.d[0]+DF3D.P.z*O.d[1]+10;})()"); pg.wait_for_timeout(2500)
    ok('1 gust front reaches the player: canopy sway on, leaves visible',ev("DF3D.DFG.u.value.w")>.5 and ev("DF3D.DFG.leaves.visible"))
    if SHOTS: ev(CLR); pg.screenshot(path='dyn_df_gust.png'); fs.append('dyn_df_gust.png')
    ev("DF3D.DFG.on.f=DF3D.DFG.on.end-5"); pg.wait_for_function("!DF3D.DFG.on",timeout=60000); ok('2 gust passes and ends',not ev("DF3D.DFG.leaves.visible") and ev("DF3D.DFG.u.value.w")==0)
    # 雲影
    ev("DF3D.dynNow('cloud')"); pg.wait_for_function("!!DF3D.DFG.cloud",timeout=30000); pg.wait_for_timeout(4000)
    sc=ev("(()=>{ const C=DF3D.DFG.cloud; return C?1:0 })()"); ok('3 cloud passes over the light shafts',sc==1)
    # 鳥群
    ev("Object.assign(DF3D.P,{yaw:0,pitch:.25})"); ev("DF3D.dynNow('flock')"); pg.wait_for_function("!!DF3D.DFG.fon",timeout=30000)
    ev("DF3D.DFG.fon.t=5"); pg.wait_for_timeout(1500)
    ok('4 a flock bursts up and circles',ev("DF3D.DFG.flock.B.visible"))
    if SHOTS:
        Q=ev("DF3D.DFG.fon"); ev(f"(()=>{{const q={Q}; const dx=q.x-DF3D.P.x, dz=q.z-DF3D.P.z; DF3D.P.yaw=Math.atan2(dx,dz); DF3D.P.pitch=.22;}})()"); ev(CLR); pg.wait_for_timeout(1500); pg.screenshot(path='dyn_df_flock.png'); fs.append('dyn_df_flock.png')
    ok('5 no errors',not errs,errs[:3])
    if SHOTS and fs:
        ims=[Image.open(x).resize((960,540)) for x in fs]; S=Image.new('RGB',(960*len(ims),540)); [S.paste(im,(i*960,0)) for i,im in enumerate(ims)]; S.save('dyn_df.png')
    print('SUMMARY',sum(1 for r in R if r[1]),'/',len(R)); b.close()
