/* ---- VILLAGE « JOUET » (pilote rivière) : maisons en relief, berges, chemins, compositions, vie ---- */
function vRRect(T,w,h,r){const s=new T.Shape(),x=-w/2,y=-h/2;s.moveTo(x+r,y);s.lineTo(x+w-r,y);s.quadraticCurveTo(x+w,y,x+w,y+r);s.lineTo(x+w,y+h-r);s.quadraticCurveTo(x+w,y+h,x+w-r,y+h);s.lineTo(x+r,y+h);s.quadraticCurveTo(x,y+h,x,y+h-r);s.lineTo(x,y+r);s.quadraticCurveTo(x,y,x+r,y);return s}
function vRBox(T,w,h,d,r,bev){bev=bev==null?Math.min(.12,r):bev;const g=new T.ExtrudeGeometry(vRRect(T,w-2*bev,h-2*bev,Math.max(.01,r-bev)),{depth:d-2*bev,bevelEnabled:true,bevelThickness:bev,bevelSize:bev,bevelSegments:3,curveSegments:4});g.translate(0,0,-(d-2*bev)/2);return g}
function vArch(T,w,h){const s=new T.Shape(),r=w/2;s.moveTo(-r,0);s.lineTo(r,0);s.lineTo(r,h-r);s.absarc(0,h-r,r,0,Math.PI,false);s.lineTo(-r,0);return s}
let vToyTex=null;
function vToyTextures(T){if(vToyTex)return vToyTex;const R=rng(77);
  const tile=w3ctex(256,256,(x,w,h)=>{x.fillStyle='#ffffff';x.fillRect(0,0,w,h);const rh=32;for(let r=0;r<h/rh+1;r++){const off=(r%2)*16;for(let c=-1;c<w/32+1;c++){const cx=c*32+off+16,cy=r*rh;const g=x.createLinearGradient(0,cy,0,cy+rh);g.addColorStop(0,'#ffffff');g.addColorStop(1,'#c9c9c9');x.fillStyle=g;x.beginPath();x.moveTo(cx-16,cy);x.lineTo(cx-16,cy+rh*.55);x.quadraticCurveTo(cx-16,cy+rh,cx,cy+rh);x.quadraticCurveTo(cx+16,cy+rh,cx+16,cy+rh*.55);x.lineTo(cx+16,cy);x.fill();x.strokeStyle='rgba(0,0,0,.18)';x.lineWidth=2;x.stroke()}}});
  tile.wrapS=tile.wrapT=1000;
  const plank=w3ctex(128,256,(x,w,h)=>{x.fillStyle='#ffffff';x.fillRect(0,0,w,h);for(let i=0;i<4;i++){x.fillStyle=i%2?'#f1f1f1':'#e6e6e6';x.fillRect(i*32+2,0,28,h)}x.strokeStyle='rgba(0,0,0,.25)';x.lineWidth=3;for(let i=1;i<4;i++){x.beginPath();x.moveTo(i*32,0);x.lineTo(i*32,h);x.stroke()}x.fillStyle='rgba(0,0,0,.12)';for(let i=0;i<30;i++)x.fillRect(R()*w,R()*h,1,6+R()*14)});
  const sand=w3ctex(64,256,(x,w,h)=>{const g=x.createLinearGradient(0,0,0,h);g.addColorStop(0,'rgba(255,255,255,0)');g.addColorStop(.12,'rgba(255,255,255,1)');g.addColorStop(.88,'rgba(255,255,255,1)');g.addColorStop(1,'rgba(255,255,255,0)');x.fillStyle=g;x.fillRect(0,0,w,h);
    x.globalCompositeOperation='destination-out';for(let i=0;i<70;i++){const yy=R()<.5?R()*h*.16:h-R()*h*.16;x.beginPath();x.arc(R()*w,yy,3+R()*7,0,6.28);x.fill()}x.globalCompositeOperation='source-over';
    x.globalCompositeOperation='multiply';for(let i=0;i<400;i++){x.fillStyle=R()<.5?'#e6dccb':'#fffaf0';x.fillRect(R()*w,R()*h,2,2)}});sand.wrapS=1000;
  return vToyTex={tile,plank,sand}}
