/* ---- ZONE PILOTE 2026.12.27c : formes douces, matériaux et lumière (maison, arbre, Bobo) ---- */
function vNoise2(){const p=new Uint8Array(512),R=rng(5);for(let i=0;i<256;i++)p[i]=i;for(let i=255;i>0;i--){const j=Math.floor(R()*(i+1));[p[i],p[j]]=[p[j],p[i]]}for(let i=0;i<256;i++)p[i+256]=p[i];
  const g=(h,x,y,z)=>{const u=h&15,a=u<8?x:y,b=u<4?y:u===12||u===14?x:z;return((u&1)?-a:a)+((u&2)?-b:b)},f=t=>t*t*t*(t*(t*6-15)+10),L=(a,b,t)=>a+t*(b-a);
  return(x,y,z)=>{const X=Math.floor(x)&255,Y=Math.floor(y)&255,Z=Math.floor(z)&255;x-=Math.floor(x);y-=Math.floor(y);z-=Math.floor(z);const u=f(x),v=f(y),w=f(z),A=p[X]+Y,AA=p[A]+Z,AB=p[A+1]+Z,B=p[X+1]+Y,BA=p[B]+Z,BB=p[B+1]+Z;
    return L(L(L(g(p[AA],x,y,z),g(p[BA],x-1,y,z),u),L(g(p[AB],x,y-1,z),g(p[BB],x-1,y-1,z),u),v),L(L(g(p[AA+1],x,y,z-1),g(p[BA+1],x-1,y,z-1),u),L(g(p[AB+1],x,y-1,z-1),g(p[BB+1],x-1,y-1,z-1),u),v),w)}}
/* carte de relief (normal map) calculée à partir d'une image en niveaux de gris */
function vNormalTex(T,src,str){const w=src.width,h=src.height,sx=src.getContext('2d').getImageData(0,0,w,h).data,c=document.createElement('canvas');c.width=w;c.height=h;const x=c.getContext('2d'),o=x.createImageData(w,h),H=(i,j)=>sx[(((j+h)%h)*w+((i+w)%w))*4]/255;
  for(let j=0;j<h;j++)for(let i=0;i<w;i++){const dx=(H(i+1,j)-H(i-1,j))*str,dy=(H(i,j+1)-H(i,j-1))*str,l=Math.hypot(dx,dy,1),k=(j*w+i)*4;o.data[k]=(-dx/l*.5+.5)*255;o.data[k+1]=(dy/l*.5+.5)*255;o.data[k+2]=(1/l*.5+.5)*255;o.data[k+3]=255}
  x.putImageData(o,0,0);const t=new T.CanvasTexture(c);t.wrapS=t.wrapT=T.RepeatWrapping;return t}
let vZoneTex=null;
function vZoneTextures(T){if(vZoneTex)return vZoneTex;const R=rng(91),mk=(w,h,fn)=>{const c=document.createElement('canvas');c.width=w;c.height=h;fn(c.getContext('2d'),w,h);return c};
  /* enduit : légères irrégularités */
  const plH=mk(256,256,(x,w,h)=>{x.fillStyle='#808080';x.fillRect(0,0,w,h);for(let i=0;i<900;i++){const r=2+R()*9,v=110+R()*40|0;x.fillStyle=`rgba(${v},${v},${v},.18)`;x.beginPath();x.arc(R()*w,R()*h,r,0,6.28);x.fill()}});
  const plC=mk(256,256,(x,w,h)=>{x.fillStyle='#ffffff';x.fillRect(0,0,w,h);for(let i=0;i<500;i++){x.fillStyle=R()<.5?'rgba(235,225,210,.35)':'rgba(255,255,255,.4)';x.beginPath();x.arc(R()*w,R()*h,3+R()*12,0,6.28);x.fill()}});
  /* tuiles arrondies : hauteur = bombé de chaque tuile */
  const tiH=mk(256,256,(x,w,h)=>{x.fillStyle='#000';x.fillRect(0,0,w,h);const rh=32;for(let r=0;r<h/rh+1;r++){const off=(r%2)*16;for(let c=-1;c<w/32+1;c++){const cx=c*32+off+16,cy=r*rh,g=x.createRadialGradient(cx,cy+rh*.55,2,cx,cy+rh*.4,20);g.addColorStop(0,'#fff');g.addColorStop(1,'#333');x.fillStyle=g;x.beginPath();x.moveTo(cx-15,cy);x.lineTo(cx-15,cy+rh*.55);x.quadraticCurveTo(cx-15,cy+rh,cx,cy+rh);x.quadraticCurveTo(cx+15,cy+rh,cx+15,cy+rh*.55);x.lineTo(cx+15,cy);x.fill()}}});
  /* bois : veinage */
  const woH=mk(128,256,(x,w,h)=>{x.fillStyle='#808080';x.fillRect(0,0,w,h);for(let i=0;i<4;i++){x.fillStyle='#202020';x.fillRect(i*32,0,3,h)}for(let i=0;i<60;i++){x.strokeStyle=`rgba(${R()<.5?60:200},${R()<.5?60:200},${R()<.5?60:200},.25)`;x.lineWidth=1;x.beginPath();const xx=R()*w;x.moveTo(xx,0);x.bezierCurveTo(xx+R()*6-3,h*.3,xx+R()*6-3,h*.7,xx+R()*4-2,h);x.stroke()}});
  const t=c=>{const k=new T.CanvasTexture(c);k.wrapS=k.wrapT=T.RepeatWrapping;k.colorSpace=T.SRGBColorSpace;k.anisotropy=4;return k};
  return vZoneTex={plaster:t(plC),plasterN:vNormalTex(T,plH,1.6),tileN:vNormalTex(T,tiH,3.2),woodN:vNormalTex(T,woH,2.2)}}
