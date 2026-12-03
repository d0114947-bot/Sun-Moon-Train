import sys, base64, json
from playwright.sync_api import sync_playwright
which=sys.argv[1:] or ['df','si','rr','trs','bc']
DF=[l for l in open('tfauna.py').read().splitlines() if l.startswith('BASE=')][0].split('=',1)[1]; DF=eval(DF)
SIB="document.querySelector('#mainscreen,#mainscreen-out')?.remove();closeAll();state=freshState();state.introDone=true;state.prologueDone=true;state.act3={entered:true,canDepart:true};state.journeyCount=6;state.currentLocation='starIslands';state.visitedLocations=['dawnForest','starIslands'];state.carSeen=TRAIN.slice();state.annSeen='x';state.storyFlags.metDragon=1;state.currentPhase='outside';state.currentCarriage='habitat';save();PANO.active=null;RUNNING=true;render()"
RRB=[l for l in open('trr3d.py').read().splitlines() if l.strip().startswith('base=')][0].strip().split('=',1)[1]; RRB=eval(RRB)+"state.currentPhase='outside';state.currentCarriage='habitat';save();PANO.active=null;RUNNING=true;render()"
TRB=[l for l in open('ttrs3d.py').read().splitlines() if l.startswith('BASE=')][0].split('=',1)[1]; TRB=eval(TRB)+"state.currentPhase='outside';state.currentCarriage='cab';save();PANO.active=null;RUNNING=true;render()"
SC={'df':('DF3D',DF,'dawnForest'),'si':('SI3D',SIB,'starIslands'),'rr':('RR3D',RRB,'reverseRealm'),'trs':('TRS3D',TRB,'timeriftSea')}
REC="""(sec)=>new Promise(res=>{ const c=SFX.ctx, d=c.createMediaStreamDestination(); SFX._bus.connect(d); const an=c.createAnalyser(); an.fftSize=2048; SFX._bus.connect(an); const buf=new Float32Array(2048); let sum=0,n=0,pk=0;
 const iv=setInterval(()=>{ an.getFloatTimeDomainData(buf); for(const x of buf){ sum+=x*x; n++; pk=Math.max(pk,Math.abs(x)); } },100);
 const r=new MediaRecorder(d.stream), ch=[]; r.ondataavailable=e=>ch.push(e.data); r.onstop=async()=>{ clearInterval(iv); SFX._bus.disconnect(d); SFX._bus.disconnect(an); const b=new Blob(ch,{type:'audio/webm'}); const ab=await b.arrayBuffer(); let s=''; const u=new Uint8Array(ab); for(let i=0;i<u.length;i+=8192) s+=String.fromCharCode.apply(null,u.subarray(i,i+8192)); res({b64:btoa(s),rms:Math.sqrt(sum/Math.max(1,n)),pk}); }; r.start(); setTimeout(()=>r.stop(),sec*1000); })"""
def save(tag,r):
    open(f'snd_{tag}.webm','wb').write(base64.b64decode(r['b64'])); print(tag,'rms %.4f pk %.3f'%(r['rms'],r['pk']),flush=True)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--autoplay-policy=no-user-gesture-required'])
    for k in which:
        pg=b.new_page(viewport={'width':960,'height':540}); ev=pg.evaluate; W=pg.wait_for_timeout; errs=[]
        pg.on('pageerror',lambda e:errs.append(str(e)[:200]))
        if k=='bc':
            src=open('tbcshot.py').read(); a=src.find('    def cinetext'); z=src.find('    pg.wait_for_function("BC3D.ready')
            exec([l for l in open('tbc.py').read().splitlines() if l.startswith('BASE=')][0])
            pg.add_init_script("window.CHAP_TEST=1;window.BC3D_TEST=true;window.LOCK_TEST=1"); pg.goto('http://127.0.0.1:8766/'); W(1000)
            exec(src[a:z].replace('\n    ','\n')[4:] if False else '\n'.join(l[4:] for l in src[a:z].splitlines()))
            mod='BC3D'; loc='boundlessCorridor'
        else:
            mod,base,loc=SC[k]; pg.add_init_script(f"window.{mod}_TEST=true;window.LOCK_TEST=1"); pg.goto('http://127.0.0.1:8766/'); W(1000)
            ev("PREFS.sound=true;SFX.init();BGM.start()"); ev(base)
        pg.wait_for_function(f"{mod}.ready||{mod}.failed",timeout=180000); W(3000)
        ev("closeAll();document.querySelectorAll('#layer .dlg,#layer .cine,#announce,.toast').forEach(e=>e.remove())")
        print(k,ev("[SCAPE.loc,BGM.on,SFX.ambKey,Object.keys(SCAPE.L).join(',')]"))
        if k=='df':
            ev("Object.assign(DF3D.P,{x:-60,y:4,z:-40+20,vx:0,vy:0,vz:0})"); W(1500); save('df_day',ev(REC,10))
            ev("Object.assign(DF3D.P,{x:-60,y:4,z:-40-8,vx:0,vy:0,vz:0})"); W(1500); save('df_river',ev(REC,8))
            ev(f"{mod}.dimToggle()"); W(4000); save('df_moon',ev(REC,10))
        elif k=='trs':
            save('trs_day',ev(REC,10)); ev("Object.assign(TRS3D.P,{x:-60,y:-60,z:200,vx:0,vy:0,vz:0})"); W(3000); print('uw',ev("SCAPE.info.uw")); save('trs_under',ev(REC,12)); 
        elif k=='bc':
            save('bc_day',ev(REC,10)); ev(f"{mod}.dimToggle()"); W(3000); ev("(()=>{const c=BC3D.DESK_C; Object.assign(BC3D.P,{x:c[0]+6,y:c[1]+8,z:c[2]+10,vx:0,vy:0,vz:0});})()"); W(1500); save('bc_desk_moon',ev(REC,8))
            ev("Object.assign(BC3D.P,{x:0,y:7,z:BC3D.CZ1+40,vx:0,vy:0,vz:0})"); W(1500); save('bc_door_moon',ev(REC,10))
        elif k=='rr':
            save('rr_day',ev(REC,10)); ev("(()=>{const m=RR3D.marks.find(m=>m.id==='out-falls-rr').p; Object.assign(RR3D.P,{x:m[0]+4,y:m[1],z:m[2]-20,vx:0,vy:0,vz:0});})()"); W(1500); save('rr_falls',ev(REC,8))
        elif k=='si':
            save('si_day',ev(REC,10)); ev(f"{mod}.dimToggle()"); W(4000); save('si_moon',ev(REC,10))
        # back to train: BGM should resume
        ev("closeAll();state.currentPhase='docked';state.currentCarriage='cab';render()"); W(2500); print(k,'back in train',ev("[SCAPE.loc,BGM.on,SFX.ambKey]"),'errs',errs[:2],flush=True)
        pg.close()
    b.close()
