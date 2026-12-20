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

rep("const APPV='2026.12.15'", "const APPV='2026.12.20'")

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

s = s.replace('<!--DICT-->', DICT, 1)
open(out, 'w', encoding='utf-8').write(s)
print('pre2 ok', n_home, 'retours Home')
