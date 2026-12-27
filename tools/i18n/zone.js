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
  if(P.sun){P.sun.color.set('#ffe6c4');P.sun.intensity=2.6;const c=P.sun.shadow.camera;c.left=-18;c.right=18;c.top=18;c.bottom=-18;c.updateProjectionMatrix();P.sun.shadow.bias=-.0004;P.sun.shadow.normalBias=.03}
  sc.children.forEach(o=>{if(o.isHemisphereLight){o.color.set('#e8f2ff');o.groundColor.set('#8fbf6e');o.intensity=.95}});
  const rim=new T.DirectionalLight('#fff4e2',1.1);sc.add(rim,rim.target);P.zoneRim=rim;
  const fill=new T.DirectionalLight('#cfe3ff',.35);fill.position.set(30,25,40);sc.add(fill)}
function vZoneTick(P){if(P.zoneRim&&P.cam){const r=P.zoneRim,cx=P.cam.position.x,cz=P.cam.position.z,bx=W3.pos[0],bz=W3.pos[1],dx=bx-cx,dz=bz-cz,d=Math.hypot(dx,dz)||1;r.position.set(bx+dx/d*12,7,bz+dz/d*12);r.target.position.set(bx,1,bz)}
  if(P.model&&!P.model.zoneMat)vZoneBobo(P)}
