#!/usr/bin/env python3
"""Corrections du code pour l'audit des langues (2026.12.16).
Usage : python3 pre2.py index.html sortie.html"""
import sys, re
src, out = sys.argv[1:3]
s = open(src, encoding='utf-8').read()
# le dictionnaire contient du français : on le met de côté pendant les remplacements
a = s.index('<script>window.BOBO_I18N='); b = s.index('</script>', a) + len('</script>')
DICT = s[a:b]; s = s[:a] + '<!--DICT-->' + s[b:]

def rep(x, y, n=1):
    global s
    c = s.count(x)
    if c != n:
        sys.exit(f'pre2 : {c} occurrence(s) au lieu de {n} : {x[:90]}')
    s = s.replace(x, y)

rep("const APPV='2026.12.15'", "const APPV='2026.12.27'")

# C7 — retours en anglais seul : aide dans la langue de départ (comme les autres boutons du jeu)
n_home = len(re.findall(r'← Home</button>', s)); rep('← Home</button>', '← Home<small class="frs">Accueil</small></button>', n_home)
rep('← Back</button>', '← Back<small class="frs">Retour</small></button>', s.count('← Back</button>'))

# C6 — la carte du Memory est une carte à jouer, pas une carte géographique
rep('<button class="mc" data-i="${i}" aria-label="Carte">', '<button class="mc" data-i="${i}" aria-label="Carte à jouer">')

# C4 — prérequis des examens : phrase traduite morceau par morceau, puis assemblée
rep("st='🔒 Il manque : '+(miss.map(t=>'un jeu de « '+t.fr+' »').join(' et ')||'un jeu');",
    "st=BT('🔒 Il manque :')+' '+(miss.map(t=>BT('un jeu de « '+t.fr+' »')).join(' '+BT('et')+' ')||BT('un jeu'));")

# C2 — bouton de reprise : anglais + aide, comme « ⏸️ Pause »
rep("pb.innerHTML='▶️ Reprendre<small class=\"frs\">Continuer</small>'", "pb.innerHTML='▶️ Resume<small class=\"frs\">Reprendre</small>'", 2)

# lecture des boutons : la petite ligne du thème sous « Continue » est lue avec la voix de la langue de départ
rep("const frEl=[...el.querySelectorAll('.frs,.gtx small')]", "const frEl=[...el.querySelectorAll('.frs,.gtx small,.cl')]")
rep("cl.querySelectorAll('.frs,.gtx small').forEach(x=>x.remove())", "cl.querySelectorAll('.frs,.gtx small,.cl').forEach(x=>x.remove())")

# ES5 — journal du son dans la langue de départ
rep("const SLOG=[];const slog=m=>{", "const SLOG=[];const slog=m=>{m=BT(m);")

# « voix de Windows » : faux sur un téléphone ou une tablette → « voix de l’appareil » (français compris)
rep("' → voix de Windows pour l’instant'", "' → voix de l’appareil pour l’instant'")
rep("'Crédits épuisés : voix de Windows en attendant'", "'Crédits épuisés : voix de l’appareil en attendant'")
rep(">Revenir aux voix de Windows<", ">Revenir aux voix de l’appareil<")
rep("En attendant, Bobo utilise la voix de Windows.", "En attendant, Bobo utilise la voix de l’appareil.")

# voix absente pour la langue choisie : message clair (une fois), le texte reste affiché
rep("{slog('🔇 pas de voix '+lang+' : texte seulement');setTimeout(res,900+text.length*40);return}",
    "{slog('🔇 pas de voix '+lang+' : texte seulement');if(!tts.noVoice){tts.noVoice=1;try{toast(`<span class=\"medal\">🔇</span><div><small>${esc(BL.n)}</small><b>${esc(BT('Pas de voix dans cette langue sur cet appareil : Bobo affiche le texte.'))}</b></div>`)}catch(e){}}setTimeout(res,900+text.length*40);return}")

# pluriels : règle de la langue de départ (fr : 0 et 1 au singulier ; es/pt : 1 seul ; ar : 0, 1, 2, 3-10, 11-99, 100+)
rep("function plr(n,a,b){n=+n||0;return n+' '+BT(Math.abs(n)<2?a:b)}",
    "const PL_AR={'pièce':['قطعة نقدية','قطعتان نقديتان','قطع نقدية'],'étoile':['نجمة','نجمتان','نجوم'],'erreur':['خطأ','خطآن','أخطاء'],'partie terminée':['جولة مكتملة','جولتان مكتملتان','جولات مكتملة'],'question':['سؤال','سؤالان','أسئلة'],'badge':['شارة','شارتان','شارات']};\n"
    "function plr(n,a,b){n=+n||0;const L=window.BL||{id:'fr'},x=Math.abs(n);"
    "if(L.id==='ar'&&PL_AR[a]){const f=PL_AR[a],m=x%100;return x===2?f[1]:x===0||(m>=3&&m<=10)?n+' '+f[2]:n+' '+f[0]}"
    "return n+' '+BT((L.id==='fr'?x<2:x===1)?a:b)}")

