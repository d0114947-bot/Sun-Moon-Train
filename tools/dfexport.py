# 把遊戲裡的晨曦森林 3D 場景（日界）匯出成 glTF（.glb），給 Blender 用：位置、形狀、顏色跟遊戲一模一樣
from playwright.sync_api import sync_playwright
import base64, shutil
src=open('/mnt/user-data/uploads/Elaria_3D_Project/three.js-master/examples/jsm/exporters/GLTFExporter.js').read().replace("from 'three';","from './three.module.js';")
open('/home/claude/site/assets/gltfexp.js','w').write(src)
BASE="document.querySelector('#mainscreen,#mainscreen-out')?.remove();closeAll();state=freshState();state.introDone=true;state.prologueDone=true;state.act3={entered:true,canDepart:true};state.journeyCount=8;state.currentLocation='dawnForest';state.visitedLocations=['dawnForest'];state.carSeen=TRAIN.slice();state.annSeen='x';state.currentPhase='outside';state.currentCarriage='cab';state.world=state.world||{};state.world.dimension='sun';save();PANO.active=null;RUNNING=true;render();"
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    pg=b.new_page(viewport={'width':800,'height':500}); ev=pg.evaluate; W=pg.wait_for_timeout
    pg.add_init_script("window.DF3D_TEST=true;window.LOCK_TEST=1"); pg.goto('http://127.0.0.1:8766/'); W(1000)
    ev(BASE); pg.wait_for_function("DF3D.ready||DF3D.failed",timeout=150000); W(3000)
    data=ev("""(async()=>{
      const T=await import(new URL(SL3D_URL,location.href).href), {GLTFExporter}=await import(new URL('gltfexp.js',new URL(SL3D_URL,location.href)).href);
      const S=window.DF3D_SCENE, out=new T.Scene();
      /* 只匯出場景本身：不要天空球、標記、玩家、灰塵、螢火蟲、霧片、光束（這些在 Blender 另外做） */
      S.children.forEach(o=>{ if(o.isLight||o.isPoints||o.isSprite) return; if(o.isMesh&&o.material&&o.material.isShaderMaterial&&o.geometry.type==='SphereGeometry') return;
        if(o.isGroup&&o.children.length&&o.children.every(c=>c.isMesh&&c.material.blending===T.AdditiveBlending)) return; if(o.userData&&o.userData.isMark) return;
        const c=o.clone(true); c.traverse(x=>{ if(x.isSprite||x.isPoints||(x.userData&&x.userData.hsg)){ x.visible=false; } }); out.add(c); });
      out.traverse(x=>{ if(x.isMesh&&x.material&&x.material.isShaderMaterial){ const w=new T.MeshStandardMaterial({color:new T.Color(.62,.6,.86),roughness:.1,transparent:true,opacity:.7}); w.name='Stream'; x.material=w; } });
      const ex=new GLTFExporter(); const buf=await ex.parseAsync(out,{binary:true,onlyVisible:true});
      let s=''; const u=new Uint8Array(buf); for(let i=0;i<u.length;i+=32768) s+=String.fromCharCode.apply(null,u.subarray(i,i+32768)); return btoa(s); })()""")
    open('/mnt/user-data/outputs/dawn_forest_game.glb','wb').write(base64.b64decode(data))
    b.close()
import os; os.remove('/home/claude/site/assets/gltfexp.js')
print('bytes',os.path.getsize('/mnt/user-data/outputs/dawn_forest_game.glb'))
