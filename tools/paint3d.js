/* =====================================================================
   插畫質感（共用）：亮的地方微微暈開（bloom）＋插畫的調色（飽和、亮處偏一種顏色、暗處偏另一種顏色、四周微微暗下來）
   ・每個 3D 場景給兩組「看起來的樣子」：日界、月界；切換時跟著慢慢變
   ・載入失敗（舊的裝置）：照原本的方式畫，不加後製
   ===================================================================== */
const PAINT3D=(()=>{ let PP=null, P=null;
 const VS='varying vec2 vUv; void main(){ vUv=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }';
 const FS=`uniform sampler2D tDiffuse; uniform float sat; uniform float con; uniform float vig; uniform vec3 hiT; uniform vec3 loT; varying vec2 vUv;
  void main(){ vec3 c=texture2D(tDiffuse,vUv).rgb; float l=dot(c,vec3(.299,.587,.114));
   c=mix(vec3(l),c,sat); c=mix(c,c*loT,(1.-smoothstep(.15,.55,l))*.55); c+=hiT*smoothstep(.55,1.,l);
   c=(c-.5)*con+.5; float v=distance(vUv,vec2(.5)); c*=1.-vig*smoothstep(.4,.85,v); gl_FragColor=vec4(clamp(c,0.,1.),1.); }`;
 function load(){ if(!P) P=import(new URL('three-post.js',new URL(SL3D_URL,location.href)).href).then(m=>{ PP=m; }).catch(e=>console.warn('沒有後製（bloom），照樣畫',e)); return P; }
 function make(T,R,scene,cam,A,B){ if(!PP) return null;
  const C=new PP.EffectComposer(R); C.addPass(new PP.RenderPass(scene,cam)); const BL=new PP.UnrealBloomPass(new T.Vector2(640,360),A.bloom,A.radius,A.th); C.addPass(BL); C.addPass(new PP.OutputPass());
  const G=new PP.ShaderPass({uniforms:{tDiffuse:{value:null},sat:{value:A.sat},con:{value:A.con},vig:{value:A.vig},hiT:{value:new T.Vector3(...A.hi)},loT:{value:new T.Vector3(...A.lo)}},vertexShader:VS,fragmentShader:FS}); C.addPass(G);
  let lastM=-1, W0=0, H0=0, D0=0;
  return { bloom:BL, grade:G,
   set(m){ if(Math.abs(m-lastM)<1e-3) return; lastM=m; const L=k=>A[k]+(B[k]-A[k])*m; BL.strength=L('bloom'); BL.radius=L('radius'); BL.threshold=L('th');
    const u=G.uniforms; u.sat.value=L('sat'); u.con.value=L('con'); u.vig.value=L('vig'); for(let i=0;i<3;i++){ u.hiT.value.setComponent(i,A.hi[i]+(B.hi[i]-A.hi[i])*m); u.loT.value.setComponent(i,A.lo[i]+(B.lo[i]-A.lo[i])*m); } },
   render(W,H,D){ if(W!==W0||H!==H0||D!==D0){ W0=W; H0=H; D0=D; C.setPixelRatio(D); C.setSize(W,H); } C.render(); } }; }
 return {load,make,get on(){ return !!PP; }};
})();