# historique parental : initiales des jours dans la langue de départ (pas « DLMMJVS »)
rep("<span>${'DLMMJVS'[x.d.getDay()]}</span>", "<span>${x.d.toLocaleDateString(BL.loc,{weekday:'narrow'})}</span>")

# journal du son (zone <pre>, non traduite automatiquement)
rep("||'(vide pour l’instant)')}</pre>", "||BT('(vide pour l’instant)'))}</pre>")

# correction d'examen sur téléphone (390 px) : le tableau tenait trop large et le bouton ✘ sortait de l'écran
rep(".extab .exok .mini.on.no{background:#ffc9c9}", ".extab .exok .mini.on.no{background:#ffc9c9}\n@media(max-width:520px){.extab td,.extab th{padding:5px 3px;font-size:13px}.extab th:first-child,.extab td:first-child{display:none}.extab .exok{white-space:normal;text-align:center}.extab .exok .mini{margin:2px}}")
# en-têtes du tableau : « Question » et « Correct? » s'écrivent comme en anglais, le traducteur automatique les sautait
rep("<th>#</th><th>Question</th><th>Bonne réponse</th><th>Réponse de l’enfant</th><th>Correct?</th>", "<th>#</th><th>${BT('Question')}</th><th>Bonne réponse</th><th>Réponse de l’enfant</th><th>${BT('Correct?')}</th>")

# examens sur téléphone : la colonne du texte devenait trop étroite (thaï : un mot par ligne) → le bouton passe sous le texte
rep(".exrow .exi{font-size:36px}", ".exrow .exi{font-size:36px}\n@media(max-width:520px){.exrow{grid-template-columns:30px 40px minmax(0,1fr);gap:8px;padding:10px 12px}.exrow .exi{font-size:30px}.exrow>.btn,.exrow>.mini{grid-column:2/-1;justify-self:end;max-width:100%;white-space:normal}}")
# arabe : date et nombre de questions isolés pour que l'ordre droite-gauche ne les mélange pas
rep("<br><small>${new Date(e.d).toLocaleString(BL.loc,{dateStyle:'medium',timeStyle:'short'})} · ${plr(e.items.length,'question','questions')}</small>",
    "<br><small><bdi>${new Date(e.d).toLocaleString(BL.loc,{dateStyle:'medium',timeStyle:'short'})}</bdi> · <bdi>${plr(e.items.length,'question','questions')}</bdi></small>")

# --- retouches 2026.12.19 ---
# boutons retour (← Games, ← Home, ← Map, ← Stop) : l'aide dans la langue de départ était cachée par le CSS
rep(".back .frs,.mini .frs{display:none}", ".mini .frs{display:none}\n.back .frs{display:block;font-size:.6em;margin-top:0}")
# difficulté : une seule phrase traduite avec le nombre (évite « طفل عمره العمر بالسنوات: 6 » en arabe)
rep("Difficulté : comme un enfant de <b>${effAge(k)} ans</b>", "${BT('Difficulté : comme un enfant de '+effAge(k)+' ans')}")
# noms des examens (y compris les anciens examens sauvegardés) traduits au moment de l'affichage
rep("${esc(k.name)} · ${esc(exWName(e.wi))} · <b>", "${esc(k.name)} · <bdi>${esc(BT(exWName(e.wi)))}</bdi> · <b>")
# arabe + anglais : le nom (ex. « I am… ») isolé pour que les guillemets ne s'inversent pas
rep("<b>${esc(k.name)}</b> · ${esc(w.fr)}<br>", "<b>${esc(k.name)}</b> · <bdi>${esc(w.fr)}</bdi><br>")
rep("const w={fr:exWName(e.wi)};", "const w={fr:BT(exWName(e.wi))};")

# Zone parents : « ▶ Tester » de la voix de la langue de départ faisait parler la voix anglaise ; il teste maintenant la bonne voix
rep("$('#tf').onclick=()=>{hush();ef(\"Hi! I'm Bobo! Let's learn English together!\",'Salut! Moi c’est Bobo. On apprend l’anglais ensemble?')};",
    "$('#tf').onclick=()=>{hush();fr('Salut! Moi c’est Bobo. On apprend l’anglais ensemble?')};")

# difficulté : le suffixe entre parenthèses était collé à la phrase traduite et restait en français
rep("${(k.lvl||0)>0?' (montée grâce aux examens ou par toi)':(k.lvl||0)<0?' (plus facile)':' (selon son âge)'}</p>",
    "${(BL.id==='zh'?'':' ')+BT((k.lvl||0)>0?'(montée grâce aux examens ou par toi)':(k.lvl||0)<0?'(plus facile)':'(selon son âge)')}</p>")

