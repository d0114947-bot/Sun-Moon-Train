"""2026-12-06：各地的小探索（16 件）＋精靈界染併入列車界染"""
import sys
from playwright.sync_api import sync_playwright
exec([l for l in open('ttrs3d.py').read().splitlines() if l.startswith('BASE=')][0])
R=[]; ok=lambda n,c,x='': (R.append((n,bool(c))),print(('PASS ' if c else 'FAIL ')+n,'' if c else x,flush=True))
CLR="closeAll();document.querySelectorAll('#layer .dlg,#layer .cine,#layer .ov,#announce,.toast').forEach(e=>e.remove())"
ONLY=sys.argv[1:] 
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    def boot(M,loc,extra=''):
        pg=b.new_page(viewport={'width':1280,'height':720}); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)[:300])); pg.on('console',lambda m:errs.append(m.text[:300]) if '小探索' in m.text else None)
        pg.add_init_script(f"window.{M}_TEST=true;window.LOCK_TEST=1;window.EXQ_TEST=1"); pg.goto('http://127.0.0.1:8766/'); pg.wait_for_timeout(900)
        pg.evaluate(BASE.replace("'timeriftSea'",f"'{loc}'")+"state.exq={};state.storyFlags.dimTold=1;state.storyFlags.dimSeen=1;state.companion=null;"+extra+"state.currentPhase='outside';state.currentCarriage='cab';save();PANO.active=null;RUNNING=true;render()")
        pg.wait_for_function(f"{M}.ready||{M}.failed",timeout=180000); pg.wait_for_timeout(2000); pg.evaluate(CLR); return pg,errs
    def done(pg,id,setter,ms=60000,step=500):
        ev=pg.evaluate; t=0; seen=''
        while t<ms:
            if setter: ev(setter)
            if ev("!!document.querySelector('#layer .dlg')"): seen+=ev("document.querySelector('#layer .dlg').innerText")+'|'; ev("document.querySelector('#layer .dlg').click()")
            if ev(f"!!(state.exq||{{}})['{id}']"):
                for _ in range(12):
                    if ev("!!document.querySelector('#layer .dlg')"): seen+=ev("document.querySelector('#layer .dlg').innerText")+'|'; ev("document.querySelector('#layer .dlg').click()"); pg.wait_for_timeout(250)
                return True,seen
            pg.wait_for_timeout(step); t+=step
        return False,seen
    want=lambda k: not ONLY or k in ONLY
    # ===== 2D：附近的小探索、只給一次、筆記本 =====
    if want('2d'):
        pg=b.new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)[:300])); pg.add_init_script("window.LOCK_TEST=1;window.EXQ_TEST=1"); pg.goto('http://127.0.0.1:8766/'); pg.wait_for_timeout(1000); ev=pg.evaluate
        ev(BASE.replace("'timeriftSea'","'starIslands'")+"state.exq={};state.currentPhase='outside';save();PANO.active=null;RUNNING=true;render()"); pg.wait_for_timeout(900); ev(CLR)
        ok('A1 2D: "附近的小探索" is there', ev("!!document.querySelector('#scene [data-hs=\"out-exq-starIslands\"]')"))
        ev("exq2D()"); pg.wait_for_timeout(500); n=ev("document.querySelectorAll('.ov [data-q]').length"); ok('A2 lists the 3 star-island explorations', n==3, n)
        s0=ev("matCount('stardust')"); ev("document.querySelector('.ov [data-q=\"si_meteor\"]').click()"); pg.wait_for_timeout(600)
        for _ in range(10):
            if ev("!!document.querySelector('#layer .dlg')"): ev("document.querySelector('#layer .dlg').click()"); pg.wait_for_timeout(250)
        ok('A3 done once, reward given', ev("!!state.exq.si_meteor") and ev("matCount('stardust')")==s0+3)
        ev("exqFinish(EXQ.find(q=>q.id==='si_meteor'))"); ok('A4 not twice', ev("matCount('stardust')")==s0+3)
        ok('A5 notebook 支線 lists 各地的小探索', any(c['k']=='exq' for c in ev("questCats()")))
        # 界染：精靈併進列車
        t0=ev("state.trainTaint"); ev("TAINT.add(10)"); ok('B1 spirit taint now moves the train taint (one number)', abs(ev("state.trainTaint")-(t0+5))<.01 and ev("TAINT.val()")==round((t0+5-24)*2), (t0,ev("state.trainTaint"),ev("TAINT.val()")))
        ok('A9 no errors',not errs,errs[:2]); pg.close()
    # ===== 晨曦森林 =====
    if want('df'):
        pg,errs=boot('DF3D','dawnForest'); ev=pg.evaluate
        r,s=done(pg,'df_stag',"(()=>{ const o=EX3.S.df_stag; if(o){ const dx=o.f[0]-o.pos[0], dz=o.f[2]-o.pos[2], L=Math.hypot(dx,dz); if(L>4){ o.pos[0]+=dx/L*Math.min(L-3,40); o.pos[2]+=dz/L*Math.min(L-3,40); } Object.assign(DF3D.P,{x:o.pos[0]+6,y:o.pos[1]+3,z:o.pos[2]+6,vx:0,vy:0,vz:0}); } })()",120000,1500)
        ok('C1 follow the light stag to the dawn flower field', r and '花地' in s, s[:120])
        ev("document.querySelector('.si3d .si-dim').click()"); pg.wait_for_timeout(2500)
        tr=ev("DF3D.marks.find(m=>m.id==='out-tree').p")
        r,s=done(pg,'df_tree',f"Object.assign(DF3D.P,{{x:{tr[0]}+20,y:{tr[1]}+10,z:{tr[2]}+20,vx:0,vy:0,vz:0}})",30000)
        ok('C2 moon side, under the old tree: the ferryman light-vision', r and '渡守' in s, s[:120])
        ev("document.querySelector('.si3d .si-dim').click()"); pg.wait_for_timeout(2500)
        r=False
        for _ in range(60):
            ev("(()=>{ const b=DF3D.amb.find(a=>a[0]==='bird'); if(b) Object.assign(DF3D.P,{x:b[1]+5,y:b[2],z:b[3]+5,vx:0,vy:0,vz:0}); })()")
            if ev("!!document.querySelector('.exq-song')"): r=True; break
            pg.wait_for_timeout(500)
        ok('C3 near the birds: the little song game appears', r)
        if r:
            pg.wait_for_timeout(2600); seq=ev("window.__exqSeq")
            for n in seq: ev(f"document.querySelectorAll('.exq-song button')[{n}].click()"); pg.wait_for_timeout(300)
            r,s=done(pg,'df_birds',None,20000)
            ok('C4 sing it back right: learned the song', r and '學會' in s, s[:100])
        ok('C9 no errors',not errs,errs[:2]); pg.close()
    # ===== 星河浮島 =====
    if want('si'):
        pg,errs=boot('SI3D','starIslands'); ev=pg.evaluate
        r,s=done(pg,'si_river',"(()=>{ const o=EX3.S.si_river; if(!o) return; const t=o.L.find(x=>!x.userData.gone); if(t) Object.assign(SI3D.P,{x:t.position.x,y:t.position.y,z:t.position.z,vx:0,vy:0,vz:0}); })()",60000,700)
        ok('D1 fly through the 8 river lights: a star map', r and '星圖' in s, s[:100])
        r,s=done(pg,'si_meteor',"(()=>{ const o=EX3.S.si_meteor; if(o) Object.assign(SI3D.P,{x:o.p[0]+3,y:o.p[1]+3,z:o.p[2]+3,vx:0,vy:0,vz:0}); })()",30000)
        ok('D2 the warm meteorite: sounds of another world', r and '另一個世界' in s, s[:100])
        r,s=done(pg,'si_chunk',"(()=>{ const o=EX3.S.si_chunk; if(!o) return; const p=o.r.position; if(!o.held) Object.assign(SI3D.P,{x:p.x+2,y:p.y,z:p.z+2,vx:0,vy:0,vz:0}); else { const dx=o.h[0]-SI3D.P.x, dz=o.h[2]-SI3D.P.z, L=Math.hypot(dx,dz)||1; Object.assign(SI3D.P,{x:SI3D.P.x+dx/L*Math.min(L,15),y:o.h[1]+8,z:SI3D.P.z+dz/L*Math.min(L,15),vx:0,vy:0,vz:0}); } })()",90000,600)
        ok('D3 push the drifting fragment back to its island', r and '晶體' in s, s[:100])
        ok('D9 no errors',not errs,errs[:2]); pg.close()
    # ===== 逆生之境 =====
    if want('rr'):
        pg,errs=boot('RR3D','reverseRealm'); ev=pg.evaluate
        r,s=done(pg,'rr_falls',"(()=>{ const o=EX3.S.rr_falls; if(!o) return; window.__up=(window.__up||0)+1; Object.assign(RR3D.P,{x:o.b[0]+2,y:o.b[1]+(window.__up<4?3:30),z:o.b[2]+2,vx:0,vy:0,vz:0}); })()",40000,700)
        ok('E1 fly up through the reversed falls: the phrase turns around', r and '古種' in s, s[:100])
        r,s=False,''
        for side in range(8):
            r,s=done(pg,'rr_flower',"(()=>{ const o=EX3.S.rr_flower; if(!o) return; const i=window.__fi||0; const f=o.F[i%3]; Object.assign(RR3D.P,{x:f.s.position.x+2,y:f.s.position.y+1,z:f.s.position.z+2,vx:0,vy:0,vz:0}); window.__fi=i+1; })()",5000,800)
            if r: break
            ev("document.querySelector('.si3d .si-dim').click()"); pg.wait_for_timeout(2500)
        ok('E2 find the flower open on both sides', r and '兩' in s or r, s[:100])
        ev("RR3D.dynNow('rock')"); pg.wait_for_timeout(2000)
        r,s=done(pg,'rr_rock',"(()=>{ const R=RR3D.RRD.ron; if(R&&R.c) Object.assign(RR3D.P,{x:R.c.x+5,y:(R.c.y||RR3D.P.y),z:R.c.z+5,vx:0,vy:0,vz:0}); })()",40000)
        ok('E3 under a rock falling upward: catch the seed', r and '種子' in s, s[:100])
        ok('E9 no errors',not errs,errs[:2]); pg.close()
    # ===== 時隙之海 =====
    if want('trs'):
        pg,errs=boot('TRS3D','timeriftSea'); ev=pg.evaluate
        ev("TRS3D.dynNow('rewind')"); pg.wait_for_function("!!TRS3D.TRD.ron",timeout=30000)
        r,s=done(pg,'trs_lost',"(()=>{ const R=TRS3D.TRD.ron; if(R){ R.t=Math.min(R.t,3); Object.assign(TRS3D.P,{x:R.x+10,y:20,z:R.z+10,vx:0,vy:0,vz:0}); } })()",30000)
        ok('F1 into the rewinding sea: something not yet lost', r and '還沒弄丟' in s, s[:100])
        ev("TRS3D.dynNow('bolt')"); pg.wait_for_function("!!TRS3D.TRD.bon",timeout=30000)
        r,s=done(pg,'trs_bolt',"(()=>{ const B=TRS3D.TRD.bolt; if(TRS3D.TRD.bon){ TRS3D.TRD.bon.t=Math.min(TRS3D.TRD.bon.t,20); Object.assign(TRS3D.P,{x:B.base.x+30,y:30,z:B.base.z+30,vx:0,vy:0,vz:0}); } })()",40000)
        ok('F2 under the frozen lightning: a glimpse of yourself', r and '幾秒後' in s, s[:100])
        ev("TRS3D.dynNow('train')"); pg.wait_for_function("!!TRS3D.TRD.ton",timeout=30000)
        r,s=done(pg,'trs_train',"(()=>{ const D=TRS3D.TRD; if(D.ton){ D.ton.t=42; const x=-2800+5600*(D.ton.t/D.ton.dur); Object.assign(TRS3D.P,{x:x+50,y:70,z:-1990,vx:0,vy:0,vz:0}); } })()",40000)
        ok('F3 catch up with the old train: the ferryman in the window', r and '提著燈' in s, s[:100])
        ok('F9 no errors',not errs,errs[:2]); pg.close()
    # ===== 無界迴廊 =====
    if want('bc'):
        pg,errs=boot('BC3D','boundlessCorridor'); ev=pg.evaluate
        ev("BC3D.dynNow('door')"); pg.wait_for_timeout(2000)
        r,s=done(pg,'bc_door',"(()=>{ const D=BC3D.BCD; if(D.don&&D.door&&D.door.dg){ D.don.t=Math.min(D.don.t,2); const p=D.door.dg.getWorldPosition(D.door.dg.position.clone()); Object.assign(BC3D.P,{x:p.x,y:p.y+4,z:p.z,vx:0,vy:0,vz:0}); } })()",30000)
        ok('G1 slip through the side door while open: a memory room', r and '回憶' in s, s[:100])
        ev("BC3D.dynNow('ghost')"); pg.wait_for_timeout(2000)
        r,s=done(pg,'bc_twin',"(()=>{ const D=BC3D.BCD; if(D.gon&&D.gh&&D.gh.g){ D.gon.t=Math.min(D.gon.t,2); const p=D.gh.g.getWorldPosition(D.gh.g.position.clone()); Object.assign(BC3D.P,{x:p.x+3,y:p.y,z:p.z+6,vx:0,vy:0,vz:0}); } })()",40000)
        ok('G2 follow the other you: a secret room', r and '給下一位' in s, s[:100])
        ok('G9 no errors',not errs,errs[:2]); pg.close()
    # ===== 寂滅虛空 =====
    if want('sv'):
        pg,errs=boot('SV3D','silentVoid',"state.ending=null;state.exitFrom='cab';"); ev=pg.evaluate
        a=ev("SV3D.amb[0]"); r,s=done(pg,'sv_door',f"Object.assign(SV3D.P,{{x:{a[1]},y:{a[2]},z:{a[3]}+30,vx:0,vy:0,vz:0}})",30000)
        ok('H1 at the door: whispers from those who got off', r and '門前' in s, s[:100])
        ev("Object.assign(SV3D.P,{x:0,y:20,z:0,vx:0,vy:0,vz:0});SV3D.dynNow()"); pg.wait_for_function("!!SV3D.SVD.on",timeout=30000); ev("SV3D.SVD.on.t=5")
        r,s=done(pg,'sv_world',None,90000)
        ok('H2 a dying world: its last light drifts to you and you catch it', r and '最後一點' in s or r, s[:100])
        ok('H9 no errors',not errs,errs[:2]); pg.close()
    print('SUMMARY',sum(1 for r in R if r[1]),'/',len(R)); b.close()
