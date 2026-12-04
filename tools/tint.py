"""第五階段整合測試：同一個存檔走完五界、舊存檔、效能、2D 備援"""
import sys, math, json
from playwright.sync_api import sync_playwright
exec([l for l in open('ttrs3d.py').read().splitlines() if l.startswith('BASE=')][0])
res=[]; PERF={}
def ok(n,c,info=''):
    res.append((n,bool(c))); print(('PASS' if c else 'FAIL'),n,info if info!='' else '',flush=True)
CLR="closeAll();document.querySelectorAll('#layer .dlg,#layer .cine,#layer .ov,#announce,.toast').forEach(e=>e.remove())"
LSF=['ls_trs_tree','ls_trs_rings','ls_trs_skull','ls_rr_root','ls_rr_bloom','ls_rr_again','ls_bc_loop','ls_bc_rev','ls_bc_mark','ls_si_bones','ls_si_motes','ls_si_crystal']
MODS={'timeriftSea':'TRS3D','reverseRealm':'RR3D','boundlessCorridor':'BC3D','starIslands':'SI3D','silentVoid':'SV3D'}
# 每一幀的 draw call、WebGL context 數
INIT="""window.LOCK_TEST=1; window.__dc=0; window.__ctx=0;
for(const C of [WebGLRenderingContext,WebGL2RenderingContext]) for(const f of ['drawElements','drawArrays','drawElementsInstanced','drawArraysInstanced']){ const o=C.prototype[f]; if(o) C.prototype[f]=function(){ window.__dc++; return o.apply(this,arguments); }; }
const gc=HTMLCanvasElement.prototype.getContext; HTMLCanvasElement.prototype.getContext=function(t,...a){ const r=gc.call(this,t,...a); if(r&&/webgl/.test(t)&&!this.__c){ this.__c=1; window.__ctx++; } return r; };"""
def errh(errs):
    return lambda m: errs.append(m.text[:300]) if m.type=='error' and 'TUNNEL' not in m.text and 'GL Driver' not in m.text else None
def page(b,test3d=True,extra=''):
    pg=b.new_page(viewport={'width':1280,'height':720}); errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('console',errh(errs))
    pg.add_init_script(INIT+(''.join(f"window.{m}_TEST=true;" for m in MODS.values()) if test3d else '')+extra)
    pg.goto('http://127.0.0.1:8766/'); pg.wait_for_timeout(900); return pg,errs
def frames(pg,n=6):
    pg.evaluate(f"window.__fc=0;(function f(){{window.__fc++; if(window.__fc<{n}) requestAnimationFrame(f);}})()"); pg.wait_for_function(f"window.__fc>={n}",timeout=60000); pg.wait_for_timeout(60)
def go(pg,loc):
    """回車上→換到 loc→下車，等 3D 好"""
    ev=pg.evaluate; M=MODS[loc]
    ev(CLR+";state.currentPhase='docked';state.currentCarriage='cab';render()"); pg.wait_for_timeout(500)
    ev(f"state.currentLocation='{loc}';if(!state.visitedLocations.includes('{loc}'))state.visitedLocations.push('{loc}');state.exitFrom='cab';state.currentPhase='outside';save();render()")
    pg.wait_for_function(f"{M}.ready||{M}.failed",timeout=120000); pg.wait_for_timeout(2200); ev(CLR)
    return M
def perf(pg,M,tag):
    ev=pg.evaluate
    ev("window.__f0=0;window.__d0=window.__dc;window.__t0=performance.now();(function f(){ if(performance.now()-window.__t0<4000){ window.__f0++; requestAnimationFrame(f);} })()")
    pg.wait_for_timeout(4300)
    r=ev("({fps:window.__f0/4,dc:Math.round((window.__dc-window.__d0)/Math.max(1,window.__f0)),heap:performance.memory?Math.round(performance.memory.usedJSHeapSize/1048576):-1,ctx:window.__ctx})")
    PERF[tag]=r; print('PERF',tag,r,flush=True); return r