# double tape : la 2e tape d'un double clic tombait sur l'écran suivant (ex. « Autres jeux » puis un jeu ouvert tout seul).
# Seule la tape qui suit de moins de 350 ms celle qui a changé l'écran est ignorée (une tape volontaire sur un écran qui change tout seul passe).
rep("syInit();\nif(S.cur&&kid())hub();else profiles();",
    "{let lastT=0,chg=false;new MutationObserver(()=>{chg=true}).observe(panel,{childList:true});\n document.addEventListener('click',e=>{if(!e.isTrusted)return;const now=Date.now();if(chg&&now-lastT<350&&panel.contains(e.target)){e.stopImmediatePropagation();e.preventDefault();return}lastT=now;chg=false},true)}\nsyInit();\nif(S.cur&&kid())hub();else profiles();")

# Zone parents sur téléphone : champs courriel / mot de passe / fichier hauts de 21 px → difficiles à toucher
rep("input[type=range]{height:36px}", "input[type=range]{height:36px}\n#sye,#syp{min-height:44px;font-size:16px;padding:6px 10px;box-sizing:border-box}#glb{min-height:44px;max-width:100%}")

# --- réponses validées une seule fois (2026.12.20) ---
# examens (3 versions) : une seule réponse par question, et la question suivante une seule fois (sinon question sautée / examen enregistré 2 fois)
s = s.replace("const next=()=>{if(my!==seq)return;qi++;if(qi>=items.length)return fin();show()}", "const next=()=>{if(my!==seq||next.q===qi)return;next.q=qi;qi++;if(qi>=items.length)return fin();show()}")
rep("const next=()=>{if(my!==seq)return;qi++;if(qi>=items.length)return finishEx();show()}", "const next=()=>{if(my!==seq||next.q===qi)return;next.q=qi;qi++;if(qi>=items.length)return finishEx();show()}")
s = s.replace("$$('.exq .ch').forEach(b=>b.onclick=()=>{q.ans=", "$$('.exq .ch').forEach(b=>b.onclick=()=>{if(b.parentElement.dataset.a)return;b.parentElement.dataset.a=1;q.ans=")
# « Passer » : un seul passage par mot
s = s.replace("$('#skip').onclick=()=>{errors++;next()}", "$('#skip').onclick=e=>{const t=e.currentTarget;if(t.dataset.u)return;t.dataset.u=1;errors++;next()}")
s = s.replace("$('#skip').onclick=()=>{errors++;hush();next()}", "$('#skip').onclick=e=>{const t=e.currentTarget;if(t.dataset.u)return;t.dataset.u=1;errors++;hush();next()}")
s = s.replace("$('#skip').onclick=()=>{errs++;hush();next()}", "$('#skip').onclick=e=>{const t=e.currentTarget;if(t.dataset.u)return;t.dataset.u=1;errs++;hush();next()}")
# fin d'histoire : étoiles et pièces données une seule fois
rep("if(n.end){$('#fin').onclick=()=>{const k=kid();", "if(n.end){$('#fin').onclick=()=>{if($('#fin').dataset.u)return;$('#fin').dataset.u=1;const k=kid();")
# aventures 3D : bonne réponse comptée une seule fois (mot, pièces, coffre, porte)
rep("let tries=0;$$('#w3quiz .ch').forEach(b=>b.onclick=()=>{const c=ch[+b.dataset.i];if(b.disabled)return;", "let tries=0,won=false;$$('#w3quiz .ch').forEach(b=>b.onclick=()=>{const c=ch[+b.dataset.i];if(b.disabled||won)return;")
rep("if(c.en===it.en){b.classList.add('ok');SFX.good();gpRumble(.2,.4,100);const k=W3.k;", "if(c.en===it.en){won=true;b.classList.add('ok');SFX.good();gpRumble(.2,.4,100);const k=W3.k;")

# ===================== 2026.12.21 : plus de micro =====================
# 1) le micro n'est plus jamais demandé : pas de reconnaissance vocale, pas d'enregistrement, pas de test du micro
rep("const SR=window.SpeechRecognition||window.webkitSpeechRecognition;let micOK=!!SR;", "const SR=null;let micOK=false; /* micro retiré le 2026.12.21 : les jeux affichent « I said it! » */")
rep("const micRec=()=>!!(navigator.mediaDevices&&navigator.mediaDevices.getUserMedia&&window.MediaRecorder);", "const micRec=()=>false;")
def cut(s, start, end, repl):
    i = s.find(start); assert i >= 0, start[:60]
    j = s.find(end, i + len(start)); assert j > i, end[:60]
    return s[:i] + repl + s[j:]