/* occlusion ambiante « cuite » dans les couleurs : bas des murs et contact au sol plus sombres */
function vBakeAO(mesh,k){const g=mesh.geometry,p=g.attributes.position,c=g.attributes.color;if(!c)return;for(let i=0;i<p.count;i++){const y=p.getY(i),a=(1-k)+k*Math.min(1,Math.max(0,(y-.05)/1.3));c.setXYZ(i,c.getX(i)*a,c.getY(i)*a,c.getZ(i)*a)}c.needsUpdate=true}
/* arbre « nuage » : tronc courbé avec racines, feuillage en boules douces bosselées, couleurs en dégradé + ombre interne */
function vToyTree(T,R,s){s=s||1;const N=vNoise2(),pos=[],nor=[],col=[],add=(geo,colorFn)=>{const g=geo.index?geo.toNonIndexed():geo;const p=g.attributes.position,n=g.attributes.normal;for(let i=0;i<p.count;i++){pos.push(p.getX(i),p.getY(i),p.getZ(i));nor.push(n.getX(i),n.getY(i),n.getZ(i));const c=colorFn(p.getX(i),p.getY(i),p.getZ(i));col.push(c.r,c.g,c.b)}};
  const trunkC=new T.Color('#8a5a3a'),trunkD=new T.Color('#5e3b25'),tr=new T.CylinderGeometry(.17,.3,2.2,14,8);tr.translate(0,1.1,0);{const p=tr.attributes.position;for(let i=0;i<p.count;i++){const y=p.getY(i);p.setX(i,p.getX(i)+Math.sin(y*1.4)*.09);p.setZ(i,p.getZ(i)+Math.sin(y*.9+1)*.05)}tr.computeVertexNormals()}
  add(tr,(x,y)=>trunkD.clone().lerp(trunkC,Math.min(1,y/1.6)));
  for(let k=0;k<4;k++){const a=k/4*6.28+R(),r=new T.ConeGeometry(.12,.7,8);r.rotateZ(Math.PI/2.4);r.rotateY(a);r.translate(Math.cos(a)*.28,.1,-Math.sin(a)*.28);add(r,()=>trunkD)}
  const blobs=[[0,2.75,0,1.05],[.75,2.45,.2,.75],[-.7,2.5,-.15,.78],[.15,2.4,.75,.72],[-.2,2.45,-.72,.7],[.35,3.35,-.1,.68],[-.35,3.25,.3,.62],[.6,2.95,-.55,.55],[-.55,3,.6,.55]];
  const top=new T.Color('#a8e36e'),mid=new T.Color('#5fb547'),bot=new T.Color('#2f7a3c');
  blobs.forEach(([bx,by,bz,br])=>{const g=new T.SphereGeometry(br,18,14),p=g.attributes.position;for(let i=0;i<p.count;i++){const x=p.getX(i),y=p.getY(i),z=p.getZ(i),d=1+N(x*1.6+bx*3,y*1.6+by,z*1.6+bz*3)*.16+N(x*4,y*4,z*4)*.05;p.setXYZ(i,x*d+bx,y*d+by,z*d+bz)}g.computeVertexNormals();
    add(g,(x,y,z)=>{const t=Math.min(1,Math.max(0,(y-2)/1.7)),c=bot.clone().lerp(mid,Math.min(1,t*1.6)).lerp(top,Math.max(0,t-.45)*1.6),inner=Math.hypot(x,(y-2.8)*1.2,z),ao=Math.min(1,.55+inner*.32);return c.multiplyScalar(ao)})});
  const bg=new T.BufferGeometry();bg.setAttribute('position',new T.Float32BufferAttribute(pos,3));bg.setAttribute('normal',new T.Float32BufferAttribute(nor,3));bg.setAttribute('color',new T.Float32BufferAttribute(col,3));
  const m=new T.MeshStandardMaterial({vertexColors:true,roughness:.92});
  const wind=(W3.pro&&W3.pro.beauWind)||{value:0};m.onBeforeCompile=sh=>{sh.uniforms.uW=wind;sh.vertexShader='uniform float uW;\n'+sh.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nvec4 wq=modelMatrix*vec4(0.,0.,0.,1.);float hh=max(position.y-1.6,0.);float ss=sin(uW*1.1+wq.x*.2+wq.z*.15)*.6+sin(uW*1.9+wq.z*.4)*.25;transformed.x+=ss*.035*hh*hh;transformed.z+=ss*.02*hh*hh;')};
  const mesh=new T.Mesh(bg,m);mesh.castShadow=mesh.receiveShadow=true;mesh.scale.setScalar(s*.95);const g=new T.Group();g.add(mesh);return g}
/* Bobo : matière « peluche » (sheen) + lumière de contour qui suit la caméra */
function vZoneBobo(P){const M=P.model,T=P.T;if(!M||M.zoneMat||!M.holder)return;M.zoneMat=1;M.holder.traverse(o=>{if(!o.isMesh||!o.material)return;const old=o.material;
  const m=new T.MeshPhysicalMaterial({map:old.map,roughness:.72,metalness:0,sheen:1,sheenRoughness:.55,sheenColor:new T.Color('#ffe7cf'),side:old.side});if(m.map){m.map.anisotropy=8;m.map.needsUpdate=true}o.material=m})}
function vZoneSetup(T,sc,P){const R=P.R||W3.pro.R;
  R.toneMapping=T.ACESFilmicToneMapping;R.toneMappingExposure=.72;
  if(P.sun){P.sun.color.set('#ffe6c4');P.sun.intensity=1.85;const c=P.sun.shadow.camera;c.left=-18;c.right=18;c.top=18;c.bottom=-18;c.updateProjectionMatrix();P.sun.shadow.bias=-.0004;P.sun.shadow.normalBias=.03}
  sc.children.forEach(o=>{if(o.isHemisphereLight){o.color.set('#e8f2ff');o.groundColor.set('#9cc77c');o.intensity=1.15}});
  const rim=new T.DirectionalLight('#fff4e2',1.1);sc.add(rim,rim.target);P.zoneRim=rim;
  const fill=new T.DirectionalLight('#cfe3ff',.35);fill.position.set(30,25,40);sc.add(fill);
  /* lumière douce dans le même axe que le soleil, sans ombre : les ombres restent lisibles mais ne sont plus noires */
  const soft=new T.DirectionalLight('#fff1dc',.8);sc.add(soft,soft.target);P.zoneSoft=soft;
  try{vZoneGround(T,sc)}catch(e){console.warn('sol',e)}try{vZoneBanks(T,sc,P)}catch(e){console.warn('berges',e)}}
function vZoneTick(P){if(P.zoneSoft&&P.sun){P.zoneSoft.position.copy(P.sun.position);P.zoneSoft.target.position.copy(P.sun.target.position)}if(P.zoneRim&&P.cam){const r=P.zoneRim,cx=P.cam.position.x,cz=P.cam.position.z,bx=W3.pos[0],bz=W3.pos[1],dx=bx-cx,dz=bz-cz,d=Math.hypot(dx,dz)||1;r.position.set(bx+dx/d*12,7,bz+dz/d*12);r.target.position.set(bx,1,bz)}
  if(P.model&&!P.model.zoneMat)vZoneBobo(P)}
/* ---- 2026.12.27d : ombres adoucies, sol moins moucheté, berges arrondies, massifs ---- */
function vZoneGround(T,sc){const R=rng(33),c=document.createElement('canvas');c.width=c.height=512;const x=c.getContext('2d');x.fillStyle='#8fd16c';x.fillRect(0,0,512,512);
  for(let i=0;i<70;i++){const r=40+R()*90,X=R()*512,Y=R()*512,g=x.createRadialGradient(X,Y,0,X,Y,r),col=R()<.5?'120,190,90':'165,220,120';g.addColorStop(0,`rgba(${col},.22)`);g.addColorStop(1,`rgba(${col},0)`);x.fillStyle=g;x.fillRect(X-r,Y-r,2*r,2*r)}
  for(let i=0;i<1400;i++){x.fillStyle=R()<.5?'rgba(95,160,70,.10)':'rgba(190,235,150,.10)';x.fillRect(R()*512,R()*512,1+R()*2,2+R()*3)}
  const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.wrapS=t.wrapT=T.RepeatWrapping;t.repeat.set(9,9);t.anisotropy=4;
  sc.children.forEach(o=>{if(o.isMesh&&o.geometry&&o.geometry.type==='CylinderGeometry'&&o.geometry.parameters&&o.geometry.parameters.radiusTop>40&&o.material&&o.material.map){o.material.map=t;o.material.needsUpdate=true}})}
function vZoneBanks(T,sc,P){if(P.bankA)P.bankA.visible=false;if(P.bankB)P.bankB.visible=false;const N=vNoise2();
  const prof=[[4.85,.0,'#a99568'],[5.25,.05,'#bba67a'],[5.7,.095,'#d9c597'],[6.3,.105,'#e4d2a4'],[6.95,.08,'#e6d6ac'],[7.45,.045,'#cbd49a'],[7.95,.02,'#9fd078']].map(([o,y,c])=>[o,y,new T.Color(c)]);
  [-1,1].forEach(s=>{const pos=[],col=[],idx=[],seg=230,K=prof.length;for(let i=0;i<=seg;i++){const x=-95+i*190/seg,cz=rivZ(x),j=N(x*.18,s*3,.5)*.35,dz=Math.cos(x/15)*7/15,nl=1/Math.hypot(1,dz);
      prof.forEach(([o,y,c],k)=>{const oo=o+(k>0&&k<K-1?j:0)+(k===K-1?j*1.4:0);pos.push(x-s*dz*nl*oo*0,y,cz+s*oo*nl);const v=1+N(x*.6,k,s)*.06;col.push(c.r*v,c.g*v,c.b*v)});
      if(i<seg)for(let k=0;k<K-1;k++){const a=i*K+k,b=a+K;if(s<0)idx.push(a,b,a+1,a+1,b,b+1);else idx.push(a,a+1,b,a+1,b+1,b)}}
    const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(pos,3));g.setAttribute('color',new T.Float32BufferAttribute(col,3));g.setIndex(idx);g.computeVertexNormals();
    const m=new T.Mesh(g,new T.MeshStandardMaterial({vertexColors:true,roughness:1}));m.receiveShadow=true;sc.add(m)})}