function vMergeList(T,list,mat){const P=[],N=[],C=[],U=[];list.forEach(o=>{o.updateMatrixWorld(true);let ge=o.geometry.index?o.geometry.toNonIndexed():o.geometry.clone();ge.applyMatrix4(o.matrixWorld);const pa=ge.attributes.position,na=ge.attributes.normal,ua=ge.attributes.uv,c=o.userData.col||new T.Color(1,1,1);
    for(let i=0;i<pa.count;i++){P.push(pa.getX(i),pa.getY(i),pa.getZ(i));N.push(na.getX(i),na.getY(i),na.getZ(i));C.push(c.r,c.g,c.b);U.push(ua?ua.getX(i):0,ua?ua.getY(i):0)}ge.dispose()});
  const bg=new T.BufferGeometry();bg.setAttribute('position',new T.Float32BufferAttribute(P,3));bg.setAttribute('normal',new T.Float32BufferAttribute(N,3));bg.setAttribute('color',new T.Float32BufferAttribute(C,3));bg.setAttribute('uv',new T.Float32BufferAttribute(U,2));
  const m=new T.Mesh(bg,mat);m.castShadow=m.receiveShadow=true;return m}
function vToyHouse(T,h,open){const TX=vToyTextures(T),R=rng(h.id.length*31+h.id.charCodeAt(0)),parts={c:[],roof:[],door:[],glass:[]};
  const add=(geo,col,x,y,z,k='c',rx=0,ry=0,rz=0)=>{const m=new T.Mesh(geo);m.position.set(x,y,z);m.rotation.set(rx,ry,rz);m.userData.col=new T.Color(col);parts[k].push(m);return m};
  const wall=new T.Color(h.wall).lerp(new T.Color('#fff4e0'),.35),trim='#fffaf2',wood='#8a5a35',woodL='#b07a4a',accent=h.c||'#4dabf7',roofC=new T.Color(h.roof).offsetHSL(0,.05,.02);
  add(vRBox(T,5.3,.42,4.7,.18),'#cdbfa8',0,.21,0);
  add(vRBox(T,5,3.2,4.4,.3),wall,0,1.95,0);
  const gs=new T.Shape();gs.moveTo(-2.5,0);gs.lineTo(2.5,0);gs.lineTo(0,1.75);gs.lineTo(-2.5,0);const gG=new T.ExtrudeGeometry(gs,{depth:4.2,bevelEnabled:false});gG.translate(0,0,-2.1);add(gG,wall,0,3.5,0);
  add(vRBox(T,5.1,.22,.2,.06),wood,0,3.52,2.26);
  [[-1.25,4.05,.61],[1.25,4.05,-.61]].forEach(([x,y,r])=>add(vRBox(T,.18,1.6,.16,.05),wood,x*.8,y,2.27,'c',0,0,r));add(vRBox(T,.18,1.5,.16,.05),wood,0,4.25,2.27);
  const ang=Math.atan2(1.75,2.5),sl=Math.hypot(2.5,1.75)+.55;
  [-1,1].forEach(s=>{const pan=add(new T.BoxGeometry(sl,.26,5.2),roofC,s*1.36,4.5,0,'roof',0,0,-s*ang);
      const uv=pan.geometry.attributes.uv;for(let i=0;i<uv.count;i++)uv.setXY(i,uv.getX(i)*sl/1.1,uv.getY(i)*5.2/1.1);
      add(new T.BoxGeometry(sl,.1,.16),roofC.clone().offsetHSL(0,0,-.12),s*1.36,4.38,2.62,'c',0,0,-s*ang);add(new T.BoxGeometry(sl,.1,.16),roofC.clone().offsetHSL(0,0,-.12),s*1.36,4.38,-2.62,'c',0,0,-s*ang)});
  add(new T.CylinderGeometry(.2,.2,5.3,12),roofC.clone().offsetHSL(0,0,-.08),0,5.42,0,'c',Math.PI/2);
  add(vRBox(T,.7,1.5,.7,.15),'#c97b5a',1.35,5.2,-1.1);add(vRBox(T,.9,.22,.9,.1),'#8f5a44',1.35,6,-1.1);
  const fr=new T.Shape();const ow=1.62,oh=2.45;fr.moveTo(-ow/2,0);fr.lineTo(ow/2,0);fr.lineTo(ow/2,oh-ow/2);fr.absarc(0,oh-ow/2,ow/2,0,Math.PI,false);fr.lineTo(-ow/2,0);fr.holes.push(vArch(T,1.22,2.25));
  add(new T.ExtrudeGeometry(fr,{depth:.2,bevelEnabled:true,bevelThickness:.04,bevelSize:.04,bevelSegments:2,curveSegments:10}),woodL,0,.42,2.2);
  const dg=new T.ExtrudeGeometry(vArch(T,1.22,2.25),{depth:.08,bevelEnabled:false,curveSegments:10});const uvd=dg.attributes.uv;for(let i=0;i<uvd.count;i++)uvd.setXY(i,(uvd.getX(i)+.61)/1.22,uvd.getY(i)/2.25);add(dg,'#9a5f36',0,.42,2.22,'door');
  add(new T.SphereGeometry(.09,10,8),'#ffd43b',.36,1.45,2.35);
  add(vRBox(T,1.9,.2,.9,.08),'#d9cdb8',0,.1,2.75);
  add(vRBox(T,2,.14,.8,.06),accent,0,2.95,2.55,'c',.25);
  const win=(x,y,z,ry)=>{const g=new T.Group();g.position.set(x,y,z);g.rotation.y=ry;
      const f=new T.Shape();f.copy(vRRect(T,1.2,1.2,.2));f.holes.push(vRRect(T,.9,.9,.12));const fm=new T.Mesh(new T.ExtrudeGeometry(f,{depth:.16,bevelEnabled:true,bevelThickness:.03,bevelSize:.03,bevelSegments:2,curveSegments:4}));fm.userData.col=new T.Color(trim);g.add(fm);
      const gl=new T.Mesh(new T.PlaneGeometry(.92,.92));gl.position.z=.04;g.add(gl);gl.userData.glass=1;
      [[.08,.9,0],[.9,.08,0]].forEach(([w,hh])=>{const b=new T.Mesh(new T.BoxGeometry(w,hh,.06));b.position.z=.1;b.userData.col=new T.Color(trim);g.add(b)});
      [-1,1].forEach(s=>{const v=new T.Mesh(vRBox(T,.42,1.2,.08,.08,.03));v.position.set(s*.86,0,.06);v.userData.col=new T.Color(accent).offsetHSL(0,-.05,-.05);g.add(v)});
      const sill=new T.Mesh(vRBox(T,1.4,.12,.32,.05,.03));sill.position.set(0,-.66,.14);sill.userData.col=new T.Color(trim);g.add(sill);
      const bx=new T.Mesh(vRBox(T,1.25,.3,.34,.08,.04));bx.position.set(0,-.88,.22);bx.userData.col=new T.Color(woodL);g.add(bx);
      for(let i=0;i<6;i++){const fl=new T.Mesh(new T.SphereGeometry(.1,8,6));fl.position.set(-.48+i*.19,-.66+R()*.06,.22+(i%2-.5)*.12);fl.userData.col=new T.Color(['#ff6b9a','#ffd43b','#ffffff','#ff922b','#cc5de8'][(i+h.id.length)%5]);g.add(fl);
        const lf=new T.Mesh(new T.SphereGeometry(.09,6,5));lf.scale.y=.6;lf.position.set(fl.position.x+.08,-.72,fl.position.z+.05);lf.userData.col=new T.Color('#51a447');g.add(lf)}
      g.updateMatrixWorld(true);g.children.forEach(o=>{const m=o.clone();m.geometry=o.geometry;m.applyMatrix4(g.matrix);m.userData=o.userData;(o.userData.glass?parts.glass:parts.c).push(m)})};
  win(-1.6,2.15,2.2,0);win(1.6,2.15,2.2,0);win(2.5,2.15,0,Math.PI/2);win(-2.5,2.15,0,-Math.PI/2);
  [-2.2,2.2].forEach(x=>[-1.9,1.9].forEach(z=>add(new T.CylinderGeometry(.16,.18,.5,10),'#6c4423',x,.05,z)));
  const g=new T.Group();
  const ZT=typeof vZoneTextures==='function'?vZoneTextures(T):null;
  const mc=vMergeList(T,parts.c,new T.MeshStandardMaterial(ZT?{vertexColors:true,roughness:.82,map:ZT.plaster,normalMap:ZT.plasterN,normalScale:new T.Vector2(.5,.5)}:{vertexColors:true,roughness:.78}));if(ZT)vBakeAO(mc,.32);g.add(mc);
  g.add(vMergeList(T,parts.roof,new T.MeshStandardMaterial(ZT?{vertexColors:true,map:TX.tile,normalMap:ZT.tileN,normalScale:new T.Vector2(1.1,1.1),roughness:.62}:{vertexColors:true,map:TX.tile,roughness:.7})));
  g.add(vMergeList(T,parts.door,new T.MeshStandardMaterial(ZT?{vertexColors:true,map:TX.plank,normalMap:ZT.woodN,normalScale:new T.Vector2(.8,.8),roughness:.75}:{vertexColors:true,map:TX.plank,roughness:.8})));
  const gm=vMergeList(T,parts.glass,new T.MeshStandardMaterial({color:'#bfe6ff',roughness:.15,metalness:.1,emissive:new T.Color(open?'#ffd27a':'#334455'),emissiveIntensity:open?.55:.15}));gm.castShadow=false;g.add(gm);
  return g}
