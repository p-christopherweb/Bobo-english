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