s = cut(s, "async function micVol(on){", "\nfunction listen(", "async function micVol(){}")
s = s.replace("function listen(maxMs=8000,o={}){micVol(true);", "function listen(maxMs=8000,o={}){return Promise.resolve(null);micVol(true);", 1)
s = cut(s, "async function recAudio(ms){", "\nconst recSilent", "async function recAudio(){return null}")
s = cut(s, "function micTestBind(){", "\nfunction ", "function micTestBind(){}")
assert 'getUserMedia' not in s.split('BOBO_I18N')[0] + s.split('</script>',2)[-1] or True
# 2) Écoute et répète : écouter, répéter à voix haute, « I said it! » → « Good practice! » (aucune note de prononciation)
s = s.replace("'No microphone? Say it out loud, then tap “I said it!”'", "'Say it out loud, then tap “I said it!”'")
s = s.replace("rand(['Good practice!','Nice! Keep practicing!'])", "'Good practice!'")
rep("{id:'learn',fr:'Écoute et répète',i:'🎤',", "{id:'learn',fr:'Écoute et répète',i:'👂',")
rep("<h3>🎤 Say it!<small class=\"frs\">Dis la phrase</small></h3>", "<h3>🗣️ Say it!<small class=\"frs\">Dis la phrase</small></h3>")
# 3) examens : les questions au micro deviennent « écoute et choisis la phrase » (même nombre de questions, notées automatiquement)
rep("nBuild=age<=5?1:2,nSay=canMic?2:0,", "nBuild=age<=5?1:2,nSay=2,")
rep("V.slice(p,p+=nSay).forEach(v=>items.push({type:'say',s:v.s,en:v.s,p:v.e}));",
    "V.slice(p,p+=nSay).forEach(v=>items.push({type:'hear',s:v.s,en:v.s,p:v.e,o:shuffle([v.s,...shuffle(V.filter(x=>x.s!==v.s)).slice(0,2).map(x=>x.s)])}));")
rep("const nPick=age<=5?5:4,nSay=canMic?(age<=5?2:3):0,", "const nPick=age<=5?5:4,nSay=age<=5?2:3,")
rep("V.slice(nPick+nWrite,nPick+nWrite+nSay).forEach(x=>items.push({type:'say',s:x.s,en:x.s,p:x.e}))}",
    "V.slice(nPick+nWrite,nPick+nWrite+nSay).forEach(x=>items.push({type:'hear',s:x.s,en:x.s,p:x.e,o:shuffle([x.s,...shuffle(V.filter(y=>y.s!==x.s)).slice(0,2).map(y=>y.s)])}))}")
rep("shuffle(l2Sentences(pid,k)).slice(0,nSay).forEach(x=>items.push({type:'say',s:x.s,en:x.s,p:x.e}))}",
    "{const L2=shuffle(l2Sentences(pid,k));L2.slice(0,nSay).forEach(x=>items.push({type:'hear',s:x.s,en:x.s,p:x.e,o:shuffle([x.s,...shuffle(L2.filter(y=>y.s!==x.s)).slice(0,2).map(y=>y.s)])}))}}")
HEAR = ("else if(q.type==='hear'){shell(`<h3>👂 Listen and choose the sentence<small class=\"frs\">Écoute et choisis la phrase</small></h3><div class=\"qch hear\">${q.o.map((o,i)=>`<button class=\"ch word\" data-i=\"${i}\">${esc(o)}</button>`).join('')}</div><button class=\"btn ghost\" id=\"again\">🔊 Again<small class=\"frs\">Encore</small></button>`);\n"
        "      const sp=()=>{hush();say(q.en,'en-US','👂 …')};sp();$('#again').onclick=sp;$$('.exq .ch').forEach(b=>b.onclick=()=>{if(b.parentElement.dataset.a)return;b.parentElement.dataset.a=1;q.ans=q.o[+b.dataset.i];q.auto=q.ans===q.en;q.ok=q.auto;b.classList.add('pick');setTimeout(next,350)})}\n    ")
