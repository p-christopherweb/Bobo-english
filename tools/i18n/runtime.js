/* ---------- langues de départ (fr, es, pt, ar, zh, th) ----------
   Le jeu est écrit en français. Pour une autre langue de départ, ce petit moteur remplace à l'écran
   chaque texte français connu par sa traduction (dictionnaire BOBO_I18N), et Bobo parle dans cette langue.
   L'anglais (ce que l'enfant apprend) n'est jamais traduit. */
(function(){
  var LANGS={
    fr:{n:'Français',tts:'fr-CA',loc:'fr-CA',flag:'🇫🇷'},
    es:{n:'Español',tts:'es-MX',loc:'es-MX',flag:'🇪🇸'},
    pt:{n:'Português (Brasil)',tts:'pt-BR',loc:'pt-BR',flag:'🇧🇷'},
    ar:{n:'العربية',tts:'ar-SA',loc:'ar',flag:'🇸🇦',rtl:1},
    zh:{n:'中文（简体）',tts:'zh-CN',loc:'zh-CN',flag:'🇨🇳'},
    th:{n:'ไทย',tts:'th-TH',loc:'th-TH',flag:'🇹🇭'}
  };
  var id='fr';
  try{
    var raw=localStorage.getItem('bobo-english-v2');
    if(raw){id=(JSON.parse(raw)||{}).lang||'fr'}
    else{var nl=String(navigator.language||'').toLowerCase().slice(0,2);if(LANGS[nl])id=nl}
  }catch(e){}
  if(!LANGS[id])id='fr';
  var L=LANGS[id];L.id=id;window.BL=L;window.BLANGS=LANGS;
  var de=document.documentElement;de.lang=id==='zh'?'zh-CN':id;if(id!=='fr')de.classList.add('i18n','lang-'+id);
  var D=window.BOBO_I18N,M=new Map(),PAT=[];
  var esc=function(x){return x.replace(/[.*+?^${}()|[\]\\]/g,'\\$&')};
  if(id!=='fr'&&D&&D[id]){
    for(var i=0;i<D.keys.length;i++){
      var k=D.keys[i],v=D[id][i];if(!v)continue;
      /* arabe : l'anglais entre « » est isolé (LRI…PDI) pour que « I am… » ne s'inverse pas dans le texte droite-gauche */
      if(L.rtl)v=v.replace(/«\s*([^«»]*[A-Za-z][^«»]*?)\s*»/g,'\u2066« $1 »\u2069');
      if(k.indexOf('{}')<0)M.set(k,v);
      else PAT.push({re:new RegExp('^'+k.split('{}').map(esc).join('([\\s\\S]*?)')+'$'),v:v,w:k.replace(/\{\}/g,'').length});
    }
    PAT.sort(function(a,b){return b.w-a.w}); /* les modèles les plus précis d'abord */
  }
  /* {} = valeur suivante ; {1} = valeur n° 1 ; {0|carte|cartes} = singulier ou pluriel selon le nombre n° 0 */
  var depth=0;function fill(v,g){var n=0;return v.replace(/\{(\d?)(?:\|([^|}]*)\|([^}]*))?\}/g,function(_,d,one,many){
    var x=g[d!==''?+d:n++];x=x==null?'':x;
    if(one!=null){var num=Math.abs(parseInt(String(x).replace(/[^\d-]/g,''),10));var f=many.split('|');
      /* 4 formes = règle arabe : 1 | 2 | 0 et 3-10 | 11 et plus ; « # » = le nombre */
      if(f.length===3){var m100=num%100;var r=num===1?one:num===2?f[0]:(num===0||(m100>=3&&m100<=10))?f[1]:f[2];return r.replace(/#/g,num)}
      return (num===1?one:f[0]).replace(/#/g,num)}
    if(depth<3&&/[A-Za-zÀ-ÿ]/.test(x)){depth++;try{x=BT(x)}finally{depth--}}return x})}
  /* traduit une chaîne française ; la rend telle quelle si inconnue */
  var EMO=null;try{EMO=new RegExp('^((?:\\p{Extended_Pictographic}|\\uFE0F|\\u200D|\\s)+)([A-Za-zÀ-ÿ«][\\s\\S]*)$','u')}catch(e){}
  function BT(s){
    if(id==='fr'||s==null)return s;
    var t=String(s),core=t.trim();if(!core)return t;
    var hit=M.get(core);
    if(hit==null){for(var j=0;j<PAT.length;j++){var m=PAT[j].re.exec(core);if(m){hit=fill(PAT[j].v,m.slice(1));break}}}
    if(hit==null&&core.indexOf(' · ')>0&&depth<3){ /* listes « a · b · c » : chaque morceau est traduit */
      depth++;try{var parts=core.split(' · '),ch=false;for(var q=0;q<parts.length;q++){var tp=BT(parts[q]);if(tp!==parts[q]){parts[q]=tp;ch=true}}if(ch)hit=parts.join(' · ')}finally{depth--}}
    if(hit==null&&depth<3){ /* morceau collé à un séparateur : « · La jungle » ou « Réviser « x » · » */
      var em=/^([·:•–—]\s*)([\s\S]+?)$/.exec(core)||/^([\s\S]+?)(\s*[·:•])$/.exec(core);
      if(em){var pre=core.charAt(0)===em[1].charAt(0)&&em[1].length<em[0].length&&/^[·:•–—]/.test(em[1]);var inner=pre?em[2]:em[1];
        depth++;try{var ti=BT(inner);if(ti!==inner)hit=pre?em[1]+ti:ti+em[2]}finally{depth--}}}
    if(hit==null&&depth<3&&EMO){ /* nom précédé d'un emoji : « 🏘️ La place du bonjour » (anciens examens, niveaux) */
      var ep=EMO.exec(core);if(ep){depth++;try{var te=BT(ep[2]);if(te!==ep[2])hit=ep[1]+te}finally{depth--}}}
    if(hit==null){if(window.BT_MISS&&/[A-Za-zÀ-ÿ]{2}/.test(core))BT_MISS.add(core);return t}
    var a=t.indexOf(core);return t.slice(0,a)+hit+t.slice(a+core.length);
  }
  window.BT=BT;window.BT_SIZE=M.size+PAT.length;
  if(id==='fr')return;

  /* mots anglais du jeu : jamais traduits à l'écran (rempli par le jeu au démarrage) */
  var EN=window.BOBO_EN=new Set();
  var SKIP={SCRIPT:1,STYLE:1,TEXTAREA:1,INPUT:1,CODE:1,PRE:1};
  var done=new WeakMap();
  function txt(n){
    var p=n.parentNode;if(!p||SKIP[p.nodeName]||(p.closest&&p.closest('[data-noi18n]')))return;
    var d=n.data;if(done.get(n)===d)return;
    var c=d.trim();if(!c||c.length>600||EN.has(c.toLowerCase()))return;
    var r=BT(d);if(r!==d){done.set(n,r);n.data=r;if(L.rtl&&p.setAttribute&&!p.hasAttribute('dir'))p.setAttribute('dir','auto')}
    else done.set(n,d);
  }
  var ATTR=['placeholder','title','aria-label','alt'];
  function el(e){
    if(SKIP[e.nodeName]&&e.nodeName!=='INPUT'&&e.nodeName!=='TEXTAREA')return;
    for(var i=0;i<ATTR.length;i++){var a=e.getAttribute&&e.getAttribute(ATTR[i]);if(a){var r=BT(a);if(r!==a)e.setAttribute(ATTR[i],r)}}
    if(e.nodeName==='INPUT'&&(e.type==='button'||e.type==='submit')&&e.value){var r2=BT(e.value);if(r2!==e.value)e.value=r2}
  }
  function walk(root){
    if(root.nodeType===3){txt(root);return}
    if(root.nodeType!==1)return;
    el(root);
    var w=document.createTreeWalker(root,5,null),n;
    while((n=w.nextNode())){if(n.nodeType===3)txt(n);else el(n)}
  }
  window.BT_WALK=walk;
  var mo=new MutationObserver(function(list){
    for(var i=0;i<list.length;i++){
      var r=list[i];
      if(r.type==='childList'){for(var j=0;j<r.addedNodes.length;j++)walk(r.addedNodes[j])}
      else if(r.type==='characterData')txt(r.target);
      else if(r.type==='attributes')el(r.target);
    }
  });
  mo.observe(de,{childList:true,subtree:true,characterData:true,attributes:true,attributeFilter:ATTR});
  var t0=document.title;if(t0)document.title=BT(t0);
})();
