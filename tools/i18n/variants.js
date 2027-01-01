/* ---- 2026.12.28c : choix qui testent vraiment la notion (couleur, quantité, taille, position) ---- */
const V_NUM={one:1,two:2,three:3,four:4,five:5,six:6},V_COLS=['red','blue','yellow','green','pink','orange','purple','brown','black','white'];
const vGraph=e=>{try{return [...new Intl.Segmenter('en',{granularity:'grapheme'}).segment(e)].map(x=>x.segment)}catch(_){return Array.from(e)}};
function illNoun(s){const w=String(s).toLowerCase().replace(/[^a-z\- ]/g,' ').split(/\s+/).filter(Boolean);for(let i=w.length-1;i>=0;i--){const n=ILLS[w[i]]?w[i]:ILLA[w[i]];if(n)return n}return null}
function illSVG(n,c){return `<svg class="ill" viewBox="0 0 100 100" aria-hidden="true" style="width:1em;height:1em;vertical-align:middle;overflow:visible">${ILLS[n](ILLC[c])}</svg>`}
/* taille : le même objet grand ou petit, à côté d'une fleur qui garde toujours la même taille */
const V_SIZE={big:1.25,small:.42,tall:1,short:1};
function sizeHTML(e,w){const tall=w==='tall'||w==='short',sc=tall?1:V_SIZE[w];
  return `<span class="szsc" role="img" aria-label="${esc(w)}"><span class="szo" style="font-size:${sc}em;${tall?`display:inline-block;transform:scaleY(${w==='tall'?1.35:.55});transform-origin:bottom`:''}">${esc(e)}</span><span class="szr">🌼</span></span>`}
function sizeParse(v){const m=String(v.s).match(/\b(big|small|tall|short)\b/i);if(!m)return null;const g=vGraph(v.e||'');if(g.length!==1)return null;return{w:m[1].toLowerCase(),e:g[0]}}
function qtyParse(v){const g=vGraph(v.e||'');if(g.length<1||g.some(x=>x!==g[0]))return null;const w=String(v.s).toLowerCase().match(/[a-z]+/g)||[];const n=w.map(x=>V_NUM[x]).find(Boolean)||g.length;if(n!==g.length)return null;return{n,e:g[0]}}
function vVariants(v){if(!v||!v.s)return null;const k=String(v.k||'').toLowerCase();
  if(['in','on','under','behind','next'].includes(k)){const alt=prepVariants(v);return alt&&alt.length?{main:v,alt}:null}
  if(ILLC[k]){const n=illNoun(v.s)||(/^(it|this) is \w+\.$/i.test(v.s)?'balloon':null);if(!n||!ILLS[n])return null;
    const alt=V_COLS.filter(c=>c!==k&&!(k==='grey'&&c==='gray')).sort(()=>Math.random()-.5).slice(0,3).map(c=>({s:v.s,e:v.e,_html:illSVG(n,c)}));return{main:{...v,_html:illSVG(n,k)},alt}}
  const q=qtyParse(v),ws=String(v.s).toLowerCase().match(/[a-z]+/g)||[],hasN=ws.some(x=>V_NUM[x]),pair=(v.o||[]).some(o=>o===k+'s'||o+'s'===k),thr=/^there (is|are)\b/i.test(v.s)&&(k==='is'||k==='are');
  if(q&&(V_NUM[k]||(pair&&(hasN||q.n>1))||thr)){const cand=[1,2,3,4,5,6].filter(x=>x!==q.n).sort((a,b)=>Math.abs(a-q.n)-Math.abs(b-q.n)).slice(0,3);
    return{main:{...v,_html:esc(q.e.repeat(q.n))},alt:cand.map(n=>({s:v.s,e:v.e,_html:esc(q.e.repeat(n))}))}}
  const z=sizeParse(v);if(z&&V_SIZE[k]!==undefined){const opp={big:'small',small:'big',tall:'short',short:'tall'}[k];return{main:{...v,_html:sizeHTML(z.e,k)},alt:[{s:v.s,e:v.e,_html:sizeHTML(z.e,opp)}]}}
  return null}