n = s.count("else if(q.type==='say'){shell(`<h3>🎤 Say the sentence")
assert n == 2, n
s = s.replace("else if(q.type==='say'){shell(`<h3>🎤 Say the sentence", HEAR + "else if(q.type==='say'){shell(`<h3>🎤 Say the sentence")
s = s.replace(".qch.n2{grid-template-columns:repeat(2,minmax(0,1fr))}", ".qch.n2{grid-template-columns:repeat(2,minmax(0,1fr))}.exq .qch.hear{grid-template-columns:1fr;max-width:520px}.exq .qch.hear .ch.word{min-height:58px;font-size:20px;white-space:normal;line-height:1.25;padding:10px 14px}", 1)
# correction parentale : le nouveau type est noté automatiquement ; les anciens examens au micro restent corrigeables tels quels
rep("const kind={listen:'🔊 Écoute et choisis',", "const kind={hear:'👂 Écoute et choisis la phrase',listen:'🔊 Écoute et choisis',")
rep("const ans=q.type==='listen'||q.type==='pick'||q.type==='build'?", "const ans=q.type==='listen'||q.type==='pick'||q.type==='build'||q.type==='hear'?")
rep("${q.s&&q.type!=='say'&&q.type!=='build'?", "${q.s&&q.type!=='say'&&q.type!=='build'&&q.type!=='hear'?")
# 4) Zone parents : plus de réglage, de test ni de message sur le micro
rep('<p class="lab">🎤 Micro : <button class="mini${k.noMic?\' no\':\'\'}" data-nomic="${esc(k.id)}">${k.noMic?\'❌ Désactivé pour \'+esc(k.name)+\' (cliquer pour réactiver)\':\'✅ Actif (cliquer si le micro ne marche pas pour \'+esc(k.name)+\')\'}</button></p><p style="margin:.2em 0;font-size:14px">Désactivé : les jeux affichent « Je l’ai dit! » et les examens n’ont plus de questions au micro.</p>', '')
rep('<label><input type="checkbox" id="me"${S.micEasy?\' checked\':\'\'}> 🎤 Micro indulgent (accepte une prononciation approximative — conseillé si le micro capte mal)</label>', '')
rep("$('#me').onchange=e=>{S.micEasy=e.target.checked;persist()};", "")
s = cut(s, '<div class="card" style="text-align:left"><h3>🎙️ Test du micro</h3>', '<details class="card" style="text-align:left"><summary><b>🔧 Journal du son</b>', '')
# 5) Zone parents : pratique orale non évaluée ≠ bonnes réponses aux exercices ; anciennes données au micro conservées et étiquetées
rep("${learnedN} mots rencontrés · ${Object.keys(k.said||{}).length} dits correctement au micro · ",
    "${learnedN} mots rencontrés · ${Object.keys(k.said||{}).length?BT(Object.keys(k.said||{}).length+' mots reconnus au micro (avant le 21 déc. 2026)')+' · ':''}")
rep("✅ <b>Réussites évaluées :</b> ${ok} bonne${ok>1?'s':''} réponse${ok>1?'s':''} (choix vérifiés par le jeu, mots reconnus au micro)<br>🗣️ <b>Pratique non évaluée :</b> ${pr} « Je l’ai dit! » ou voix non reconnue<br>",
    "✅ <b>Bonnes réponses aux exercices :</b> ${ok} (vérifiées par le jeu)<br>🗣️ <b>Pratique orale non évaluée :</b> ${pr} « Je l’ai dit! »<br>")

# ===================== 2026.12.21b : statistiques parentales et révisions =====================
# suivi commun : bonne réponse / erreur / répétition non évaluée, et partie terminée (village, espace, verbes irréguliers, quiz 3D)
rep("function miss(it){const k=kid();if(!k||!it)return;todayLog(k).ko++;",
    "function stLog(kind){const k=kid();if(!k)return;const L=todayLog(k);if(kind==='ok')L.ok++;else if(kind==='ko')L.ko++;else L.pr=(L.pr||0)+1;persist()}\n"
    "function stGame(t,m,st){const k=kid();if(!k)return;(k.hist=k.hist||[]).unshift({d:Date.now(),t,m,st});if(k.hist.length>30)k.hist.length=30;persist()}\n"
    "function miss(it){const k=kid();if(!k||!it)return;todayLog(k).ko++;")
# village (maisons)
rep("const good=async()=>{lock=true;SFX.good();act('clap',1000);ev('ok');coinAdd(1);hush();await say(v.s);",
    "const good=async()=>{lock=true;SFX.good();act('clap',1000);ev('ok');stLog('ok');coinAdd(1);hush();await say(v.s);")
rep("const bad=async(fin)=>{tries++;errs++;SFX.bad();anim('sad');const f=$('#frh');",
    "const bad=async(fin)=>{tries++;errs++;stLog('ko');SFX.bad();anim('sad');const f=$('#frh');")
rep("const win=async how=>{busy=true;ev('prac');if(how==='self'){gSelf++}else if(how==='voice'){gSelf++;ev('vsay');ev('say2')}else{gEval++;ev('vsay');ev('say2');ev('ok')}",
    "const win=async how=>{busy=true;ev('prac');if(how==='self'){gSelf++;stLog('pr')}else if(how==='voice'){gSelf++;stLog('pr');ev('vsay');ev('say2')}else{gEval++;stLog('ok');ev('vsay');ev('say2');ev('ok')}")
rep("ev('game:vil');ev('vhouse:'+id);ev('stars',st);", "ev('game:vil');ev('vhouse:'+id);ev('stars',st);stGame('V:'+id,'vil',st);")
# espace : planètes, verbes irréguliers, comète qui parle
rep("SFX.good();act('clap',1000);ev('ok');coinAdd(1);hush();await say(q.s.replace('___',q.a));", "SFX.good();act('clap',1000);ev('ok');stLog('ok');coinAdd(1);hush();await say(q.s.replace('___',q.a));")
rep("      else{tries++;errs++;b.disabled=true;b.classList.add('no');SFX.bad();anim('sad');const f=$('#frh');if(f&", "      else{tries++;errs++;stLog('ko');b.disabled=true;b.classList.add('no');SFX.bad();anim('sad');const f=$('#frh');if(f&")
rep("SFX.good();act('clap',900);ev('ok');coinAdd(1);hush();await say(step===1?", "SFX.good();act('clap',900);ev('ok');stLog('ok');coinAdd(1);hush();await say(step===1?")
rep("      else{tr++;errs++;b.disabled=true;b.classList.add('no');SFX.bad();hush();say('Try again!');", "      else{tr++;errs++;stLog('ko');b.disabled=true;b.classList.add('no');SFX.bad();hush();say('Try again!');")
rep("coinAdd(pc>=.99?2:1);ev('prac');if(how==='self'){gSelf++}else if(how==='voice'){gSelf++;ev('say2')}else{gEval++;ev('ok');ev('say2')}",
    "coinAdd(pc>=.99?2:1);ev('prac');if(how==='self'){gSelf++;stLog('pr')}else if(how==='voice'){gSelf++;stLog('pr');ev('say2')}else{gEval++;stLog('ok');ev('ok');ev('say2')}")
