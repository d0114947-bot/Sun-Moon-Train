import sys, math
from playwright.sync_api import sync_playwright
from PIL import Image
exec([l for l in open('ttrs3d.py').read().splitlines() if l.startswith('BASE=')][0])
SHOTS='--shots' in sys.argv
res=[]
def ok(n,c,info=''):
    res.append((n,bool(c))); print(('PASS' if c else 'FAIL'),n,info if info!='' else '',flush=True)
CLR="closeAll();document.querySelectorAll('#layer .dlg,#layer .cine,#layer .ov,#announce,.toast').forEach(e=>e.remove())"
LSF=['ls_trs_tree','ls_trs_rings','ls_trs_skull','ls_rr_root','ls_rr_bloom','ls_rr_again','ls_bc_loop','ls_bc_rev','ls_bc_mark','ls_si_bones','ls_si_motes','ls_si_crystal']
STUB="window._pf=0; playFinale=function(n){ window._pf++; n&&n(); }; 0"
def boot(b,test3d):
    pg=b.new_page(viewport={'width':1280,'height':720}); errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('console',lambda m:errs.append(m.text[:300]) if m.type=='error' and 'TUNNEL' not in m.text and 'GL Driver' not in m.text else None)
    pg.add_init_script(("window.SV3D_TEST=true; " if test3d else "")+"window.LOCK_TEST=1"); pg.goto('http://127.0.0.1:8766/'); pg.wait_for_timeout(900)
    pg.evaluate(BASE.replace("'timeriftSea'","'silentVoid'")+";state.ending=null;"+';'.join(f"delete state.storyFlags.{k}" for k in LSF)+";state.currentPhase='docked';state.currentCarriage='cab';save();PANO.active=null;RUNNING=true;render()")
    pg.wait_for_timeout(800); pg.evaluate(CLR); pg.evaluate(STUB); return pg,errs
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    pg,errs=boot(b,True); ev=pg.evaluate; W=pg.wait_for_timeout
    ok('A1 finale no longer starts on arrival',ev("EVENTS.finale.trigger")=='door')
    ok('A2 arrival shows the door line instead',ev("EVENTS.void_door.trigger==='arrive'&&EVENTS.void_door.loc==='silentVoid'&&EVENTS.void_door.need()"))
    ok('A3 can step outside at the void',ev("hasOutside('silentVoid')&&canOut()"))
    ev("state.exitFrom='cab';state.currentPhase='outside';save();render()")
    pg.wait_for_function("SV3D.ready||SV3D.failed",timeout=120000); W(2500); ev(CLR)
    ok('B1 void 3D ready',ev("SV3D.ready&&!SV3D.failed&&SV3D.on()"))
    ok('B2 six faded fragments',ev("SV3D.FR.length")==6)
    ok('B3 door + back marks',ev("SV3D.marks.some(m=>m.id==='out-door-sv')&&SV3D.marks.some(m=>m.id==='out-back-sv')"))
    D=ev("SV3D.DOOR")
    def put(v): ev(f"Object.assign(SV3D.P,{v},{{vx:0,vy:0,vz:0}})")
    def frames(n=6):
        ev(f"window.__fc=0;(function f(){{window.__fc++; if(window.__fc<{n}) requestAnimationFrame(f);}})()"); pg.wait_for_function(f"window.__fc>={n}",timeout=30000); W(60)
    # 門框會擋
    put(f"{{x:{D['x']+D['w']+.4},y:{D['y']},z:{D['z']+.3}}}"); frames(); Q=ev("({...SV3D.P})")
    ok('C1 door post blocks',math.hypot(Q['x']-D['x']-D['w'],Q['z']-D['z'])>2.5)
    # 從門旁邊繞過去不算
    put(f"{{x:{D['x']+40},y:{D['y']},z:{D['z']+8}}}"); frames(3); put(f"{{x:{D['x']+40},y:{D['y']},z:{D['z']-8}}}"); frames(3); W(1800)
    ok('C2 going around the door does not end',ev("window._pf")==0 and not ev("SV3D.gone"))
    # 亮度：前四界解開越多越亮
    l0=ev("SV3D.lit"); print('dbg',ev('svLight()'),ev('SV3D.on()')); ev(";".join(f"state.storyFlags.{k}=1" for k in LSF)); pg.wait_for_function("SV3D.lit===1",timeout=30000) if True else 0; l1=ev("SV3D.lit"); print('dbg2',ev('svLight()'),ev('SV3D.T'))
    ok('C3 fragments brighten with landscape stages',l0==0 and l1==1,(l0,l1))
    if SHOTS:
        shots=[]
        for nm,v in [('spawn',"{x:6,y:8,z:120,yaw:Math.PI,pitch:.02}"),('frags',"{x:-40,y:30,z:-120,yaw:Math.PI+.5,pitch:.05}"),('door',f"{{x:{D['x']+10},y:{D['y']-4},z:{D['z']+60},yaw:Math.PI+.12,pitch:.05}}"),('bones',"{x:-90,y:-5,z:-380,yaw:Math.PI+.8,pitch:-.05}")]:
            put(v); ev(CLR); W(2600); ev(CLR); fn=f'sv_{nm}.png'; pg.screenshot(path=fn); shots.append(fn)
        ims=[Image.open(f).resize((960,540)) for f in shots]; S=Image.new('RGB',(1920,1080)); [S.paste(im,((i%2)*960,(i//2)*540)) for i,im in enumerate(ims)]; S.save('sv_sheet.png')
    # 穿過門 → 回到車上、播放結局
    put(f"{{x:{D['x']},y:{D['y']},z:{D['z']+8},yaw:Math.PI}}"); frames(3); put(f"{{x:{D['x']},y:{D['y']},z:{D['z']-6}}}"); frames(3)
    ok('D1 flying through the door',ev("SV3D.gone")==1)
    W(2600)
    ok('D2 back aboard and the finale plays',ev("window._pf")==1 and ev("state.currentPhase")=='docked',(ev("window._pf"),ev("state.currentPhase")))
    ok('D3 journal notes the door',any('那道孤零零的門' in x for x in ev("state.log.slice(-3).map(l=>typeof l==='string'?l:JSON.stringify(l))")))
    ok('D4 3D scene closed',not ev("SV3D.on()"))
    # 看過結局之後：門不再重播
    ev("state.ending='dawn';save()"); n0=ev("window._pf"); ev("svFinale()"); W(900)
    ok('D5 finale does not replay after an ending',ev("window._pf")==n0)
    ok('D6 arrival line hidden after an ending',not ev("EVENTS.void_door.need()"))
    ok('E no errors',not errs,errs[:4]); pg.close()
    # 2D：門是熱點，點了就進結局
    pg,errs=boot(b,False); ev=pg.evaluate; W=pg.wait_for_timeout
    ev("state.exitFrom='cab';state.currentPhase='outside';save();render()"); W(1200); ev(CLR)
    ok('F1 2D outside (no 3D)',not ev("SV3D.on()") and ev("!!document.querySelector('#scene [data-hs=\"out-door-sv\"]')"))
    ev("document.querySelector('#scene [data-hs=\"out-door-sv\"]').click()"); W(1500)
    ok('F2 2D door plays the finale',ev("window._pf")==1 and ev("state.currentPhase")=='docked')
    ok('F3 no errors',not errs,errs[:4]); pg.close()
    print('SUMMARY',sum(1 for r in res if r[1]),'/',len(res))
    b.close()