function vZoneMassifs(T,sc,P,R){const out=[],br=[-36,-6,18,48];
  for(let side=-1;side<=1;side+=2)for(let x=-84;x<=84;x+=11){const xx=x+(R()-.5)*5,off=13.2+R()*2.2,z=rivZ(xx)+side*off;
    if(Math.hypot(xx,z)>ISL-4||br.some(b=>Math.abs(b-xx)<3.5)||W3.P.some(p=>Math.abs(p.hx-xx)<6&&Math.abs(p.hz-z)<6.5)||(W3.onPath&&W3.onPath(xx,z,1.2))||W3.TR.some(t=>Math.hypot(t[0]-xx,t[1]-z)<(t[2]||1)+1.4)||(W3.npcPos||[]).some(q=>Math.hypot(q[0]-xx,q[1]-z)<3))continue;
    out.push([xx,z,R()*6.28])}
  const soil=new T.MeshStandardMaterial({color:'#7c9a52',roughness:1}),hd=new T.Object3D(),FC=['#ff7aa8','#ffd43b','#ffffff','#b197fc','#ff922b'],heads=new T.InstancedMesh(new T.SphereGeometry(.11,8,6),new T.MeshStandardMaterial({roughness:.6}),out.length*10),cc=new T.Color();let k=0;
  out.forEach(([x,z,a],i)=>{const m=new T.Mesh(new T.SphereGeometry(1.35,20,10,0,6.283,0,1.2),soil);m.scale.set(1,.16,.8);m.rotation.y=a;m.position.set(x,-.03,z);m.receiveShadow=true;sc.add(m);W3.TR.push([x,z,.75]);
    for(let j=0;j<10;j++){const r=.45+R()*.6,an=R()*6.28;hd.position.set(x+Math.cos(an)*r,.32+R()*.12,z+Math.sin(an)*r*.8);hd.updateMatrix();heads.setMatrixAt(k,hd.matrix);heads.setColorAt(k,cc.set(FC[(i+j)%FC.length]));k++}});
  heads.count=k;sc.add(heads);P.zoneMassifs=out}
