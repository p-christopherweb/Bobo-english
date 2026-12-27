"""2026.12.27b — applique le « village jouet » (pilote rivière) sur un index.html déjà construit (2026.12.27).
usage : python3 apply_toy.py index.html sortie.html"""
import sys,os
H=os.path.dirname(os.path.abspath(__file__))
src,out=sys.argv[1:3]
s=open(src,encoding='utf-8').read()
def rep(a,b,n=1):
    global s
    c=s.count(a)
    assert c==n,(c,a[:90])
    s=s.replace(a,b)
BEAU=open(os.path.join(H,'beau.js'),encoding='utf-8').read()
TOY=open(os.path.join(H,'toy.js'),encoding='utf-8').read()
UICSS=open(os.path.join(H,'ui.css'),encoding='utf-8').read()
i=s.index('/* ---- BEAUX GRAPHISMES 2');j=s.index('function vWorld(T,sc,P,TH,R,st){',i)
s=s[:i]+BEAU+TOY+s[j:]
rep("const APPV='2026.12.27'","const APPV='2026.12.27b'")
rep("function vHouseMesh(T,h,open,TH){const g=new T.Group(),", "function vHouseMesh(T,h,open,TH){if(TH==='river')try{return vToyHouse(T,h,open)}catch(e){console.warn('maison',e)}const g=new T.Group(),")
rep("ribbon(7.4,.03,M('#d8c79e'));ribbon(6.2,.045,M('#c9b48a'));", "P.bankA=ribbon(7.4,.03,M('#d8c79e'));P.bankB=ribbon(6.2,.045,M('#c9b48a'));")
rep("try{vBeauRiver(T,sc,P,R)}catch(e){console.warn('beau',e)}}", "try{vToyRiver(T,sc,P,R)}catch(e){console.warn('toy',e)}try{vBeauRiver(T,sc,P,R)}catch(e){console.warn('beau',e)}}")
rep("function vPathTick(P,dt,t){", "function vPathTick(P,dt,t){if(W3.beau)try{vToyTick(P,t,dt)}catch(e){console.warn('toytick',e);W3.beau=0}")
rep("const Tg=[W3.pos[0],1.2+W3.y*.5,W3.pos[1]],D=W3.dist,want=[Tg[0]+Math.sin(W3.yaw)*D,Tg[1]+D*.55,Tg[2]+Math.cos(W3.yaw)*D];",
    "const Tg=[W3.pos[0],(W3.camY||1.2)+W3.y*.5,W3.pos[1]],D=W3.dist,want=[Tg[0]+Math.sin(W3.yaw)*D,Tg[1]+D*(W3.camH||.55),Tg[2]+Math.cos(W3.yaw)*D];")
rep("then(g=>{if(g){P.sx.npcs.push({g,x,z,en,fr});W3.TR.push([x,z,.6])}}));", "then(g=>{if(g){P.sx.npcs.push({g,x,z,en,fr,n});W3.TR.push([x,z,.6])}}));")
rep("    vilGiftsBuild()})}", "    if(W3.beau)setTimeout(()=>{try{if(W3&&W3.pro===P)vToyAssets(T,sc,P,R)}catch(e){console.warn('toyassets',e)}},1800);\n    vilGiftsBuild()})}")
rep("  bush(-3.7,1.2);bush(3.7,1.2);", "  if(TH!=='river'){bush(-3.7,1.2);bush(3.7,1.2)}")
rep("put(g,2.2,4.6,0,.35)}", "put(g,TH==='river'?1.3:2.2,TH==='river'?3.35:4.6,0,.35)}")
rep("put(g,-2.2,4.6,0,.25)}", "put(g,TH==='river'?-1.3:-2.2,TH==='river'?3.35:4.6,0,.25)}")
rep("@media (max-width:700px){}", "@media (max-width:700px){}\n"+UICSS)
rep("$('#w3fs').onclick=()=>w3full(!document.documentElement.classList.contains('w3full'));",
    "$('#w3fs').onclick=()=>w3full(!document.documentElement.classList.contains('w3full'));try{const sv=d=>'<svg viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2.6\" stroke-linecap=\"round\" stroke-linejoin=\"round\" aria-hidden=\"true\">'+d+'</svg>';"
    "$('#w3home').innerHTML=sv('<path d=\"M3.5 11.5 12 4.5l8.5 7\"/><path d=\"M6 10v9.5h12V10\"/><path d=\"M10 19.5v-5h4v5\"/>');$('#w3fs').innerHTML=sv('<path d=\"M4 9V4h5M15 4h5v5M20 15v5h-5M9 20H4v-5\"/>');$('#w3j').innerHTML=sv('<path d=\"M12 20V5\"/><path d=\"M5.5 11 12 4.5l6.5 6.5\"/>');"
    "[['up','<path d=\"M5 15l7-7 7 7\"/>'],['down','<path d=\"M5 9l7 7 7-7\"/>'],['left','<path d=\"M15 5l-7 7 7 7\"/>'],['right','<path d=\"M9 5l7 7-7 7\"/>']].forEach(([k,d])=>{const b=document.querySelector('.w3pad [data-k='+k+']');if(b)b.innerHTML=sv(d)})}catch(e){}")
open(out,'w',encoding='utf-8').write(s)
print('ok',len(s))