def put(pg,M,v): pg.evaluate(f"Object.assign({M}.P,{v},{{vx:0,vy:0,vz:0}})")
def flag(pg,k): return pg.evaluate(f"!!state.storyFlags.{k}")
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--enable-precise-memory-info','--js-flags=--expose-gc'])
    # ========== A. 同一個存檔：時隙之海 → 逆生 → 迴廊 → 浮島 → 虛空 ==========
    pg,errs=page(b); ev=pg.evaluate
    ev(BASE+"state.ending=null;"+';'.join(f"delete state.storyFlags.{k}" for k in LSF+['ls_trs_rg','ls_rr_bloomJ'])+";state.currentPhase='docked';state.currentCarriage='cab';save();PANO.active=null;RUNNING=true;render()")
    pg.wait_for_timeout(600); ev(CLR)
    log0=ev("state.log.length")
    # --- 時隙之海 ---
    M=go(pg,'timeriftSea'); ok('A0 TRS 3D',ev(f"{M}.ready&&!{M}.failed"))
    perf(pg,M,'TRS')
    put(pg,M,"{x:360,y:30,z:-170}"); frames(pg); put(pg,M,"{x:360,y:150,z:-170}"); frames(pg); put(pg,M,"{x:360,y:262,z:-170}"); frames(pg); pg.wait_for_timeout(400)
    for i in range(3):
        g=ev(f"(()=>{{const g=TRS3D.LS.rings[{i}];return {{c:g.c,f:g.f}}}})()"); c,f=g['c'],g['f']
        for d in (12,3,-4,-12): put(pg,M,f"{{x:{c[0]+f[0]*d},y:{c[1]+3},z:{c[2]+f[2]*d}}}"); frames(pg)
    pg.wait_for_timeout(400)
    k=ev("TRS3D.LS.skull.C[15]"); put(pg,M,f"{{x:{k[0]},y:{k[1]},z:{k[2]}}}"); frames(pg); pg.wait_for_timeout(400)
    ok('A1 TRS three stages',all(flag(pg,x) for x in LSF[0:3]),[flag(pg,x) for x in LSF[0:3]])
    # 存檔→重新整理→讀檔，旗標還在
    ev("save()"); pg.reload(); pg.wait_for_timeout(1200)
    ev("document.querySelector('#mainscreen,#mainscreen-out')?.remove();closeAll();state=load();PANO.active=null;RUNNING=true;render()"); pg.wait_for_timeout(600)
    ok('A2 flags survive reload',all(flag(pg,x) for x in LSF[0:3]))
    # --- 逆生之境 ---
    M=go(pg,'reverseRealm'); ok('A3 RR 3D',ev(f"{M}.ready&&!{M}.failed"))
    perf(pg,M,'RR')
    for y in (290,380,478): put(pg,M,f"{{x:-450,y:{y},z:250}}"); frames(pg)
    pg.wait_for_timeout(300); ev(f"{M}.LSX.force=1"); frames(pg,3)
    for y in (340,331,322): put(pg,M,f"{{x:-150,y:{y},z:520}}"); frames(pg)
    pg.wait_for_timeout(300)
    ok('A4 RR root + bloom',flag(pg,'ls_rr_root') and flag(pg,'ls_rr_bloom'))
    ok('A5 RR stage3 waits for next journey',not flag(pg,'ls_rr_again'))
    ev(f"{M}.LSX.force=null")
    # --- 無界迴廊 ---
    M=go(pg,'boundlessCorridor'); ok('A6 BC 3D',ev(f"{M}.ready&&!{M}.failed"))
    perf(pg,M,'BC')
    A=ev(f"{M}.LSX.arches.map(a=>({{z:a.z,h:a.h}}))")
    def thru(i,d):
        a=A[i]; y=60-a['h']*.3
        put(pg,M,f"{{x:-330,y:{y},z:{a['z']+6*d}}}"); frames(pg,3); put(pg,M,f"{{x:-330,y:{y},z:{a['z']-6*d}}}"); frames(pg,3)
    for i in range(7): thru(i,1)
    pg.wait_for_timeout(1500); ev(CLR)
    # 從拱門外側繞到最小那道門後面（不穿過拱門）
    y6=60-A[6]['h']*.3
    for v in (f"{{x:-330+90,y:{y6},z:{A[0]['z']+36}}}",f"{{x:-330+90,y:{y6},z:{A[6]['z']-8}}}",f"{{x:-330,y:{y6},z:{A[6]['z']-8}}}"): put(pg,M,v); frames(pg,3)
    for i in range(6,-1,-1): thru(i,-1)
    pg.wait_for_timeout(1500); ev(CLR); print('dbg BC',[flag(pg,x) for x in LSF[6:9]])
    pg.wait_for_timeout(12000); ev(CLR)
    d=ev(f"{M}.LSX.deskP"); put(pg,M,f"{{x:{d[0]},y:{d[1]+3},z:{d[2]+4}}}"); frames(pg); pg.wait_for_timeout(300)
    ok('A7 BC three stages',all(flag(pg,x) for x in LSF[6:9]),[flag(pg,x) for x in LSF[6:9]])
    # --- 星河浮島 ---
    M=go(pg,'starIslands'); ok('A8 SI 3D',ev(f"{M}.ready&&!{M}.failed"))
    perf(pg,M,'SI')
    R=ev(f"{M}.LSX.ribs.map(r=>[r.C.x,r.C.y,r.C.z])")
    put(pg,M,f"{{x:{R[1][0]},y:{R[1][1]},z:{R[1][2]}}}"); frames(pg); put(pg,M,f"{{x:{R[12][0]},y:{R[12][1]},z:{R[12][2]}}}"); frames(pg); pg.wait_for_timeout(300)
    ev("chapS(); if(!state.chap.ended.includes(2)) state.chap.ended.push(2)"); put(pg,M,"{x:-400,y:80,z:360}"); frames(pg); pg.wait_for_timeout(300)
    bp=ev(f"{M}.LSX.big.position.toArray()"); put(pg,M,f"{{x:{bp[0]+4},y:{bp[1]},z:{bp[2]}}}"); frames(pg); pg.wait_for_timeout(300)
    ok('A9 SI three stages',all(flag(pg,x) for x in LSF[9:12]),[flag(pg,x) for x in LSF[9:12]])
    # --- 下一趟旅程回逆生之境：第三段 ---
    ev("state.journeyCount++;save()")
    M=go(pg,'reverseRealm'); put(pg,M,"{x:-150,y:300,z:440}"); frames(pg); pg.wait_for_timeout(300)
    ok('A10 RR stage3 on next journey',flag(pg,'ls_rr_again'))
    ok('A11 all twelve stages',ev("svLight()")==12)
    # 日誌：12 段各一筆、沒有重複
    L=ev("state.log.slice(%d).map(l=>typeof l==='string'?l:(l.t||l.text||JSON.stringify(l)))"%log0)
    ok('A12 twelve journal lines, no dupes',len(L)>=12 and len(set(L))==len(L),len(L))
    # 一次性：全部再跑一遍，日誌不變
    n0=ev("state.log.length")
    M=go(pg,'timeriftSea'); put(pg,M,"{x:360,y:30,z:-170}"); frames(pg); put(pg,M,"{x:360,y:262,z:-170}"); frames(pg); put(pg,M,f"{{x:{k[0]},y:{k[1]},z:{k[2]}}}"); frames(pg); pg.wait_for_timeout(300)
    M=go(pg,'starIslands'); put(pg,M,f"{{x:{R[1][0]},y:{R[1][1]},z:{R[1][2]}}}"); frames(pg); put(pg,M,f"{{x:{R[12][0]},y:{R[12][1]},z:{R[12][2]}}}"); frames(pg); pg.wait_for_timeout(300)
    ok('A13 revisits give nothing twice',ev("state.log.length")==n0)
    # --- 寂滅虛空：真的結局（不是假的），一路點過劇情 ---
    ev(CLR+";state.currentPhase='docked';state.currentCarriage='cab';state.currentLocation='silentVoid';save();render()"); pg.wait_for_timeout(500)
    ok('A14 void arrival event ready',ev("EVENTS.void_door.need()&&!done('void_door')&&!done('finale')"))
    M=go(pg,'silentVoid'); ok('A15 SV 3D',ev(f"{M}.ready&&!{M}.failed"))
    perf(pg,M,'SV')
    pg.wait_for_timeout(2600); ok('A16 fragments fully lit',ev("SV3D.lit")==1,ev("SV3D.lit"))
    D=ev("SV3D.DOOR")
    put(pg,M,f"{{x:{D['x']},y:{D['y']},z:{D['z']+8},yaw:Math.PI}}"); frames(pg,3); put(pg,M,f"{{x:{D['x']},y:{D['y']},z:{D['z']-6}}}"); frames(pg,3)
    ok('A17 through the door',ev("SV3D.gone")==1)
    pg.wait_for_timeout(2500)
    # 點過所有的劇情畫面
    for _ in range(160):
        c=ev("(()=>{const c=[...document.querySelectorAll('#layer .cine')].find(e=>!e._end);if(c){c.click();return 1;}return 0})()")
        if not c and ev("!!(state.ending||state.storyFlags.finaleTried)"): break
        pg.wait_for_timeout(300)
    end=ev("({ending:state.ending,tried:state.storyFlags.finaleTried||0,fin:done('finale'),ph:state.currentPhase})")
    ok('A18 a real ending resolved',end['ending'] or end['tried']>=1,end)
    ok('A19 3D closed, back on train',not ev("SV3D.on()") and end['ph']=='docked')
    ok('A20 no errors through the whole run',not errs,errs[:5])
    pg.close()
    # ========== B. 舊存檔 ==========
    def oldsave(js,desc):
        pg,errs=page(b); ev=pg.evaluate
        ev(BASE+js+";save()"); s=ev("localStorage.getItem(SAVE_KEY)")
        pg.reload(); pg.wait_for_timeout(1200)
        ev("document.querySelector('#mainscreen,#mainscreen-out')?.remove();closeAll();state=load();PANO.active=null;RUNNING=true;render()"); pg.wait_for_timeout(900)
        return pg,errs,ev
    # B1：更新前的存檔，完全沒有 ls_* 旗標、也沒有 storyFlags 的新鍵
    pg,errs,ev=oldsave("for(const k in state.storyFlags) if(k.startsWith('ls_')) delete state.storyFlags[k];state.currentPhase='docked';state.currentCarriage='cab'","no ls flags")
    ok('B1 old save loads, nothing found yet',ev("!!state&&svLight()===0&&!Object.keys(state.storyFlags).some(k=>k.startsWith('ls_'))"))
    M=go(pg,'boundlessCorridor'); ok('B2 old save can explore',ev("BC3D.ready&&!BC3D.failed"))
    ok('B3 no errors',not errs,errs[:4]); pg.close()
    # B4：停在虛空、試過一次結局（長夜）的舊存檔
    pg,errs,ev=oldsave("state.currentLocation='silentVoid';state.currentPhase='docked';state.currentCarriage='cab';state.storyFlags.finaleTried=1;state.ending=null","night tried")
    ok('B4 night-tried save: can step out, door is there',ev("hasOutside('silentVoid')&&canOut()"))
    ev("state.exitFrom='cab';state.currentPhase='outside';save();render()"); pg.wait_for_function("SV3D.ready||SV3D.failed",timeout=120000); pg.wait_for_timeout(1500)
    ok('B5 door mark shown',ev("SV3D.marks.some(m=>m.id==='out-door-sv')"))
    ok('B6 no errors',not errs,errs[:4]); pg.close()
    # B7：已經看過結局（晨曦）的舊存檔
    pg,errs,ev=oldsave("state.currentLocation='silentVoid';state.currentPhase='docked';state.currentCarriage='cab';state.ending='dawn';state.completedEvents.push('finale')","ended")
    ok('B7 ended save: arrival line hidden',not ev("EVENTS.void_door.need()"))
    ev("window._pf=0;playFinale=function(n){window._pf++;n&&n()};0"); ev("svFinale()"); pg.wait_for_timeout(800)
    ok('B8 ended save: no replay',ev("window._pf")==0)
    ok('B9 no errors',not errs,errs[:4]); pg.close()
    # ========== C. 效能：五界進出三輪，記憶體與 context 不累積 ==========
    pg,errs=page(b); ev=pg.evaluate
    ev(BASE+"state.currentPhase='docked';state.currentCarriage='cab';save();PANO.active=null;RUNNING=true;render()"); pg.wait_for_timeout(500)
    heaps=[]; ctxs=[]
    for rnd in range(3):
        for loc in MODS: go(pg,loc); frames(pg,10)
        ev(CLR+";state.currentPhase='docked';render()"); pg.wait_for_timeout(1500); ev("window.gc&&gc()"); pg.wait_for_timeout(800)
        heaps.append(ev("performance.memory?Math.round(performance.memory.usedJSHeapSize/1048576):-1")); ctxs.append(ev("window.__ctx"))
    print('HEAP',heaps,'CTX',ctxs)
    ok('C1 heap not growing round to round',heaps[2]<=heaps[1]*1.12+8,heaps)
    ok('C2 WebGL contexts not piling up',ctxs[2]==ctxs[1],ctxs)
    ok('C3 3D fully closed on train',ev("Object.values({TRS3D,RR3D,BC3D,SI3D,SV3D}).every(m=>!m.on())") and not ev("document.querySelector('.si3d')"))
    ok('C4 no errors',not errs,errs[:4]); pg.close()
    # ========== D. 2D 備援 ==========
    pg,errs=page(b,False); ev=pg.evaluate
    ev(BASE+"state.currentPhase='docked';state.currentCarriage='cab';save();PANO.active=null;RUNNING=true;render()"); pg.wait_for_timeout(500)
    TXT={'timeriftSea':('out-wave-trs','巨樹'),'reverseRealm':('out-inv-rr','山尖朝下'),'boundlessCorridor':('out-hall-bc','越來越小'),'starIslands':('out-river','鯨魚骨架'),'silentVoid':('out-frag-sv','晶體')}
    for loc,(hid,w) in TXT.items():
        ev(CLR+f";state.currentPhase='docked';render();state.currentLocation='{loc}';state.exitFrom='cab';state.currentPhase='outside';save();render()"); pg.wait_for_timeout(900); ev(CLR)
        on3=ev(f"{MODS[loc]}.on()"); has=ev(f"!!document.querySelector('#scene [data-hs=\"{hid}\"]')")
        h=ev(f"(()=>{{const h=HSDEF.find(h=>h.id==='{hid}');return typeof h.hint==='function'?h.hint():(h.hint||'')}})()")
        ok(f'D {loc}: 2D scene, landscape line in hotspot',not on3 and has and w in h,(on3,has,h[-40:]))
    ok('D no errors',not errs,errs[:4]); pg.close()
    # 3D 載入失敗 → 每界自動退回 2D
    pg,errs=page(b,True,"window.__failURL=1;")
    pg.route('**/three*.js',lambda r:r.abort()); pg.route('**/three*.mjs',lambda r:r.abort())
    ev=pg.evaluate
    ev(BASE+"state.currentPhase='docked';state.currentCarriage='cab';save();PANO.active=null;RUNNING=true;render()"); pg.wait_for_timeout(500)
    for loc,M in MODS.items():
        ev(CLR+f";state.currentPhase='docked';render();state.currentLocation='{loc}';state.exitFrom='cab';state.currentPhase='outside';save();render()")
        try: pg.wait_for_function(f"{M}.failed",timeout=30000)
        except Exception: pass
        pg.wait_for_timeout(500); ev(CLR)
        ok(f'E {loc}: three.js fails → 2D hotspots',ev(f"{M}.failed&&!{M}.on()") and ev("document.querySelectorAll('#scene [data-hs]').length")>2,(ev(f"{M}.failed"),ev("document.querySelectorAll('#scene [data-hs]').length")))
    ev("window._pf=0;playFinale=function(n){window._pf++;n&&n()};0")
    ev("document.querySelector('#scene [data-hs=\"out-door-sv\"]').click()"); pg.wait_for_timeout(1500)
    ok('E void door works without 3D',ev("window._pf")==1)
    errs2=[e for e in errs if 'net::' not in e and 'Failed to fetch' not in e and 'Failed to load' not in e and 'module script' not in e]
    ok('E no errors besides the blocked load',not errs2,errs2[:4]); pg.close()
    print('PERFJSON',json.dumps(PERF))
    print('SUMMARY',sum(1 for r in res if r[1]),'/',len(res))
    b.close()
