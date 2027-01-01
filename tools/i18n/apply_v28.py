"""2026.12.28a — voiliers et poisson dans l'eau, exercices cohérents, trous visibles, scènes de prépositions, notifications compactes."""
import sys,os,re
H=os.path.dirname(os.path.abspath(__file__))
src,out=sys.argv[1:3]
s=open(src,encoding='utf-8').read()
def rep(a,b,n=1):
    global s
    c=s.count(a);assert c==n,(c,a[:100]);s=s.replace(a,b)
rd=lambda f:open(os.path.join(H,f),encoding='utf-8').read()
# 1) rivière : voiliers et poisson
rep("function vToyTick(P,t,dt){", rd('float.js')+"function vToyTick(P,t,dt){")
rep("X.npcs.forEach(n=>{const d=Math.hypot(n.x-W3.pos[0],n.z-W3.pos[1]);n.g.position.y=Math.abs(Math.sin(t*3+n.x))*(d<6?.25:.05);if(d<6)n.g.rotation.y=",
    "X.npcs.forEach(n=>{if(n.swim)vFishTick(n,t);const d=Math.hypot(n.x-W3.pos[0],n.z-W3.pos[1]);if(!n.swim)n.g.position.y=Math.abs(Math.sin(t*3+n.x))*(d<6?.25:.05);if(d<6&&!n.swim)n.g.rotation.y=")
# 2) scènes de position + aides
rep("function vIllu(v){return illFor(v&&v.s)||esc(v&&v.e||'')}",
    rd('prep.js')+rd('v28.js')+rd('variants.js')+"function vIllu(v){if(v&&v._html)return v._html;if(v&&v._sc)return prepSVG(v._sc);const zz=v&&V_SIZE[String(v.k||'').toLowerCase()]!==undefined&&sizeParse(v);if(zz)return sizeHTML(zz.e,zz.w);const sc=v&&prepParse(v.s);if(sc)return prepSVG(sc);return illFor(v&&v.s)||esc(v&&v.e||'')}")
rep("const others=shuffle(VS[id].filter(x=>x!==v&&x.e!==v.e)).slice(0,tiny?1:2),opts=shuffle([v,...others]);",
    "const pv=prepVariants(v),others=pv&&pv.length?shuffle(pv).slice(0,tiny?1:2):shuffle(VS[id].filter(x=>x!==v&&x.e!==v.e)).slice(0,tiny?1:2),opts=shuffle([v,...others]);")