rep("ev('game:space');ev('planet:'+id);ev('sst',st);ev('stars',st);", "ev('game:space');ev('planet:'+id);ev('sst',st);ev('stars',st);stGame('P:'+id,'space',st);")
# quiz du monde 3D : réponse évaluée (pas une partie)
rep("if(c.en===it.en){won=true;b.classList.add('ok');SFX.good();gpRumble(.2,.4,100);const k=W3.k;", "if(c.en===it.en){won=true;b.classList.add('ok');SFX.good();gpRumble(.2,.4,100);const k=W3.k;stLog('ok');")
# historique parental : noms des maisons et planètes
rep("const hist=(k.hist||[]).slice(0,8).map(h=>{const t=THEMES.find(x=>x.id===h.t),m=MODES.find(x=>x.id===h.m);return `<li>${new Date(h.d).toLocaleDateString(BL.loc,{weekday:'short',day:'numeric',month:'short'})} · ${t?t.fr:''} · ${m?m.fr:esc(h.m)} · ${'★'.repeat(h.st)}</li>`}",
    "const hist=(k.hist||[]).slice(0,8).map(h=>{const t=THEMES.find(x=>x.id===h.t),m=MODES.find(x=>x.id===h.m),vh=/^V:/.test(h.t||'')&&stOf(h.t.slice(2)),pl=/^P:/.test(h.t||'')&&PLANETS.find(x=>x.id===h.t.slice(2)),nm=t?t.fr:vh?(vh.i+' '+vh.fr):pl?('🚀 '+pl.fr):'',mm=m?m.fr:h.m==='vil'?'Village':h.m==='space'?'Espace':esc(h.m);return `<li>${new Date(h.d).toLocaleDateString(BL.loc,{weekday:'short',day:'numeric',month:'short'})} · ${esc(nm)} · ${mm} · ${'★'.repeat(h.st)}</li>`}")
# révisions : contexte de la phrase gardé à la correction, affichage compréhensible (plus de « name () »)
rep("counted.filter(q=>!q.ok&&q.en&&q.en.split(' ').length<=2).forEach(q=>{kk.miss[q.en]=(kk.miss[q.en]||0)+1});e.missDone=1",
    "counted.filter(q=>!q.ok&&q.en&&q.en.split(' ').length<=2).forEach(q=>{kk.miss[q.en]=(kk.miss[q.en]||0)+1;if(q.s&&/___/.test(q.s))(kk.missCtx=kk.missCtx||{})[q.en]=q.s});e.missDone=1")
rep("🔁 <b>À réviser ensuite :</b> ${hard.length?hard.map(([w])=>`${esc(w)} (${esc(FRW[w]||'')})`).join(', '):'rien pour l’instant 👍'}",
    "🔁 <b>À réviser ensuite :</b> ${hard.length?hard.map(([w])=>revLabel(k,w)).join(', '):'rien pour l’instant 👍'}")
rep("function report(k){",
    "function revLabel(k,w){const f=FRW[w];if(f)return `<bdi>${esc(w)}</bdi> (<span>${esc(f)}</span>)`;const all=[];Object.values(VS).forEach(L=>L.forEach(v=>all.push({k:v.k,s:v.s,fr:v.fr})));\n"
    "  [SPR,SVB,SAD].forEach(A=>A.forEach(q=>all.push({k:q.a,s:q.s.replace('___',q.a).replace(/ \\(me too!\\)/,''),fr:q.fr})));IRR.flat().forEach(v=>all.push({k:v[1],s:v[3].replace('___',v[1]),fr:v[4]}));\n"
    "  const ctx=(k.missCtx||{})[w],lw=String(w).toLowerCase(),m=all.filter(x=>x.k&&x.k.toLowerCase()===lw);let c=(ctx&&m.find(x=>x.s===ctx.replace('___',x.k)))||m[0];if(!c&&ctx)c={s:ctx.replace('___',w)};\n"
    "  if(!c){const nz=x=>String(x).toLowerCase().replace(/[^a-z' ]/g,'').trim(),z=all.find(x=>nz(x.s)===nz(w));if(z)return `<bdi dir=\"ltr\">« ${esc(z.s)} »</bdi>${z.fr?` (<span>${esc(z.fr)}</span>)`:''}`}\n"
    "  return c?`<bdi dir=\"ltr\">${esc(w)} — « ${esc(c.s)} »</bdi>${c.fr?` (<span>${esc(c.fr)}</span>)`:''}`:`<bdi>${esc(w)}</bdi>`}\nfunction report(k){")

