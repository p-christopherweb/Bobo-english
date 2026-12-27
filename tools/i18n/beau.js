/* ---- BEAUX GRAPHISMES 2 (pilote : monde de la rivière) ---- */
function vMerge(T,g){ /* fusionne toutes les pièces d'un groupe en un seul objet (beaucoup moins de travail pour le téléphone) */
  g.updateMatrixWorld(true);const inv=new T.Matrix4().copy(g.matrixWorld).invert(),P=[],N=[],C=[],mt=new T.Matrix4();
  g.traverse(o=>{if(!o.isMesh)return;mt.multiplyMatrices(inv,o.matrixWorld);let ge=o.geometry.index?o.geometry.toNonIndexed():o.geometry.clone();ge.applyMatrix4(mt);
    const pa=ge.attributes.position,na=ge.attributes.normal,c=o.material.color||new T.Color(1,1,1);for(let i=0;i<pa.count;i++){P.push(pa.getX(i),pa.getY(i),pa.getZ(i));N.push(na.getX(i),na.getY(i),na.getZ(i));C.push(c.r,c.g,c.b)}ge.dispose()});
  const bg=new T.BufferGeometry();bg.setAttribute('position',new T.Float32BufferAttribute(P,3));bg.setAttribute('normal',new T.Float32BufferAttribute(N,3));bg.setAttribute('color',new T.Float32BufferAttribute(C,3));
  const m=new T.Mesh(bg,new T.MeshStandardMaterial({vertexColors:true,roughness:.85}));m.castShadow=m.receiveShadow=true;
  const out=new T.Group();out.position.copy(g.position);out.rotation.copy(g.rotation);out.add(m);return out}
function vBeauPlanks(T,M,g,w,len,y,col,R,dark){ /* planches individuelles, couleur et hauteur légèrement variées */
  const n=Math.max(2,Math.round(len/.5)),pw=len/n-.05,base=new T.Color(col);
  for(let i=0;i<n;i++){const c=base.clone().offsetHSL((R()-.5)*.02,(R()-.5)*.08,(R()-.5)*.09),p=new T.Mesh(vRBox(T,w+(R()-.5)*.12,.14,pw,.06,.045),M('#'+c.getHexString(),{roughness:.85}));
    p.position.set((R()-.5)*.05,y+(R()-.5)*.025,-len/2+(i+.5)*len/n);p.rotation.y=(R()-.5)*.03;p.castShadow=p.receiveShadow=true;g.add(p)}
  [-1,1].forEach(s=>{const b=new T.Mesh(vRBox(T,.22,.26,len,.09,.07),M(dark));b.position.set(s*(w/2-.08),y-.17,0);b.castShadow=true;g.add(b)})}
function vBeauBridge(T,M,R,x,c){const g=new T.Group(),wood='#c98a4b',dark='#6b4426',L=14;
  vBeauPlanks(T,M,g,3,L,.88,wood,R,dark);
  [-1.45,1.45].forEach(xx=>{for(let z=-6.6;z<=6.61;z+=2.2){const p=new T.Mesh(new T.CylinderGeometry(.11,.13,1.05,12),M(dark));p.position.set(xx,1.36,z);p.castShadow=true;g.add(p);
      const cap=new T.Mesh(new T.SphereGeometry(.15,12,8),M(dark));cap.position.set(xx,1.9,z);g.add(cap);
      const leg=new T.Mesh(new T.CylinderGeometry(.16,.18,1.4,10),M('#5a3a22'));leg.position.set(xx*.95,.1,z);g.add(leg)}
    const rail=new T.Mesh(new T.CylinderGeometry(.075,.075,L-.2,10).rotateX(Math.PI/2),M(wood));rail.position.set(xx,1.78,0);rail.castShadow=true;g.add(rail);
    const r2=new T.Mesh(new T.CylinderGeometry(.05,.05,L-.2,8).rotateX(Math.PI/2),M(wood));r2.position.set(xx,1.3,0);g.add(r2)});
  /* rampes en planches aux deux bouts */
  [-1,1].forEach(e=>{const r=new T.Group();vBeauPlanks(T,M,r,3,2.4,0,wood,R,dark);r.rotation.x=e*Math.atan2(.95,2.2);r.position.set(0,.47,e*(7+1.1));g.add(r)});
  return vMerge(T,g).translateX(x).translateZ(c)}
