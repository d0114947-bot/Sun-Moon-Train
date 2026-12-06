from playwright.sync_api import sync_playwright
import json
R=[]
def ok(n,c,x=''): R.append(c); print(('PASS ' if c else 'FAIL ')+n,'' if c else x, flush=True)
def BASE(loc,ph='outside',car='cab'): return f"document.querySelector('#mainscreen,#mainscreen-out')?.remove();closeAll();state=freshState();state.introDone=true;state.prologueDone=true;state.act3={{entered:true,canDepart:true}};state.journeyCount=8;state.currentLocation='{loc}';state.visitedLocations=['dawnForest','starIslands','reverseRealm','boundlessCorridor','timeriftSea'];state.carSeen=TRAIN.slice();state.annSeen='x';state.storyFlags.metDragon=1;state.currentPhase='{ph}';state.currentCarriage='{car}';save();PANO.active=null;RUNNING=true;"
def clean(ev): ev("closeAll();document.querySelectorAll('#layer .dlg,#layer .cine,#announce,.toast').forEach(e=>e.remove())")
MK="(id)=>{const e=document.querySelector('#scene [data-hs=\"'+id+'\"]'); if(!e) return null; const m=e.querySelector('.mk'), b=getComputedStyle(m,'::before'), c=getComputedStyle(m); return {gp:e.classList.contains('gp'),bc:c.borderTopColor,bo:+b.opacity,an:b.animationName,cls:e.className}}"
import sys
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    pg=b.new_page(viewport={'width':1280,'height':720}); ev=pg.evaluate; W=pg.wait_for_timeout; errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.add_init_script("window.LOCK_TEST=1"); pg.goto('http://127.0.0.1:8766/'); W(1000)
    ok('G0 the test browser counts as a mouse (hover) device',ev("matchMedia('(hover:hover) and (pointer:fine)').matches"))
    ev(BASE('dawnForest')+"render()"); W(600); clean(ev); ev("render()"); W(800)
    ids=ev("[...document.querySelectorAll('#scene .hs.gp')].map(e=>e.dataset.hs)")
    ok('G1 dawn forest: scene-object hotspots use the new look',len(ids)>=2,ids)
    st=[ev(MK,i) for i in ids]
    norm=[x for x in st if 'st-normal' in x['cls'] or 'st-done' in x['cls']]; imp=[x for x in st if 'st-important' in x['cls']]
    ok('G2 no glowing dot: the round marker is gone (transparent)',all(x['bc']=='rgba(0, 0, 0, 0)' for x in st),st[:2])
    ok('G3 ordinary ones are dark until the mouse comes',all(x['bo']<.05 for x in norm),norm[:2])
    ok('G4 first-time / new ones breathe softly',all(x['an']=='gpbreath' for x in imp),imp[:2])
    pg.screenshot(path='glow2d_df.png')
    tgt=ids[0]; bb=pg.locator(f'#scene [data-hs="{tgt}"] .mk').bounding_box(); pg.mouse.move(bb['x']+bb['width']/2,bb['y']+bb['height']/2); W(700)
    ok('G5 mouse over it: that place lights up',ev(MK,tgt)['bo']>.9,ev(MK,tgt))
    pg.screenshot(path='glow2d_df_hover.png'); pg.mouse.move(5,5); W(500)
    ok('G6 labels are all still there',all(ev(f"!!document.querySelector('#scene [data-hs=\"{i}\"] .lb')") for i in ids))
    bk=ev("[...document.querySelectorAll('#scene .hs.back,#scene .hs.door,#scene .hs.exit')].map(e=>e.classList.contains('gp'))")
    dyn=ev("[...document.querySelectorAll('#scene [data-hs^=\"out-f\"],#scene [data-hs^=\"out-wild\"]')].map(e=>e.classList.contains('gp'))")
    ok('G7b forage spots and wild plants (not painted in the picture) keep their glowing dot',len(dyn)>0 and not any(dyn),dyn)
    ok('G7 return / doors keep their own buttons',not any(bk),bk)
    ev(BASE('dawnForest','docked','cab')+"render()"); W(600); clean(ev); ev("render()"); W(800); pg.screenshot(path='glow2d_cab.png')
    ok('G8 no page errors (2D)',not errs,errs[:3])
    b.close()
    # 手機：維持原本的光點
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    ctx=b.new_context(**p.devices['iPhone 13 landscape'] if 'iPhone 13 landscape' in p.devices else p.devices['iPhone 13']); pg=ctx.new_page(); ev=pg.evaluate; W=pg.wait_for_timeout
    pg.add_init_script("window.LOCK_TEST=1"); pg.goto('http://127.0.0.1:8766/'); W(1500)
    ev(BASE('dawnForest')+"render()"); W(600); clean(ev); ev("render()"); W(800)
    ids=ev("[...document.querySelectorAll('#scene .hs.gp')].map(e=>e.dataset.hs)")
    st=[ev(MK,i) for i in ids]
    ok('M1 phone: keeps the original glowing markers (easier to find without a mouse)',len(st)>0 and all(x['bc']!='rgba(0, 0, 0, 0)' for x in st),st[:2])
    pg.screenshot(path='glow2d_phone.png'); b.close()
    # 3D
    for loc,flag,mod,objs,keep in [('timeriftSea','TRS3D_TEST','TRS3D',['out-lh-trs','out-wave-trs','out-train-trs','out-rift-trs'],'out-f0-trs'),('reverseRealm','RR3D_TEST','RR3D',['out-falls-rr','out-inv-rr','out-lily-rr'],'out-f0-rr'),('starIslands','SI3D_TEST','SI3D',['out-crystal','out-river'],'out-f0-si')]:
        b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
        pg=b.new_page(viewport={'width':1280,'height':720}); ev=pg.evaluate; W=pg.wait_for_timeout; errs=[]; logs=[]
        pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('console',lambda m:logs.append(m.text[:300]) if m.type in ('error','warning') else None)
        pg.add_init_script(f"window.{flag}=true; window.LOCK_TEST=1"); pg.goto('http://127.0.0.1:8766/'); W(1000)
        ev(BASE(loc)+"render()"); W(500); clean(ev); ev("render()")
        pg.wait_for_function(f"{mod}.ready||{mod}.failed",timeout=150000); W(3000)
        info=ev(f"{mod}.marks.map(m=>[m.id,m.orb.visible,!!m.glow,m.glow&&m.glow.n||0,!!(m.glow&&m.glow.halo)])"); print(loc,json.dumps(info,ensure_ascii=False))
        d={x[0]:x for x in info}
        ok(f'O1 {loc}: scene objects have no glowing dot; the object itself lights up',all(i in d and not d[i][1] and d[i][2] for i in objs),[d.get(i) for i in objs])
        ok(f'O2 {loc}: hard-to-find spots keep their dot',(keep not in d) or d[keep][1],d.get(keep))
        o=objs[0]; ev(f"(()=>{{const m={mod}.marks.find(x=>x.id==='{o}'); Object.assign({mod}.P,{{x:m.p[0]+m.reach*.7,y:m.p[1]+8,z:m.p[2]+m.reach*.7,vx:0,vy:0,vz:0}}); {mod}.P.yaw=Math.PI/4; {mod}.P.pitch=-.12;}})()")
        W(8000); u=max(ev(f"(()=>{{const m={mod}.marks.find(x=>x.id==='{o}'); return m.glow.v;}})()") or 0 for _ in range(1) if not W(400))
        for _ in range(8):
            u=max(u,ev(f"(()=>{{const m={mod}.marks.find(x=>x.id==='{o}'); return m.glow.v;}})()")); W(500)
        ok(f'O3 {loc}: flying close, {o} lights up (it twinkles now, capped so it never blows out)',u>.35,u)
        pg.screenshot(path=f'glow3d_{loc}.png')
        ev(f"(()=>{{const m={mod}.marks.find(x=>x.id==='{o}'); Object.assign({mod}.P,{{x:m.p[0]+m.reach*6,y:m.p[1]+30,z:m.p[2]+m.reach*6}});}})()"); W(6000)
        u2=ev(f"(()=>{{const m={mod}.marks.find(x=>x.id==='{o}'); return [m.glow.v,m.st];}})()")
        ok(f'O4 {loc}: far away it goes back to (almost) no glow',u2[0]<.55,u2)
        pg.screenshot(path=f'glow3d_{loc}_far.png')
        ok(f'O5 {loc}: no page / shader errors',not errs and not any('Shader' in l or 'hsGlow' in l for l in logs),(errs[:2],[l for l in logs if 'Shader' in l or 'hsGlow' in l][:2]))
        b.close()
print('ALL PASS' if all(R) else 'SOME FAIL')