function vZoneMassifAssets(T,sc,P,R,put){(P.zoneMassifs||[]).forEach(([x,z,a],i)=>{put('Bush_Common_Flowers',x,z,1.15,a);put(['Flower_3_Group','Flower_4_Group'][i%2],x+Math.cos(a)*.95,z+Math.sin(a)*.7,.6,a);put(['Flower_4_Group','Flower_3_Group'][i%2],x-Math.cos(a)*.9,z-Math.sin(a)*.6,.55,a+1);if(i%2)put('Rock_Medium_'+(1+i%3),x+Math.sin(a)*.9,z-Math.cos(a)*.7,.4,a)})}
/* ---- 2026.12.27e : cohérence cartoon (arbres, buissons, fleurs, pierres), groupes de berge, cadeaux, eau, Bobo dans l'eau ---- */
function vSwayMat(T,amp,h0){const m=new T.MeshStandardMaterial({vertexColors:true,roughness:.9});const wind=(W3.pro&&W3.pro.beauWind)||{value:0};
  m.onBeforeCompile=sh=>{sh.uniforms.uW=wind;sh.vertexShader='uniform float uW;\n'+sh.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\n#ifdef USE_INSTANCING\nvec4 wq=instanceMatrix*vec4(0.,0.,0.,1.);\n#else\nvec4 wq=modelMatrix*vec4(0.,0.,0.,1.);\n#endif\nfloat hh=max(position.y-'+h0.toFixed(2)+',0.);float ss=sin(uW*1.1+wq.x*.2+wq.z*.15)*.6+sin(uW*1.9+wq.z*.4)*.25;transformed.x+=ss*'+amp.toFixed(3)+'*hh*hh;transformed.z+=ss*'+(amp*.6).toFixed(3)+'*hh*hh;')};return m}
function vGeoMerge(T,parts){const pos=[],nor=[],col=[];parts.forEach(([g,cf])=>{const q=g.index?g.toNonIndexed():g,p=q.attributes.position,n=q.attributes.normal;for(let i=0;i<p.count;i++){pos.push(p.getX(i),p.getY(i),p.getZ(i));nor.push(n.getX(i),n.getY(i),n.getZ(i));const c=cf(p.getX(i),p.getY(i),p.getZ(i));col.push(c.r,c.g,c.b)}});
  const bg=new T.BufferGeometry();bg.setAttribute('position',new T.Float32BufferAttribute(pos,3));bg.setAttribute('normal',new T.Float32BufferAttribute(nor,3));bg.setAttribute('color',new T.Float32BufferAttribute(col,3));return bg}
function vLumpy(T,N,r,ws,hs,x0,y0,z0,amp,seed){const g=new T.SphereGeometry(r,ws,hs),p=g.attributes.position;for(let i=0;i<p.count;i++){const x=p.getX(i),y=p.getY(i),z=p.getZ(i),d=1+N(x*1.7+seed,y*1.7,z*1.7)*amp;p.setXYZ(i,x*d+x0,y*d+y0,z*d+z0)}g.computeVertexNormals();return g}
let vCartoonG=null;
function vCartoonGeos(T){if(vCartoonG)return vCartoonG;const N=vNoise2(),R=rng(57),C=c=>new T.Color(c);
  const trunk=(h,r0,r1)=>{const t=new T.CylinderGeometry(r0,r1,h,8,4);t.translate(0,h/2,0);const p=t.attributes.position;for(let i=0;i<p.count;i++){const y=p.getY(i);p.setX(i,p.getX(i)+Math.sin(y*1.4)*.07)}t.computeVertexNormals();return [t,(x,y)=>C('#5e3b25').lerp(C('#8a5a3a'),Math.min(1,y/1.5))]};
  const leaf=(bot,mid,top,y0,y1,cx,cy,cz)=>(x,y,z)=>{const t=Math.min(1,Math.max(0,(y-y0)/(y1-y0))),c=C(bot).lerp(C(mid),Math.min(1,t*1.6)).lerp(C(top),Math.max(0,t-.45)*1.6),ao=Math.min(1,.6+Math.hypot(x-cx,(y-cy)*1.2,z-cz)*.3);return c.multiplyScalar(ao)};
  /* arbre rond */
  const rb=[[0,2.75,0,1.05],[.75,2.45,.2,.75],[-.7,2.5,-.15,.78],[.15,2.4,.75,.72],[-.2,2.45,-.72,.7],[.35,3.35,-.1,.68],[-.35,3.25,.3,.62]];
  const round=vGeoMerge(T,[trunk(2.2,.16,.28),...rb.map(([x,y,z,r],i)=>[vLumpy(T,N,r,11,8,x,y,z,.14,i*3),leaf('#3f8f3f','#69c24f','#b2e877',2,3.7,0,2.8,0)])]);
  /* arbre haut (cônes arrondis empilés) */
  const tb=[[0,1.9,0,1.0],[0,2.85,0,.8],[0,3.65,0,.58],[0,4.25,0,.36]];
  const tall=vGeoMerge(T,[trunk(1.6,.13,.22),...tb.map(([x,y,z,r],i)=>{const g=vLumpy(T,N,r,11,8,0,0,0,.1,i*5+1);g.scale(1,.85,1);g.translate(x,y,z);return [g,leaf('#2f7f45','#4fae55','#9fdc74',1.3,4.6,0,2.6,0)]})]);
  /* buisson doux, avec ou sans fleurs */
  const bb=[[0,.42,0,.5],[.45,.32,.1,.38],[-.42,.33,-.05,.4],[.1,.3,.42,.34],[-.1,.32,-.4,.35]];
  const bushParts=()=>bb.map(([x,y,z,r],i)=>[vLumpy(T,N,r,9,6,x,y,z,.12,i*7),leaf('#3b8f40','#5cb84c','#9edf6f',0,.95,0,.35,0)]);
  const bush=vGeoMerge(T,bushParts());
  const FC=['#ff7aa8','#ffd43b','#ffffff','#c9a3ff','#ff9f43'],fl=[];for(let i=0;i<9;i++){const a=i/9*6.28+R(),rr=.3+R()*.25,y=.55+R()*.25,g=new T.SphereGeometry(.085,6,4);g.translate(Math.cos(a)*rr,y,Math.sin(a)*rr);const c=C(FC[i%5]);fl.push([g,()=>c])}
  const bushF=vGeoMerge(T,[...bushParts(),...fl]);
  /* petit massif de fleurs (feuilles basses + corolles) */
  const fp=[];for(let i=0;i<3;i++){fp.push([vLumpy(T,N,.22,8,5,(i-1)*.26,.12,(i%2)*.14,.1,i*11),()=>C('#56b04a')])}for(let i=0;i<8;i++){const a=i/8*6.28,rr=.12+R()*.28,g=new T.SphereGeometry(.09,6,4);g.translate(Math.cos(a)*rr,.3+R()*.1,Math.sin(a)*rr*.7);const c=C(FC[(i+2)%5]);fp.push([g,()=>c])}
  const flowers=vGeoMerge(T,fp);
  const stone=new T.SphereGeometry(.5,14,9);stone.scale(1.2,.55,.9);
  return vCartoonG={round,tall,bush,bushF,flowers,stone}}
function vZoneDecor(T,sc,P,R){const G=vCartoonGeos(T),L={round:[],tall:[],bush:[],bushF:[],flowers:[],stone:[]};
  if(W3.DEC)for(let i=W3.DEC.length-1;i>=0;i--){const d=W3.DEC[i];let k=null,s=1;
    if(/CommonTree_1/.test(d.m)){k='round';s=d.h/4.1}else if(/CommonTree|Pine|Twisted/.test(d.m)){k=R()<.5?'tall':'round';s=d.h/(k==='tall'?4.6:4.1)}
    else if(/Bush/.test(d.m)){k='bushF';s=d.h/.95}else if(/Flower/.test(d.m)){k='flowers';s=d.h/.45}else if(/Rock/.test(d.m)){k='stone';s=d.h/.5}
    if(k){L[k].push([d.x,d.z,s,d.ry||0]);W3.DEC.splice(i,1)}}
  /* groupes autour des maisons (coins avant) */
  (P.toyComps||[]).forEach(([x,z,sd],i)=>{L.bushF.push([x,z,1.15,R()*6]);L.flowers.push([x+sd*.95,z+.55,1.1,R()*6]);L.stone.push([x-sd*.75,z-.45,.65,R()*6])});
  /* massifs le long des promenades */
  (P.zoneMassifs||[]).forEach(([x,z,a],i)=>{L.bushF.push([x,z,1.2,a]);L.flowers.push([x+Math.cos(a)*.95,z+Math.sin(a)*.7,1.2,a]);L.flowers.push([x-Math.cos(a)*.9,z-Math.sin(a)*.6,1,a+1]);if(i%2)L.stone.push([x+Math.sin(a)*.9,z-Math.cos(a)*.7,.6,a])});
  /* petits groupes sur les berges : roseaux + buisson + pierres (jamais aux ponts ni aux quais) */
  const reeds=[],br=[-36,-6,18,48];for(let s=-1;s<=1;s+=2)for(let x=-86;x<=86;x+=13){const xx=x+(R()-.5)*6,z=rivZ(xx)+s*(6.7+R()*.5);
    if(Math.hypot(xx,z)>ISL-3||br.some(b=>Math.abs(b-xx)<4)||W3.P.some(p=>Math.abs(p.x-xx)<3.2&&Math.sign(p.z-rivZ(p.x))===s))continue;
    L.bush.push([xx,z+s*.3,.7,R()*6]);L.stone.push([xx+.8,z-s*.2,.45,R()*6]);L.stone.push([xx-.7,z+s*.1,.32,R()*6]);for(let j=0;j<6;j++)reeds.push([xx+(R()-.5)*1.6,z-s*(.3+R()*.5),.7+R()*.6])}
  const d=new T.Object3D(),mk=(geo,arr,mat,shadow=true)=>{if(!arr.length)return;const im=new T.InstancedMesh(geo,mat,arr.length);arr.forEach(([x,z,s,ry],i)=>{d.position.set(x,0,z);d.rotation.set(0,ry,0);d.scale.setScalar(s);d.updateMatrix();im.setMatrixAt(i,d.matrix)});im.castShadow=shadow;im.receiveShadow=true;sc.add(im);return im};
  const treeM=vSwayMat(T,.03,1.6),bushM=vSwayMat(T,.05,.2);
  mk(G.round,L.round,treeM);mk(G.tall,L.tall,treeM);mk(G.bush,L.bush,bushM);mk(G.bushF,L.bushF,bushM);mk(G.flowers,L.flowers,bushM,false);
  if(L.stone.length){const im=new T.InstancedMesh(G.stone,new T.MeshStandardMaterial({roughness:.85}),L.stone.length),cc=new T.Color();L.stone.forEach(([x,z,s,ry],i)=>{d.position.set(x,-.05,z);d.rotation.set(0,ry,0);d.scale.setScalar(s);d.updateMatrix();im.setMatrixAt(i,d.matrix);im.setColorAt(i,cc.set(['#c9c2b4','#b4ada0','#d8d0c0'][i%3]))});im.castShadow=im.receiveShadow=true;sc.add(im)}
  if(reeds.length){const rm=new T.InstancedMesh(new T.CylinderGeometry(.035,.05,1.3,6).translate(0,.65,0),vSwayMat(T,.12,0),reeds.length),tm=new T.InstancedMesh(new T.CapsuleGeometry(.07,.24,3,8),new T.MeshStandardMaterial({color:'#a8733f',roughness:.8}),reeds.length);
    const g=rm.geometry,cl=[];for(let i=0;i<g.attributes.position.count;i++){const y=g.attributes.position.getY(i);const c=new T.Color('#5f9f3a').lerp(new T.Color('#a6d65e'),y/1.3);cl.push(c.r,c.g,c.b)}g.setAttribute('color',new T.Float32BufferAttribute(cl,3));
    reeds.forEach(([x,z,h],i)=>{d.position.set(x,0,z);d.rotation.set((Math.random()-.5)*.12,0,(Math.random()-.5)*.12);d.scale.set(1,h,1);d.updateMatrix();rm.setMatrixAt(i,d.matrix);d.position.y=1.25*h;d.scale.set(1,1,1);d.updateMatrix();tm.setMatrixAt(i,d.matrix)});sc.add(rm,tm)}
  P.zoneDecorN=Object.fromEntries(Object.entries(L).map(([k,v])=>[k,v.length]));P.zoneDecorN.reeds=reeds.length}
/* cadeaux : halo doux au sol + petites étincelles au lieu de la grande colonne */
let vGiftTex=null;
function vGiftFxBuild(T,g,c){if(!vGiftTex){const mk=(fn)=>{const cv=document.createElement('canvas');cv.width=cv.height=64;fn(cv.getContext('2d'));const t=new T.CanvasTexture(cv);t.colorSpace=T.SRGBColorSpace;return t};
    vGiftTex={halo:mk(x=>{const gr=x.createRadialGradient(32,32,6,32,32,31);gr.addColorStop(0,'rgba(255,226,110,1)');gr.addColorStop(.5,'rgba(255,196,60,.55)');gr.addColorStop(1,'rgba(255,196,60,0)');x.fillStyle=gr;x.fillRect(0,0,64,64)}),
      star:mk(x=>{x.translate(32,32);x.fillStyle='#fff6c8';for(let i=0;i<4;i++){x.rotate(Math.PI/2);x.beginPath();x.moveTo(0,-30);x.quadraticCurveTo(4,-4,30,0);x.quadraticCurveTo(4,4,0,30);x.quadraticCurveTo(-4,4,-30,0);x.quadraticCurveTo(-4,-4,0,-30);x.fill()}})}}
  const halo=new T.Mesh(new T.PlaneGeometry(3.9,3.9).rotateX(-Math.PI/2),new T.MeshBasicMaterial({map:vGiftTex.halo,transparent:true,depthWrite:false,blending:T.AdditiveBlending,fog:false}));halo.position.y=.04;halo.renderOrder=3;g.add(halo);
  const sp=[];for(let i=0;i<6;i++){const s=new T.Sprite(new T.SpriteMaterial({map:vGiftTex.star,color:'#ffe680',transparent:true,depthWrite:false,blending:T.AdditiveBlending,fog:false}));s.scale.setScalar(.28);g.add(s);sp.push({s,a:i/6*6.28,o:i/6})}
  c.halo=halo;c.spk=sp}
function vGiftFx(c,t){if(c.halo){const k=.5+.5*Math.sin(t*2.2+c.x);c.halo.material.opacity=.55+k*.35;c.halo.scale.setScalar(1+k*.08)}
  (c.spk||[]).forEach(p=>{const u=(t*.35+p.o)%1,a=p.a+t*.9;p.s.position.set(Math.cos(a)*(.75+u*.25),.35+u*1.9,Math.sin(a)*(.75+u*.25));p.s.material.opacity=Math.sin(u*Math.PI);p.s.scale.setScalar(.22+.2*Math.sin(u*Math.PI))})}
/* Bobo dans l'eau : il s'enfonce (nage), cercles dans l'eau, éclaboussures à l'entrée, remonte en douceur sur la berge */
function vZoneSwim(P,t,dt){const M=P.model;if(!M||!M.bob)return;const T=P.T,off=Math.abs(W3.pos[1]-rivZ(W3.pos[0])),g=(typeof w3ground==='function')?w3ground():0,inW=off<4.95&&g<.02;
  const want=inW?Math.max(0,.62-W3.y*1.1):0;M.sink=(M.sink||0)+(want-(M.sink||0))*Math.min(1,dt*7);M.bob.position.y=-M.sink;W3.swim=inW&&W3.y<.3;
  if(P.toyBlob)P.toyBlob.visible=!inW;
  if(!P.swimFx){const rings=[];for(let i=0;i<7;i++){const r=new T.Mesh(new T.RingGeometry(.32,.42,28).rotateX(-Math.PI/2),new T.MeshBasicMaterial({color:'#ffffff',transparent:true,opacity:0,depthWrite:false}));r.visible=false;P.sc.add(r);rings.push({r,l:0})}
    const drops=[];for(let i=0;i<14;i++){const s=new T.Mesh(new T.SphereGeometry(.07,6,5),new T.MeshBasicMaterial({color:'#e6fbff',transparent:true}));s.visible=false;P.sc.add(s);drops.push({s,v:[0,0,0],l:0})}P.swimFx={rings,drops,ri:0,rt:0,was:false}}
  const F=P.swimFx;
  if(inW&&!F.was&&M.sink<.25){F.drops.forEach(d=>{const a=Math.random()*6.28,sp=1+Math.random()*1.5;d.v=[Math.cos(a)*sp,2.2+Math.random()*1.6,Math.sin(a)*sp];d.l=1;d.s.visible=true;d.s.position.set(W3.pos[0],.15,W3.pos[1])})}
  F.was=inW;
  if(inW&&W3.y<.3){F.rt-=dt;if(F.rt<=0){F.rt=W3.moving?.32:.9;const r=F.rings[F.ri++%F.rings.length];r.l=1;r.r.visible=true;r.r.position.set(W3.pos[0],.085,W3.pos[1])}}
  F.rings.forEach(r=>{if(!r.r.visible)return;r.l-=dt*.9;if(r.l<=0){r.r.visible=false;return}const k=1-r.l;r.r.scale.setScalar(1+k*2.6);r.r.material.opacity=r.l*.55});
  F.drops.forEach(d=>{if(!d.s.visible)return;d.l-=dt*1.4;d.v[1]-=9*dt;d.s.position.x+=d.v[0]*dt;d.s.position.y+=d.v[1]*dt;d.s.position.z+=d.v[2]*dt;if(d.l<=0||d.s.position.y<.05)d.s.visible=false;d.s.material.opacity=Math.max(0,d.l)})}
