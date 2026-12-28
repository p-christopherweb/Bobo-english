/* ---- 2026.12.28a : voiliers posés sur l'eau (coque à moitié immergée) et poisson qui nage dans la rivière ---- */
const V_BR=[-36,-6,18,48],V_WY=.06,V_HALF=5.2;
function vRiverSegs(){const s=[],e=[-90,...V_BR,90];for(let i=0;i<e.length-1;i++){let a=e[i]+3.6,b=e[i+1]-3.6;while(b>a&&Math.hypot(b,rivZ(b))>ISL-5)b-=1;while(b>a&&Math.hypot(a,rivZ(a))>ISL-5)a+=1;if(b-a>8)s.push([a,b])}return s}
/* les pontons avancent dans l'eau : on s'écarte vers le milieu en passant devant */
function vLaneAt(x,lane,tg){let L=lane;(W3.P||[]).forEach(p=>{const sd=Math.sign(p.hz-rivZ(p.hx));if(sd!==Math.sign(lane))return;const d=Math.abs(x-p.x),k=d>=3.4?0:d<=1.8?1:(3.4-d)/1.6,kk=k*k*(3-2*k);L=L+(Math.sign(lane)*Math.min(Math.abs(lane),tg)-L)*kk});return L}
function vRiverFloat(P,t){
  if(!P.floatBoats){const T=P.T,boats=[];const isSail=o=>o.isMesh&&o.geometry&&o.geometry.type==='ConeGeometry'&&o.geometry.parameters.radialSegments===3;
    /* voiliers du décor des maisons (posés sur la pelouse) : coque dans l'axe x */
    P.sc.traverse(o=>{if(isSail(o)&&Math.abs(o.scale.z-.1)<.01&&o.parent&&o.parent.parent)boats.push({g:o.parent,ax:'x',sink:.4})});
    /* voiliers qui descendaient toute la rivière (passaient sous les ponts et sur les pontons) : coque dans l'axe z */
    (P.pmov||[]).slice().forEach(m=>{let sail=null;m.g.traverse(o=>{if(isSail(o)&&Math.abs(o.scale.x-.1)<.01)sail=o});if(sail){P.pmov.splice(P.pmov.indexOf(m),1);boats.push({g:m.g,ax:'z',sink:.16})}});
    const segs=vRiverSegs().sort((a,b)=>Math.abs((a[0]+a[1])/2+4)-Math.abs((b[0]+b[1])/2+4)),slots=[];
    segs.forEach((sg,i)=>slots.push([sg,(i%2?-1:1)*1.6]));segs.slice(1).forEach((sg,i)=>slots.push([sg,((i+1)%2?1:-1)*1.9]));
    P.floatBoats=boats.slice(0,slots.length).map((B,i)=>{const g=B.g,p=g.position;const k=W3.TR.findIndex(r=>Math.abs(r[0]-p.x)<.01&&Math.abs(r[1]-p.z)<.01);if(k>=0)W3.TR.splice(k,1);
      if(g.parent!==P.sc){g.parent.remove(g);P.sc.add(g)}g.rotation.set(0,0,0);g.traverse(m=>{if(m.isMesh){m.castShadow=true;m.receiveShadow=true}});
      const [sg,lane]=slots[i],tr=[0,0,1.05],second=i>=segs.length,half=(sg[1]-sg[0])/2;W3.TR.push(tr);
      return{g,ax:B.ax,sink:B.sink,a:second?sg[0]+half*.15:sg[0]+1.2,b:second?sg[1]-half*.15:sg[1]-1.2,lane,ph:i*2.1+(second?Math.PI:0),sp:.045+.012*(i%3),tr}});
    boats.slice(slots.length).forEach(B=>{B.g.visible=false});
    P.floatSegs=segs}
  P.floatBoats.forEach(B=>{const m=(B.a+B.b)/2,A=(B.b-B.a)/2,u=t*B.sp+B.ph,x=m+A*Math.sin(u),dx=Math.cos(u)*A*B.sp||1e-4,z=rivZ(x)+vLaneAt(x,B.lane,1.05),dz=dx*(7/15)*Math.cos(x/15);
    B.g.position.set(x,V_WY-B.sink+Math.sin(t*1.6+B.ph)*.035,z);B.g.rotation.set(Math.sin(t*1.1+B.ph)*.03,B.ax==='z'?Math.atan2(dx,dz):Math.atan2(-dz,dx),Math.sin(t*1.3+B.ph)*.045);B.tr[0]=x;B.tr[1]=z});
  if(!P.floatFish){const np=(P.sx&&P.sx.npcs||[]).find(n=>n.n==='pet_fish'&&n.g&&n.g.children.length);if(np){const T=P.T;
      const k=W3.TR.findIndex(r=>Math.abs(r[0]-np.x)<.01&&Math.abs(r[1]-np.z)<.01);let tr=[np.x,np.z,.6];if(k>=0)tr=W3.TR[k];else W3.TR.push(tr);
      np.g.updateMatrixWorld(true);let body=null;np.g.traverse(m=>{if(m.isMesh&&(!body||m.name==='body'))body=m});const bw=new T.Vector3();if(body)body.getWorldPosition(bw);const off=body?bw.y-np.g.position.y:.4;
      const side=Math.sign(np.z-rivZ(np.x))||-1,segs=P.floatSegs||vRiverSegs(),sg=segs.reduce((b,s)=>Math.abs((s[0]+s[1])/2-np.x)<Math.abs((b[0]+b[1])/2-np.x)?s:b,segs[0]);
      Object.assign(np,{swim:1,tr,fa:sg[0]+.8,fb:sg[1]-.8,lane:side*3.1,fy:V_WY-.04-off,ph:1.3});P.floatFish=np}}
}
function vFishTick(n,t){if(!n.swim)return;const m=(n.fa+n.fb)/2,A=(n.fb-n.fa)/2,u=t*.11+n.ph,x=m+A*Math.sin(u),dx=Math.cos(u)||1e-4,w=Math.sin(t*2.2)*.35,z=rivZ(x)+vLaneAt(x,n.lane,1.25)+w*Math.min(1,Math.abs(vLaneAt(x,n.lane,1.25))/3.1),dz=dx*(7/15)*Math.cos(x/15)+Math.cos(t*2.2)*.35*2.2/(A*.11);
  n.x=x;n.z=z;n.g.position.set(x,n.fy+Math.sin(t*3)*.03,z);n.g.rotation.set(0,Math.atan2(dx,dz),Math.sin(t*6)*.06);if(n.tr){n.tr[0]=x;n.tr[1]=z}}