function vBeauDock(T,M,R){const g=new T.Group(),wood='#b97a42',dark='#5e3c22';vBeauPlanks(T,M,g,2.4,6,.42,wood,R,dark);
  for(let j=0;j<4;j++)[-1.1,1.1].forEach(xx=>{const pl=new T.Mesh(new T.CylinderGeometry(.13,.15,1.5,10),M(dark));pl.position.set(xx,.05,-2.6+j*1.75);pl.castShadow=true;g.add(pl);
    const cap=new T.Mesh(new T.CylinderGeometry(.15,.13,.08,10),M('#7a5232'));cap.position.set(xx,.82,-2.6+j*1.75);g.add(cap)});
  [-1,1].forEach(e=>{const r=new T.Group();vBeauPlanks(T,M,r,2.4,1.2,0,wood,R,dark);r.rotation.x=e*Math.atan2(.5,1);r.position.set(0,.23,e*3.55);g.add(r)});return vMerge(T,g)}
function vBeauRiver(T,sc,P,R){
  const lite=matchMedia('(pointer:coarse)').matches||(navigator.hardwareConcurrency||8)<6,Rd=P.R||W3.pro.R;
  /* 1. lumière « cinéma » : tone mapping ACES, ciel doux avec nuages, brume assortie */
  
  const SUN=new T.Vector3(-.5,.42,-.58).normalize(),OFF=window.__BOFF||{};
  if(P.sky&&!OFF.sky)P.sky.material=new T.ShaderMaterial({side:T.BackSide,depthWrite:false,fog:false,uniforms:{uT:{value:0},sun:{value:SUN}},
    vertexShader:'varying vec3 vD;void main(){vD=normalize(position);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader:'uniform float uT;uniform vec3 sun;varying vec3 vD;float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}'+
    'float fb(vec2 p){float v=0.,a=.5;for(int i=0;i<5;i++){v+=a*n(p);p*=2.03;a*=.5;}return v;}void main(){float y=clamp(vD.y,0.,1.);vec3 c=mix(vec3(1.,.88,.78),vec3(.33,.6,.98),pow(y,.55));'+
    'float s=max(dot(vD,sun),0.);c+=vec3(1.,.85,.6)*(pow(s,8.)*.35+pow(s,64.)*.6)+vec3(1.,.97,.85)*smoothstep(.9985,.9995,s)*3.;'+
    'vec2 q=vD.xz/(vD.y+.18)*1.6+vec2(uT*.012,uT*.004);float cl=smoothstep(.52,.78,fb(q))*smoothstep(0.,.25,vD.y);c=mix(c,vec3(1.)+vec3(.06,.03,0.)*s,cl*.85);gl_FragColor=vec4(c,1.);'+GLSL_OUT+'}'});
  if(!OFF.sky)sc.fog=new T.Fog(new T.Color('#cfe4f7'),85,220);
  if(P.sun){P.sun.color.set('#fff0dc');P.sun.shadow.radius=4}
  
  /* 2. eau : profondeur, reflets du soleil, écume sur les rives, petites vagues */
  if(P.water&&!OFF.water&&!W3.beau)P.water.material=new T.ShaderMaterial({transparent:true,uniforms:{uT:{value:0},sun:{value:SUN}},
    vertexShader:'uniform float uT;varying vec2 vU;varying vec3 vW;void main(){vU=uv;vec3 p=position;p.y+=sin(p.x*.6+uT*1.3)*.03*sin(uv.y*3.14);vec4 w=modelMatrix*vec4(p,1.);vW=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}',
    fragmentShader:'uniform float uT;uniform vec3 sun;varying vec2 vU;varying vec3 vW;float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}'+
    'void main(){float e=min(vU.y,1.-vU.y)*2.;vec2 p=vW.xz*.7;float a=n(p+vec2(uT*.5,uT*.18)),b=n(p*1.9-vec2(uT*.35,-uT*.2));'+
    'vec3 N=normalize(vec3((a-.5)*.9+(b-.5)*.5,1.,(n(p.yx+uT*.4)-.5)*.9));vec3 V=normalize(cameraPosition-vW);float fr=pow(1.-max(dot(N,V),0.),3.);'+
    'vec3 deep=vec3(.02,.30,.62),shal=vec3(.12,.62,.80),c=mix(shal,deep,smoothstep(.0,.75,e));c=mix(c,vec3(.45,.72,.95),fr*.25);'+
    'vec3 H=normalize(sun+V);float sp=pow(max(dot(N,H),0.),180.);c+=vec3(1.,.95,.8)*sp*2.2;'+
    'float fo=smoothstep(.09,.0,e+(a-.5)*.06)*(.55+.45*sin(e*60.-uT*2.5+a*6.));c=mix(c,vec3(1.),clamp(fo,0.,1.)*.8);'+
    'float sk=step(.985,n(vW.xz*3.+uT*.8))*smoothstep(.2,.5,e);c+=vec3(.9)*sk;gl_FragColor=vec4(c,.94);'+GLSL_OUT+'}'});
  /* 3. herbe qui bouge au vent, fleurs, roseaux */
  const wind={value:0};P.beauWind=wind;
  const sway=(m,amp)=>{m.onBeforeCompile=s=>{s.uniforms.uW=wind;s.vertexShader='uniform float uW;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nvec4 wp0=instanceMatrix*vec4(0.,0.,0.,1.);float sw=sin(uW*1.7+wp0.x*.35+wp0.z*.25)*.6+sin(uW*2.9+wp0.x*.9)*.25;transformed.x+=sw*'+amp+'*position.y*position.y;transformed.z+=sw*'+amp+'*.5*position.y*position.y;')}};
  const ok=(x,z,m)=>!(W3.onPath&&W3.onPath(x,z,.2))&&Math.hypot(x,z)<ISL-2&&Math.abs(z-rivZ(x))>7.6+m&&!W3.P.some(p=>Math.hypot(p.x-x,p.z-z)<3.4)&&!(W3.TR||[]).some(t=>Math.hypot(t[0]-x,t[1]-z)<(t[2]||1)+.6);
  if(!OFF.grass){ /* touffe : 5 brins en éventail */
    const pos=[],col=[];for(let b=0;b<5;b++){const a=b/5*6.283+R(),hgt=.5+R()*.35,w=.055,dx=Math.cos(a)*.06,dz=Math.sin(a)*.06,tx=Math.cos(a)*.13,tz=Math.sin(a)*.13;
      pos.push(dx-w*Math.sin(a),0,dz+w*Math.cos(a), dx+w*Math.sin(a),0,dz-w*Math.cos(a), tx,hgt,tz);col.push(.12,.30,.07, .12,.30,.07, .36,.62,.18)}
    const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(pos,3));g.setAttribute('color',new T.Float32BufferAttribute(col,3));g.computeVertexNormals();
    const m=new T.MeshLambertMaterial({vertexColors:true,side:T.DoubleSide});sway(m,'.9');const N=W3.beau?(lite?1000:2400):(lite?2500:6000),im=new T.InstancedMesh(g,m,N),d=new T.Object3D();let k=0;
    for(let t=0;t<N*3&&k<N;t++){const x=(R()-.5)*2*ISL,z=(R()-.5)*2*ISL;if(!ok(x,z,0))continue;d.position.set(x,0,z);d.rotation.y=R()*6.28;const s=.7+R()*.9;d.scale.set(s,s*(.8+R()*.6),s);d.updateMatrix();im.setMatrixAt(k++,d.matrix)}
    im.count=k;im.receiveShadow=true;sc.add(im)}
  if(!OFF.grass&&!W3.beau){ /* fleurs : tige + corolle colorée */
    const FC=['#ff6b9a','#ffd43b','#ffffff','#b197fc','#ff922b'],N=lite?260:600;
    const head=new T.InstancedMesh(new T.SphereGeometry(.09,8,6),new T.MeshLambertMaterial({}),N),stem=new T.InstancedMesh(new T.CylinderGeometry(.012,.012,.32,4).translate(0,.16,0),new T.MeshLambertMaterial({color:'#3f8a2c'}),N);sway(stem.material,'.8');
    const d=new T.Object3D(),cc=new T.Color();let k=0;for(let t=0;t<N*4&&k<N;t++){const x=(R()-.5)*2*ISL,z=(R()-.5)*2*ISL;if(!ok(x,z,.5))continue;const s=.8+R()*.6;
      d.position.set(x,0,z);d.rotation.set(0,R()*6.28,0);d.scale.set(1,s,1);d.updateMatrix();stem.setMatrixAt(k,d.matrix);d.position.y=.32*s;d.scale.set(1,.7,1);d.updateMatrix();head.setMatrixAt(k,d.matrix);head.setColorAt(k,cc.set(FC[k%FC.length]));k++}
    head.count=stem.count=k;sc.add(stem,head)}
  if(!OFF.grass){ /* roseaux le long des rives */
    const N=W3.beau?1:(lite?70:140),reed=new T.InstancedMesh(new T.CylinderGeometry(.03,.045,1.3,5).translate(0,.65,0),new T.MeshLambertMaterial({color:'#8cc152'}),N),top=new T.InstancedMesh(new T.CapsuleGeometry(.07,.24,3,6),new T.MeshLambertMaterial({color:'#9c6a3c'}),N);sway(reed.material,'.35');
    const d=new T.Object3D();let k=0;for(let t=0;t<N*3&&k<N;t++){const x=(R()-.5)*180,s=R()<.5?-1:1,z=rivZ(x)+s*(5.4+R()*1.6);if(Math.hypot(x,z)>ISL-2||[-36,-6,18,48].some(b=>Math.abs(b-x)<2.5)||W3.P.some(p=>Math.hypot(p.x-x,p.z-z)<4))continue;
      const h=.7+R()*.6;d.position.set(x,0,z);d.rotation.set((R()-.5)*.15,0,(R()-.5)*.15);d.scale.set(1,h,1);d.updateMatrix();reed.setMatrixAt(k,d.matrix);d.position.y=1.25*h;d.scale.set(1,1,1);d.updateMatrix();top.setMatrixAt(k,d.matrix);k++}
    reed.count=top.count=k;sc.add(reed,top)}
  /* 4. vie : papillons, pollen, poussière sous les pieds de Bobo */
  const flies=[];{const wingG=new T.CircleGeometry(.16,10,0,Math.PI).rotateX(-Math.PI/2);const FC=['#ffd43b','#ff8787','#74c0fc','#b197fc','#ffffff'];
    for(let i=0;i<(lite?8:16);i++){const g=new T.Group(),m=new T.MeshBasicMaterial({color:FC[i%5],side:T.DoubleSide}),l=new T.Mesh(wingG,m),r=new T.Mesh(wingG,m);l.rotation.y=Math.PI/2;r.rotation.y=-Math.PI/2;g.add(l,r);
      const b=new T.Mesh(new T.CapsuleGeometry(.025,.12,2,4).rotateX(Math.PI/2),new T.MeshBasicMaterial({color:'#343a40'}));g.add(b);sc.add(g);flies.push({g,l,r,cx:(R()-.5)*120,cz:(R()-.5)*120,a:R()*6,sp:.3+R()*.4,rad:2+R()*4,ph:R()*6})}}
  const PN=lite?250:600,pg=new T.BufferGeometry(),pp=new Float32Array(PN*3);for(let i=0;i<PN;i++){pp[i*3]=(R()-.5)*140;pp[i*3+1]=.5+R()*6;pp[i*3+2]=(R()-.5)*140}pg.setAttribute('position',new T.BufferAttribute(pp,3));
  const pm=new T.PointsMaterial({color:'#fff6d0',size:.09,transparent:true,opacity:.75,depthWrite:false});const pts=new T.Points(pg,pm);if(!OFF.life)sc.add(pts);
  const dustT=w3ctex(64,64,(x,w,h)=>{const gr=x.createRadialGradient(32,32,2,32,32,30);gr.addColorStop(0,'rgba(255,255,255,.9)');gr.addColorStop(1,'rgba(255,255,255,0)');x.fillStyle=gr;x.fillRect(0,0,w,h)});
  const dust=[];for(let i=0;i<14;i++){const s=new T.Sprite(new T.SpriteMaterial({map:dustT,color:'#e8d9b8',transparent:true,opacity:0,depthWrite:false}));s.visible=false;sc.add(s);dust.push({s,l:0})}let dT=0,di=0;
  P.beau=(t,dt)=>{wind.value=t;if(P.sky&&P.sky.material.uniforms&&P.sky.material.uniforms.uT)P.sky.material.uniforms.uT.value=t;
    flies.forEach(f=>{f.a+=dt*f.sp;const x=f.cx+Math.cos(f.a)*f.rad+Math.sin(f.a*2.3)*1.2,z=f.cz+Math.sin(f.a*1.3)*f.rad,y=.8+Math.sin(f.a*3+f.ph)*.4+Math.sin(t*2+f.ph)*.15;
      f.g.rotation.y=Math.atan2(x-f.g.position.x,z-f.g.position.z);f.g.position.set(x,y,z);const w=Math.sin(t*18+f.ph)*1.1;f.l.rotation.z=w;f.r.rotation.z=-w});
    const a=pg.attributes.position;for(let i=0;i<PN;i++){let y=a.getY(i)+dt*.12;if(y>7)y=.4;a.setY(i,y);a.setX(i,a.getX(i)+Math.sin(t*.5+i)*dt*.15)}a.needsUpdate=true;
    if(W3.moving&&W3.onG){dT-=dt;if(dT<=0){dT=.11;const d=dust[di++%dust.length];d.l=1;d.s.visible=true;d.s.position.set(W3.pos[0]+(Math.random()-.5)*.3,W3.y+.12,W3.pos[1]+(Math.random()-.5)*.3);d.s.material.color.set(W3.y>.3?'#c9a77a':'#e8d9b8')}}
    dust.forEach(d=>{if(!d.s.visible)return;d.l-=dt*1.8;if(d.l<=0){d.s.visible=false;return}const k=1-d.l;d.s.scale.setScalar(.35+k*.7);d.s.position.y+=dt*.35;d.s.material.opacity=d.l*.55})};
}