function vToyRiver(T,sc,P,R){const TX=vToyTextures(T),lite=matchMedia('(pointer:coarse)').matches||(navigator.hardwareConcurrency||8)<6;W3.beau=1;W3.dist=8.4;W3.camH=.42;W3.camY=1.35;
  if(P.sun){P.sun.color.set('#fff0d6');P.sun.intensity=2.2}sc.children.forEach(o=>{if(o.isHemisphereLight){o.color.set('#fff3e6');o.groundColor.set('#7fae6a');o.intensity=1.05}});
  if(P.bankA){P.bankA.material=new T.MeshStandardMaterial({color:'#e3d2a8',map:TX.sand,transparent:true,alphaTest:.35,roughness:1})}
  if(P.bankB){P.bankB.material=new T.MeshStandardMaterial({color:'#cdb487',map:TX.sand,transparent:true,alphaTest:.35,roughness:1})}
  if(P.water)P.water.material=new T.ShaderMaterial({transparent:true,uniforms:{uT:{value:0}},
    vertexShader:'varying vec2 vU;varying vec3 vW;void main(){vU=uv;vec4 w=modelMatrix*vec4(position,1.);vW=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}',
    fragmentShader:'uniform float uT;varying vec2 vU;varying vec3 vW;float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}'+
    'void main(){float e=min(vU.y,1.-vU.y)*2.;float t=uT*.16;vec2 p=vW.xz*1.15;float a=n(p+vec2(t,t*.4)),b=n(p*2.1-vec2(t*.8,-t*.5));float r=a*.6+b*.4;'+
    'vec3 deep=vec3(.03,.42,.50),shal=vec3(.20,.72,.70);vec3 c=mix(shal,deep,smoothstep(.05,.8,e));'+
    'float rip=smoothstep(.585,.60,r)-smoothstep(.60,.625,r);c+=vec3(.04,.07,.07)*rip;'+
    'float fo=smoothstep(.06,.0,e)*(.5+.5*n(vW.xz*1.5+t));c=mix(c,vec3(.92,.98,.97),fo*.22);gl_FragColor=vec4(c,.95);'+GLSL_OUT+'}'});
  {const N=lite?160:320,geo=new T.IcosahedronGeometry(.32,1),im=new T.InstancedMesh(geo,new T.MeshStandardMaterial({roughness:.9}),N),d=new T.Object3D(),cc=new T.Color();let k=0;
    for(let t=0;t<N*3&&k<N;t++){const x=(R()-.5)*184,s=R()<.5?-1:1,off=5.05+R()*.9,z=rivZ(x)+s*off;if(Math.hypot(x,z)>ISL-2||[-36,-6,18,48].some(b=>Math.abs(b-x)<2.2)||W3.P.some(p=>Math.abs(p.x-x)<1.8&&Math.abs(p.z-z)<6))continue;
      d.position.set(x,.02,z);d.rotation.set(R()*3,R()*3,R()*3);const sc2=.45+R()*.8;d.scale.set(sc2*(1+R()*.5),sc2*.55,sc2);d.updateMatrix();im.setMatrixAt(k,d.matrix);im.setColorAt(k,cc.set(['#b9b2a6','#a39d92','#cfc6b6','#9aa39b'][k%4]));k++}
    im.count=k;im.castShadow=im.receiveShadow=true;sc.add(im)}
  sc.children.filter(o=>o.isMesh&&o.geometry&&o.geometry.type==='CircleGeometry'&&Math.abs(o.position.y-.08)<.001).forEach(o=>sc.remove(o));
  {const N=26,pad=new T.InstancedMesh(new T.CircleGeometry(.5,18,.35,5.6).rotateX(-Math.PI/2),new T.MeshStandardMaterial({color:'#4caf50',roughness:.6,side:T.DoubleSide}),N),d=new T.Object3D();let k=0;const fls=[];
    for(let t=0;t<N*4&&k<N;t++){const x=(R()-.5)*170,o=(R()-.5)*7,z=rivZ(x)+o;if([-36,-6,18,48].some(b=>Math.abs(b-x)<2.4)||W3.P.some(p=>Math.abs(p.x-x)<2&&Math.abs(p.z-z)<7))continue;
      d.position.set(x,.075,z);d.rotation.y=R()*6.28;const s=.7+R()*.6;d.scale.set(s,1,s);d.updateMatrix();pad.setMatrixAt(k,d.matrix);if(R()<.4)fls.push([x,z]);k++}
    pad.count=k;pad.receiveShadow=true;sc.add(pad);
    const pet=new T.InstancedMesh(new T.SphereGeometry(.12,8,6).scale(1,.6,2.2).translate(0,0,.12),new T.MeshStandardMaterial({color:'#ff9ec7',roughness:.5}),Math.max(1,fls.length*6));let j=0;fls.forEach(([x,z])=>{for(let i=0;i<6;i++){d.position.set(x+.1,.16,z);d.rotation.set(-.5,i/6*6.28,0);d.scale.set(1,1,1);d.updateMatrix();pet.setMatrixAt(j++,d.matrix)}});pet.count=j;sc.add(pet);
    const ctr=new T.InstancedMesh(new T.SphereGeometry(.07,8,6),new T.MeshStandardMaterial({color:'#ffd43b'}),Math.max(1,fls.length));fls.forEach(([x,z],i)=>{d.position.set(x+.1,.2,z);d.rotation.set(0,0,0);d.updateMatrix();ctr.setMatrixAt(i,d.matrix)});ctr.count=fls.length;sc.add(ctr)}
  const pathMat=new T.MeshStandardMaterial({color:'#e9d6ad',map:TX.sand,transparent:true,alphaTest:.35,roughness:1});
  [-1,1].forEach(s=>{const pos=[],uv=[],idx=[],seg=200;for(let i=0;i<=seg;i++){const x=-92+i*184/seg,c=rivZ(x)+s*10.0,w=1.15;pos.push(x,.035,c-w,x,.035,c+w);uv.push(i/3,0,i/3,1);if(i<seg){const a=i*2;idx.push(a,a+1,a+2,a+1,a+3,a+2)}}
    const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(pos,3));g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));g.setIndex(idx);g.computeVertexNormals();const m=new T.Mesh(g,pathMat);m.receiveShadow=true;m.renderOrder=1;sc.add(m)});
  W3.P.forEach(p=>{const s=Math.sign(p.hz-rivZ(p.hx)),z1=rivZ(p.hx)+s*10.0,z2=p.hz-s*2.6,L=Math.abs(z2-z1)+.6,m=new T.Mesh(new T.PlaneGeometry(1.7,L).rotateX(-Math.PI/2),pathMat);m.position.set(p.hx,.037,(z1+z2)/2);m.receiveShadow=true;sc.add(m)});
  const onPath=(x,z,m=0)=>Math.abs(Math.abs(z-rivZ(x))-10.0)<1.4+m||W3.P.some(p=>Math.abs(x-p.hx)<1.2+m&&Math.abs(z-(p.hz+p.z)/2)<5.5);
  W3.onPath=onPath;
  if(W3.DEC)for(let i=W3.DEC.length-1;i>=0;i--){const d=W3.DEC[i];if(onPath(d.x,d.z,.4)||Math.abs(d.z-rivZ(d.x))<7.6)W3.DEC.splice(i,1)}
  /* personnages : jamais sur l'entrée d'un pont ni sur la promenade */
  if(W3.npcPos)W3.npcPos.forEach(q=>{for(let k=0;k<8&&([-36,-6,18,48].some(b=>Math.abs(b-q[0])<2.6&&Math.abs(q[1]-rivZ(q[0]))<11)||onPath(q[0],q[1],.3));k++){q[0]+=2.2;q[1]=rivZ(q[0])+Math.sign(q[1]-rivZ(q[0])||1)*Math.max(13.2,Math.abs(q[1]-rivZ(q[0])))}});
  const comps=[];W3.P.forEach(p=>{const s=Math.sign(p.hz-rivZ(p.hx));[-1,1].forEach(side=>{const x=p.hx+side*3.9,z=p.hz-s*1.0;comps.push([x,z,side*s])})});
  comps.forEach(([x,z])=>W3.TR.push([x,z,.7]));
  if(W3.DEC){const RR=rng(17);for(let i=W3.DEC.length-1;i>=0;i--){if(/Grass|Fern|Clover|Plant/.test(W3.DEC[i].m)&&RR()<.65)W3.DEC.splice(i,1)}}
  P.toyComps=comps;
  vToyHouseCol();
  const blobT=w3ctex(64,64,(x,w,h)=>{const g=x.createRadialGradient(32,32,4,32,32,31);g.addColorStop(0,'rgba(30,40,20,.55)');g.addColorStop(1,'rgba(30,40,20,0)');x.fillStyle=g;x.fillRect(0,0,w,h)});
  const blob=new T.Mesh(new T.PlaneGeometry(1.5,1.5).rotateX(-Math.PI/2),new T.MeshBasicMaterial({map:blobT,transparent:true,depthWrite:false}));blob.renderOrder=2;sc.add(blob);P.toyBlob=blob;
  if(typeof vZoneSetup==='function')try{vZoneSetup(T,sc,P)}catch(e){console.warn('zone',e)}
  if(typeof vZoneMassifs==='function')try{vZoneMassifs(T,sc,P,R)}catch(e){console.warn('massifs',e)}
  if(typeof vZoneDecor==='function')try{vZoneDecor(T,sc,P,R)}catch(e){console.warn('decor',e)}
}
/* collision des maisons : plusieurs petits cercles qui suivent la façade au lieu d'un grand cercle (Bobo peut s'approcher de la porte) */
function vToyHouseCol(){W3.P.forEach(p=>{const i=W3.TR.findIndex(t=>Math.hypot(t[0]-p.hx,t[1]-p.hz)<.2&&t[2]>2.5);if(i<0)return;W3.TR.splice(i,1);[-1.55,0,1.55].forEach(x=>[-1,1].forEach(z=>W3.TR.push([p.hx+x,p.hz+z,1.25])))})}
function vToyAssets(T,sc,P,R){vToyHouseCol();const put=(n,x,z,h,ry)=>P.getModel(n).then(gl=>{if(!W3||W3.pro!==P)return null;const o=(gl.scene||gl).clone(true);w3fit(T,o,h);const g=new T.Group();g.add(o);g.position.set(x,0,z);g.rotation.y=ry||0;w3shadow(g);sc.add(g);return {g,gl,o}}).catch(()=>null);
  if(typeof vZoneDecor!=='function')(P.toyComps||[]).forEach(([x,z,sd],i)=>{put('Bush_Common_Flowers',x,z,1.1,R()*6);put(['Flower_3_Group','Flower_4_Group'][i%2],x+sd*.9,z+.6,.55,R()*6);put('Rock_Medium_'+(1+i%3),x-sd*.7,z-.5,.45,R()*6)});
  if(typeof vZoneMassifAssets==='function'&&typeof vZoneDecor!=='function')vZoneMassifAssets(T,sc,P,R,put);
  P.toyPets=[];const spots=[[-30,'pet_bunny'],[6,'pet_chick'],[30,'pet_bunny'],[-14,'pet_chick'],[20,'pet_cat']];
  spots.forEach(([x0,n],i)=>{const s=i%2?-1:1,z0=rivZ(x0)+s*13.5;put(n,x0,z0,.55,R()*6).then(r=>{if(!r)return;const mx=new T.AnimationMixer(r.o),cl=r.gl.animations||[],A={};['idle','walk'].forEach(k=>{const c=cl.find(a=>a.name===k);if(c)A[k]=mx.clipAction(c)});if(A.idle)A.idle.play();
    P.toyPets.push({g:r.g,mx,A,cur:'idle',home:[x0,z0],tg:null,wait:1+R()*3,s})})});
  const wind=P.beauWind||{value:0},done=new Set();setTimeout(()=>sc.traverse(o=>{const m=o.material;if(!o.isMesh||!m||done.has(m)||!/leaf|leaves|flower|grass|fern|bush|plant|clover/i.test(m.name||''))return;done.add(m);
    m.onBeforeCompile=sh=>{sh.uniforms.uW=wind;sh.vertexShader='uniform float uW;\n'+sh.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nvec4 wq=modelMatrix*vec4(position,1.);float ss=sin(uW*1.3+wq.x*.3+wq.z*.2)*.5+sin(uW*2.1+wq.z*.5)*.2;transformed.x+=ss*.06*max(position.y,0.);transformed.z+=ss*.03*max(position.y,0.);')};m.needsUpdate=true}),2500);
}
function vToyTick(P,t,dt){
  if(typeof vZoneTick==='function')vZoneTick(P);
  if(typeof vZoneSwim==='function')vZoneSwim(P,t,dt);
  try{vRiverFloat(P,t)}catch(e){console.warn('float',e)}
  if(P.toyBlob){const g=W3.onG?W3.y:(w3ground?w3ground():0),hh=Math.max(0,W3.y-g);P.toyBlob.position.set(W3.pos[0],g+.04,W3.pos[1]);const s=1/(1+hh*.6);P.toyBlob.scale.set(s,1,s);P.toyBlob.material.opacity=.9*s}
  const M=P.model;if(M&&M.holder){if(!M.bodyB){M.holder.traverse(o=>{if(o.isBone&&o.name==='body')M.bodyB=o});M.bodyB=M.bodyB||-1}
    if(M.bodyB&&M.bodyB!==-1){const k=W3.moving?.008:.022,b=Math.sin(t*2.3);M.bodyB.scale.set(1-b*k*.4,1+b*k,1-b*k*.4)}}
  W3.P.forEach((p,i)=>{if(p.ring&&p.ring.o&&p.u){const s=1+Math.sin(t*2+i)*.025;p.ring.o.scale.setScalar(s)}});
  /* personnages du village : animation de repos (branchée dès qu'ils sont chargés) */
  if(t>(P.toyNpcT||0)){P.toyNpcT=t+2;(P.sx&&P.sx.npcs||[]).forEach(np=>{if(np.mxTried||!np.n||!P.getModel)return;np.mxTried=1;P.getModel(np.n).then(gl=>{const o=np.g.children[0],c=(gl.animations||[]).find(a=>a.name==='idle');if(o&&c){const mx=new P.T.AnimationMixer(o);mx.clipAction(c).play();mx.update(Math.random()*2);(P.toyMix=P.toyMix||[]).push(mx)}}).catch(()=>{})})}
  (P.toyMix||[]).forEach(m=>m.update(dt));
  (P.toyPets||[]).forEach(a=>{a.mx.update(dt);const g=a.g;if(a.tg){const dx=a.tg[0]-g.position.x,dz=a.tg[1]-g.position.z,d=Math.hypot(dx,dz);if(d<.15){a.tg=null;a.wait=2+Math.random()*4}else{const sp=.7*dt;g.position.x+=dx/d*sp;g.position.z+=dz/d*sp;g.rotation.y=Math.atan2(dx,dz)}}
    else{a.wait-=dt;if(a.wait<=0){for(let k=0;k<6;k++){const x=a.home[0]+(Math.random()-.5)*10,z=a.home[1]+(Math.random()-.5)*6;if(Math.abs(z-rivZ(x))>8.5&&!W3.TR.some(t=>Math.hypot(t[0]-x,t[1]-z)<(t[2]||1)+.4)&&Math.hypot(x-W3.pos[0],z-W3.pos[1])>1.5){a.tg=[x,z];break}}}}
    const w=a.tg?'walk':'idle';if(w!==a.cur&&a.A[w]){a.A[a.cur]&&a.A[a.cur].fadeOut(.25);a.A[w].reset().fadeIn(.25).play();a.cur=w}})}