rep('Construis la phrase dans le bon ordre</small></h3><div class="emo">','Construis la phrase dans le bon ordre</small></h3><div class="emo sm">')
rep('Dis la phrase</small></h3><div class="emo">${vIllu(v)}','Dis la phrase</small></h3><div class="emo sm">${vIllu(v)}')
# 3) trous visibles et phrase complète après validation
n1=s.count('\'<span class="blank">___</span>\'');assert n1>=4,n1
s=s.replace('\'<span class="blank">___</span>\'','\'<span class="blank gap"></span>\'')
rep('<span class="blank" id="bl">___</span>','<span class="blank gap" id="bl"></span>',2)
rep("""$('#sent').innerHTML=esc(v.s);good()""","""$('#sent').innerHTML=vFill(v);good()""")
rep("if(tries>=2||fin){lock=true;await say(v.s);","if(tries>=2||fin){lock=true;vReveal(t,v);await say(v.s);")
k=len(re.findall(r"say\(([A-Za-z_][\w.\[\]]*)\.replace\('___','hmm'\)\)",s));assert k>=7,k
s=re.sub(r"say\(([A-Za-z_][\w.\[\]]*)\.replace\('___','hmm'\)\)",r"sayGap(\1)",s)
rep("say(step===1?`${v[0]}. Yesterday?`:v[3].replace('___','hmm'))","(step===1?say(`${v[0]}. Yesterday?`):sayGap(v[3]))")
assert "'hmm')" not in s.replace("replace('___','hmm'),'en-US'",""), [s[m.start()-80:m.start()+20] for m in re.finditer(r"'hmm'\)",s)]
# 4) audio : pas de phrase collée (voix préparée introuvable) ; mots isolés seulement avec une vraie voix
rep("await say('Good try! '+v.s);","await say('Good try!');if(my!==seq)return;await say(v.s);")
rep("built.push(j);hush();say(tiles[j].w);paint();","built.push(j);hush();vSayWord(tiles[j].w);paint();")
rep("slots[pos].className='f';pos++;SFX.tick();hush();","slots[pos].className='f';pos++;SFX.tick();hush();",1)
rep("await say(rand(GOOD));if(my===seq){busy=false;idx++;build()}}else say(w)}","await say(rand(GOOD));if(my===seq){busy=false;idx++;build()}}else vSayWord(w)}")
# 5) illustrations aussi dans les examens et les cadeaux du monde 3D
i=s.find("function examRunV(");j=s.find("\nfunction ",i+20);seg=s[i:j]
assert seg.count('${q.p}')==4;seg=seg.replace('${q.p}','${q.ps?vIllu({s:q.ps,e:q.p}):q.p}')
seg=seg.replace("p:v.e,o:shuffle([v.k,...v.o])}","p:v.e,ps:v.s,o:shuffle([v.k,...v.o])}",1).replace("p:v.e,w:shuffle(vWords(v.s))}","p:v.e,ps:v.s,w:shuffle(vWords(v.s))}",1).replace("type:'write',s:vBlank(v.s,v.k),en:v.k,p:v.e}","type:'write',s:vBlank(v.s,v.k),en:v.k,p:v.e,ps:v.s}",1).replace("type:'hear',s:v.s,en:v.s,p:v.e,","type:'hear',s:v.s,en:v.s,p:v.e,ps:v.s,",1)
assert seg.count('ps:v.s')==4,seg.count('ps:v.s');s=s[:i]+seg+s[j:]
rep("<div class=\"qbig\">${q.e||'🚀'}</div>","<div class=\"qbig\">${q.full?vIllu({s:q.full,e:q.e}):(q.e||'🚀')}</div>")
# 6) notifications compactes, placées dans une zone libre
rep("setTimeout(()=>t.classList.add('out'),2800);setTimeout(()=>t.remove(),3300)}","try{vToastPlace()}catch(e){}setTimeout(()=>t.classList.add('out'),2800);setTimeout(()=>{t.remove();try{vToastPlace()}catch(e){}},3300)}")
rep("/* 2026.12.27b : boutons du monde 3D", rd('v28.css')+"\n/* 2026.12.27b : boutons du monde 3D")
# 7) phrase sans voix préparée mais faite de phrases qui en ont : on enchaîne les voix préparées (jamais la voix robot au milieu)
rep("else if(VX&&lang.startsWith('en'))slog('🗣️ pas de voix préparée : «'+text+'»');",
    "else if(VX&&lang.startsWith('en')){const parts=(String(text).match(/[^.!?]+[.!?]+/g)||[]).map(x=>x.trim()).filter(Boolean),got=parts.filter(x=>VX[x]);if(parts.length>1&&got.length){slog('🎙️ en morceaux : «'+text+'»');const my=seq;return got.reduce((p,x)=>p.then(()=>my===seq?vxPlay(VX[x],x,lang,my):null),Promise.resolve()).then(()=>{if(!say.quiet&&my===seq)bub.textContent=show||text})}slog('🗣️ pas de voix préparée : «'+text+'»')}")
# 9) badge de version sans texte à traduire
rep("return (m?'moteur Chrome '+m[1]:'moteur web inconnu')+(hs&&ld?'':' · repli couleurs actif')}","return (m?'Chrome '+m[1]:'WebView ?')+(hs&&ld?'':' · ⚠️ CSS')}")
# 8) tous les mondes : lumière douce, Bobo, caméra
rep("function w3proDraw(now,dt){const P=W3.pro,tl=now/1000;P.U.t.value=tl;",rd('world.js')+"function w3proDraw(now,dt){const P=W3.pro,tl=now/1000;P.U.t.value=tl;try{vSoftTick(P)}catch(e){}")
rep("Tg[2]+Math.cos(W3.yaw)*D];\n  W3.cam=W3.cam?","Tg[2]+Math.cos(W3.yaw)*D];\n  try{const cw=vCamClip(Tg,want);want[0]=cw[0];want[1]=cw[1];want[2]=cw[2]}catch(e){}W3.cam=W3.cam?")
rep("const APPV='2026.12.27h'","const APPV='2026.12.28c'")
open(out,'w',encoding='utf-8').write(s);print('ok',len(s),'trous',n1,'bulles',k)