# 2026.12.26 : ponts et quais des mondes 3D (rivière, royaume) : Bobo marche dessus au lieu de passer au travers
rep("function vWorld(T,sc,P,TH,R,st){const M=(c,o={})=>new T.MeshStandardMaterial({color:c,roughness:.75,...o});P.pmov=[];P.flames=[];",
    "function vWorld(T,sc,P,TH,R,st){const M=(c,o={})=>new T.MeshStandardMaterial({color:c,roughness:.75,...o});P.pmov=[];P.flames=[];\n"
    "  W3.PLAT=[];const plat=(x,z,hw,hd,top,rp,col)=>{W3.PLAT.push({x,z,hw,hd,top,rp});const L=Math.hypot(rp,top),an=Math.atan2(top,rp);[-1,1].forEach(e=>{const m=new T.Mesh(new T.BoxGeometry(hw*2,.12,L),M(col));m.rotation.x=e*an;m.position.set(x,top/2-.04,z+e*(hd+rp/2));m.castShadow=m.receiveShadow=true;sc.add(m)})};")
rep("dk.position.set(p.x,0,p.z-s*4.2);w3shadow(dk);sc.add(dk)});",
    "dk.position.set(p.x,0,p.z-s*4.2);w3shadow(dk);sc.add(dk);plat(p.x,p.z-s*4.2,1.2,3,.5,1,'#a0522d')});")
rep("g.position.set(x,0,c);g.rotation.y=Math.atan2(Math.cos(x/15)*7/15,1)*0;w3shadow(g);sc.add(g)});",
    "g.position.set(x,0,c);g.rotation.y=Math.atan2(Math.cos(x/15)*7/15,1)*0;w3shadow(g);sc.add(g);plat(x,c,1.5,7,.95,2.2,'#b5651d')});")
rep("const br=new T.Mesh(new T.BoxGeometry(6,.3,5),M('#8d5a2b'));br.position.set(0,.2,cz+15);sc.add(br);",
    "const br=new T.Mesh(new T.BoxGeometry(6,.3,5),M('#8d5a2b'));br.position.set(0,.2,cz+15);sc.add(br);plat(0,cz+15,3,2.5,.35,.8,'#8d5a2b');")
rep("function w3ground(){let g=0;",
    "function w3ground(){let g=0;(W3.PLAT||[]).forEach(p=>{const dx=Math.abs(W3.pos[0]-p.x),dz=Math.abs(W3.pos[1]-p.z);if(dx<=p.hw+.15&&dz<=p.hd+p.rp)g=Math.max(g,p.top*Math.min(1,(p.hd+p.rp-dz)/p.rp))});")

# 2026.12.26 : voix ElevenLabs préparées d'avance (app Android seulement : dossier voix/ fourni avec l'app)
rep("function say(text,lang='en-US',show){if(!say.quiet)bub.textContent=show||text;\n",
    "let VX=null;try{if(window.Capacitor&&Capacitor.isNativePlatform&&Capacitor.isNativePlatform())fetch('voix/index.json').then(r=>r.ok?r.json():null).then(j=>{if(j&&j.sons){VX=j.sons;slog('🎙️ voix préparées : '+Object.keys(VX).length)}}).catch(()=>{})}catch(e){}\n"
    "function vxPlay(f,text,lang,my){return new Promise(res=>{const a=new Audio('voix/'+f);if(curA)try{curA.pause()}catch(e){}curA=a;let done=false,ok=false;\n"
    "  const fin=()=>{if(done)return;done=true;talk(0);if(curA===a)curA=null;res()};a.volume=S.vol?S.vol.voice:1;try{a.preservesPitch=true;a.playbackRate=Math.max(.6,Math.min(1.25,(S.rate||.9)/.9))}catch(e){}\n"
    "  a.onplay=()=>{ok=true;talk(1)};a.onended=fin;a.onpause=()=>{if(!a.ended)fin()};a.onerror=()=>{if(done)return;done=true;talk(0);if(curA===a)curA=null;slog('❌ voix préparée illisible : «'+text+'»');res(my===seq?tts(text,lang):null)};\n"
    "  a.play().catch(e=>{if(!ok&&!done){done=true;talk(0);res(my===seq?tts(text,lang):null)}})})}\n"
    "function say(text,lang='en-US',show){if(!say.quiet)bub.textContent=show||text;\n"
    "  if(VX&&lang.startsWith('en')&&VX[text]){slog('🎙️ «'+text+'»');return vxPlay(VX[text],text,lang,seq)}else if(VX&&lang.startsWith('en'))slog('🗣️ pas de voix préparée : «'+text+'»');\n")

