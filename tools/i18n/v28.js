/* ---- 2026.12.28a : trous visibles, phrase complète après validation, mots prononcés seulement avec une vraie voix ---- */
function vFill(v){return esc(vBlank(v.s,v.k)).replace('___','<span class="gapok">'+esc(v.k)+'</span>')}
function sayGap(s){const p=say(String(s).replace('___','hmm'),'en-US',String(s).replace('___','_____'));try{if(!say.quiet)bub.innerHTML=esc(String(s)).replace('___','<span class="bgap" aria-label="blank"></span>')}catch(e){}return p}
function vReveal(t,v){try{if(t==='pick'){const e=$('#sent');if(e)e.innerHTML=vFill(v);$$('#ch .ch').forEach(b=>{if(b.textContent.trim()===v.k)b.classList.add('ok')})}
  else if(t==='build'){const e=$('#built');if(e){e.classList.remove('no');e.innerHTML=vWords(v.s).map(w=>`<span class="vslot on">${esc(w)}</span>`).join('')}}}catch(e){}}
/* sur Android, un mot isolé n'est dit que s'il a une voix préparée (sinon la voix robot couperait l'exercice) */
function vSayWord(w){if(VX&&!(window.__EL&&__EL.key)){const c=[w,w.toLowerCase(),w.charAt(0).toUpperCase()+w.slice(1)].find(x=>VX[x]);if(c)return say(c);try{bub.textContent=w}catch(e){}return Promise.resolve()}return say(w)}
/* notifications : petites, dans une zone libre (jamais sur Bobo, sa bulle, l'exercice ou les commandes) */
function vToastPlace(){const ts=$$('.toast').filter(t=>!t.classList.contains('out'));if(!ts.length)return;
  ts.forEach(t=>t.classList.add('mini'));
  const W=innerWidth,H=innerHeight,prot=[],ex=document.body.classList.contains('endv'),w3=document.documentElement.classList.contains('w3mode');
  const add=e=>{if(!e||e.closest&&e.closest('.toast'))return;const r=e.getBoundingClientRect();if(r.width&&r.height&&r.bottom>0&&r.right>0&&r.left<W&&r.top<H)prot.push([r.left-4,r.top-4,r.right+4,r.bottom+4])};
  add($('#bobo'));add($('#bubble'));add($('header'));if(ex||!w3)add(panel);
  $$('button,a.btn,input,select,.pill,[role=button],.joy,#joy,.w3hud,.hud').forEach(e=>{if(e.offsetParent!==null||getComputedStyle(e).position==='fixed')add(e)});
  if(w3)prot.push([W*.32,H*.3,W*.68,H*.86]);
  const free=(x,y,w,h)=>x>=4&&y>=4&&x+w<=W-4&&y+h<=H-4&&!prot.some(r=>x<r[2]&&x+w>r[0]&&y<r[3]&&y+h>r[1]);
  const find=(w,h)=>{for(let y=H-4-h;y>=4;y-=6)for(let x=4;x+w<=W-4;x+=6)if(free(x,y,w,h))return[x,y];return null};
  [...ts].reverse().forEach((t,k)=>{const S=(p,v)=>t.style.setProperty(p,v,'important');t.classList.remove('ico');S('max-width','260px');S('width','auto');
    const w=Math.min(260,t.offsetWidth||200),h=40;let pos=find(w,h);if(!pos){t.classList.add('ico');pos=find(40,40)}
    if(!pos||k>=3){(vToastPlace.q=vToastPlace.q||[]).push(t.innerHTML);t.remove();return}S('left',pos[0]+'px');S('top',pos[1]+'px');S('right','auto');S('bottom','auto');prot.push([pos[0]-3,pos[1]-3,pos[0]+(t.classList.contains('ico')?40:w)+3,pos[1]+h+3])})}
try{addEventListener('resize',()=>vToastPlace())}catch(e){}
/* une notification sans place libre attend l'écran suivant (rien n'est perdu) */
try{new MutationObserver(()=>setTimeout(()=>{try{vToastPlace()}catch(e){}setTimeout(()=>{try{vToastPlace()}catch(e){}},450);const q=vToastPlace.q;if(!q||!q.length||document.body.classList.contains('endv'))return;if(vToastPlace.busy)return;vToastPlace.q=[];q.slice(0,3).forEach((h,i)=>setTimeout(()=>toast(h),300+i*700))},50)).observe(panel,{childList:true})}catch(e){}
