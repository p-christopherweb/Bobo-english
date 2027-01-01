/* ---- 2026.12.28c : tous les mondes : ombres adoucies, Bobo identique partout, caméra qui ne rentre plus dans les murs ---- */
function vSoftTick(P){if(!P||!P.sun||P.zoneSoft)return;if(!P.vsoft){const T=P.T;if(!T)return;const l=new T.DirectionalLight('#fff1dc',W3SPACE?.4:.55);P.sc.add(l,l.target);P.vsoft=l}
  P.vsoft.position.copy(P.sun.position);P.vsoft.target.position.copy(P.sun.target.position);if(P.model&&!P.model.zoneMat&&typeof vZoneBobo==='function')try{vZoneBobo(P)}catch(e){P.model.zoneMat=1}}
function vCamClip(Tg,want){const TR=W3.TR||[];const hit=(x,z)=>TR.some(r=>(r[2]||0)>=1.1&&Math.hypot(x-r[0],z-r[1])<r[2]+.35);
  if(!hit(want[0],want[2]))return want;for(let t=.95;t>=.3;t-=.05){const x=Tg[0]+(want[0]-Tg[0])*t,z=Tg[2]+(want[2]-Tg[2])*t;if(!hit(x,z))return[x,Tg[1]+(want[1]-Tg[1])*Math.max(t,.6),z]}return want}