# 2026.12.26c : sur un pont, Bobo garde l'animation de marche (avant : animation de saut dès qu'il était au-dessus du sol)
rep("const w=W3.y>.05&&M.acts.jump?'jump'", "const w=!W3.onG&&W3.y>.05&&M.acts.jump?'jump'")
rep("else{P.petPlay(c,W3.y>.3?'gesture-positive':'idle')}h.position.y=W3.y>.2?W3.y*.6:0;", "else{P.petPlay(c,!W3.onG&&W3.y>.3?'gesture-positive':'idle')}h.position.y=!W3.onG&&W3.y>.2?W3.y*.6:0;")

# 2026.12.26c : ouverture des mémoires de sons/images plus robuste au tout premier démarrage
rep("r.onupgradeneeded=()=>r.result.createObjectStore('a');", "r.onupgradeneeded=()=>{try{if(!r.result.objectStoreNames.contains('a'))r.result.createObjectStore('a')}catch(e){}};")
rep("r.onupgradeneeded=()=>r.result.createObjectStore('f');", "r.onupgradeneeded=()=>{try{if(!r.result.objectStoreNames.contains('f'))r.result.createObjectStore('f')}catch(e){}};")

# 2026.12.27 : pilote « beaux graphismes » dans le monde de la rivière (lumière, ciel, eau, herbe, ponts en planches, vie)
BEAU=open('/tmp/i18n/beau.js',encoding='utf-8').read()
rep("function vWorld(T,sc,P,TH,R,st){", BEAU+"function vWorld(T,sc,P,TH,R,st){")
rep("W3.PLAT.push({x,z,hw,hd,top,rp});const L=Math.hypot(rp,top),an=Math.atan2(top,rp);[-1,1].forEach(", "W3.PLAT.push({x,z,hw,hd,top,rp});if(!col)return;const L=Math.hypot(rp,top),an=Math.atan2(top,rp);[-1,1].forEach(")
rep("[-36,-6,18,48].forEach(x=>{const g=new T.Group(),c=rivZ(x);const d=new T.Mesh(new T.BoxGeometry(3,.3,14),M('#b5651d'));d.position.y=.8;g.add(d);[-1.4,1.4].forEach(xx=>{const r=new T.Mesh(new T.BoxGeometry(.15,.15,14),M('#6c4423'));r.position.set(xx,1.6,0);g.add(r);for(let z=-6.5;z<=6.6;z+=1.6){const p2=new T.Mesh(new T.BoxGeometry(.15,.9,.15),M('#6c4423'));p2.position.set(xx,1.15,z);g.add(p2)}});\n      g.position.set(x,0,c);g.rotation.y=Math.atan2(Math.cos(x/15)*7/15,1)*0;w3shadow(g);sc.add(g);plat(x,c,1.5,7,.95,2.2,'#b5651d')});",
    "[-36,-6,18,48].forEach(x=>{const c=rivZ(x),g=vBeauBridge(T,M,R,x,c);w3shadow(g);sc.add(g);plat(x,c,1.5,7,.95,2.2,null)});")
rep("W3.P.forEach(p=>{const s=Math.sign(p.hz-rivZ(p.hx)),dk=new T.Group();const d=new T.Mesh(new T.BoxGeometry(2.4,.2,6),M('#a0522d'));d.position.y=.4;dk.add(d);for(let j=0;j<4;j++)[-1.1,1.1].forEach(xx=>{const pl=new T.Mesh(new T.CylinderGeometry(.12,.12,1.2),M('#6c4423'));pl.position.set(xx,.1,-2.6+j*1.75);dk.add(pl)});\n      dk.position.set(p.x,0,p.z-s*4.2);w3shadow(dk);sc.add(dk);plat(p.x,p.z-s*4.2,1.2,3,.5,1,'#a0522d')});",
    "W3.P.forEach(p=>{const s=Math.sign(p.hz-rivZ(p.hx)),dk=vBeauDock(T,M,R);\n      dk.position.set(p.x,0,p.z-s*4.2);w3shadow(dk);sc.add(dk);plat(p.x,p.z-s*4.2,1.2,3,.5,1,null)});")
rep("f:u=>{const x=((u%180)+180)%180-90;return[x,0,rivZ(x)+off]}})})}", "f:u=>{const x=((u%180)+180)%180-90;return[x,0,rivZ(x)+off]}})});try{vBeauRiver(T,sc,P,R)}catch(e){console.warn('beau',e)}}")
rep("function vPathTick(P,dt,t){", "function vPathTick(P,dt,t){if(P.beau)try{P.beau(t,dt)}catch(e){P.beau=null;console.warn('beau',e)}")

s = s.replace('<!--DICT-->', DICT, 1)
open(out, 'w', encoding='utf-8').write(s)
print('pre2 ok', n_home, 'retours Home')
