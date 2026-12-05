"""星河浮島：每座島不一樣（輪廓、地貌、島底、顏色）＋斷壁／拱門／岩棚／隕石＋墜落的隕石"""
import sys, math, json
from playwright.sync_api import sync_playwright
from PIL import Image
exec([l for l in open('ttrs3d.py').read().splitlines() if l.startswith('BASE=')][0])
SHOTS='--shots' in sys.argv
R=[]; ok=lambda n,c,x='': (R.append((n,bool(c))),print(('PASS ' if c else 'FAIL ')+n,'' if c else x,flush=True))
CLR="closeAll();document.querySelectorAll('#layer .dlg,#layer .cine,#layer .ov,#announce,.toast').forEach(e=>e.remove())"
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    pg=b.new_page(viewport={'width':1280,'height':720}); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)[:300])); pg.on('console',lambda m:errs.append(m.text[:300]) if m.type in('error','warning') and ('浮島' in m.text or 'Error' in m.text) and 'GL Driver' not in m.text else None)
    pg.add_init_script("window.SI3D_TEST=true;window.LOCK_TEST=1"); pg.goto('http://127.0.0.1:8766/'); pg.wait_for_timeout(900); ev=pg.evaluate
    ev(BASE.replace("'timeriftSea'","'starIslands'")+"state.currentPhase='outside';state.currentCarriage='cab';save();PANO.active=null;RUNNING=true;render()")
    pg.wait_for_function("SI3D.ready||SI3D.failed",timeout=180000); pg.wait_for_timeout(3000); ev(CLR)
    ok('0 ready',ev("SI3D.ready&&!SI3D.failed"))
    # 從場景裡讀回每座島的資料
    st=ev("""(()=>{ const m=SI3D.marks.find(m=>m.obj); let s=m.obj; while(s.parent) s=s.parent; const out={tops:0,bots:0,feat:0,met:0};
      s.traverse(o=>{ if(o.isMesh&&o.material&&o.material.vertexColors&&o.geometry.attributes.color&&o.parent&&o.parent.type==='Group'&&o.parent.children.length>=2){ out.grp=(out.grp||0)+1; } if(o.isMesh&&o.material&&o.material.metalness>.4&&o.material.flatShading) out.met++; }); return out; })()""")
    I=ev("SI3D.ISLS.length"); print('islands',I,st)
    info=ev("(()=>{ const m=SI3D.marks.find(m=>m.obj); let s=m.obj; while(s.parent) s=s.parent; return 0; })()")
    # 碰撞與形狀資料（透過 dbg：沒有直接匯出，改用 page 端計算）
    X=ev("SI3D.ISLX"); import collections
    print('outlines',collections.Counter(x['os'] for x in X)); print('undersides',collections.Counter(x['us'] for x in X)); print('palettes',len(set(x['pal'] for x in X)))
    print('craters',sum(x['cr'] for x in X),'meteor craters',sum(x['met'] for x in X),'pits',sum(x['pit'] for x in X),'faults',sum(x['fault'] for x in X),'chasms',sum(x['ch'] for x in X),'hill-islands',sum(1 for x in X if x['hm']),'dyn',ev("SI3D.FDYN"))
    ok('1 no errors while building',not errs,errs[:3])
    ok('1b at least 5 outline types, 5 underside types, 5 palettes',len(set(x['os'] for x in X))>=5 and len(set(x['us'] for x in X))>=5 and len(set(x['pal'] for x in X))>=5)
    ok('1c walls/arches/shelters/meteorites have collision',ev("SI3D.FDYN")>=8,ev("SI3D.FDYN"))
    # 島底的碰撞跟著新的形狀：從島底正下方往上飛會被擋住
    i=max(range(len(X)),key=lambda k:X[k]['r'] if X[k]['os']!='round' else 0); I0=X[i]; u=ev(f"SI3D.undAt({i},{I0['x']},{I0['z']})")
    ev(f"Object.assign(SI3D.P,{{x:{I0['x']},y:{u-6},z:{I0['z']},vx:0,vy:30,vz:0}})"); pg.wait_for_timeout(1500); py=ev("SI3D.P.y")
    ok('1d flying up into an island underside is blocked',py<u+2,(round(u,1),round(py,1)))
    ok('2 meteorites exist in craters',st['met']>=3,st)
    if SHOTS:
        V=[('a',"{x:-60,y:90,z:520,yaw:0.2,pitch:-.25}"),('b',"{x:600,y:420,z:1700,yaw:2.7,pitch:-.35}"),('c',"{x:-300,y:420,z:2600,yaw:.4,pitch:-.3}"),('d',"{x:900,y:300,z:3200,yaw:-.8,pitch:-.25}"),
           ('under',"{x:200,y:-120,z:1300,yaw:.3,pitch:.35}"),('e',"{x:-1200,y:500,z:3800,yaw:1.2,pitch:-.35}")]
        fs=[]
        for nm,v in V:
            ev(f"Object.assign(SI3D.P,{v},{{vx:0,vy:0,vz:0}})"); ev(CLR); pg.wait_for_timeout(3200); ev(CLR); fn=f'isl_{nm}.png'; pg.screenshot(path=fn); fs.append(fn)
        # 墜落的隕石
        ev("Object.assign(SI3D.P,{x:200,y:400,z:1200,yaw:0,pitch:-.05,vx:0,vy:0,vz:0})"); pg.wait_for_timeout(1500)
        ev("SI3D.fallNow&&SI3D.fallNow()"); pg.wait_for_timeout(1300); ev(CLR); pg.screenshot(path='isl_fall.png'); fs.append('isl_fall.png')
        pg.wait_for_timeout(1800); pg.screenshot(path='isl_hit.png'); fs.append('isl_hit.png')
        ims=[Image.open(x).resize((640,360)) for x in fs]; S=Image.new('RGB',(1920,360*((len(ims)+2)//3))); [S.paste(im,((i%3)*640,(i//3)*360)) for i,im in enumerate(ims)]; S.save('isl_sheet.png')
    ok('9 no errors',not errs,errs[:3])
    print('SUMMARY',sum(1 for r in R if r[1]),'/',len(R)); b.close()
