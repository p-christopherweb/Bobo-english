(function(){
/* Préparation des voix ElevenLabs pour l'app Android — page de test seulement.
   La clé reste dans ce navigateur : seuls les sons (mp3) sortent, dans un fichier zip. */
var LIST=__VOIX_LIST__;
function E(){return window.__EL}
function ready(){var e=E();return e&&e.key&&e.ve}
var btn=document.createElement('button');btn.id='voixbtn';btn.textContent='🎙️ Voix Android';
btn.style.cssText='position:fixed;right:8px;bottom:8px;z-index:99998;background:#7c3aed;color:#fff;border:0;border-radius:12px;padding:8px 12px;font:700 14px system-ui;box-shadow:0 2px 8px #0004;display:none';
document.body.appendChild(btn);
setInterval(function(){btn.style.display='block';btn.style.opacity=ready()?'1':'.75';btn.title=ready()?'Préparer les voix pour l’app Android':'Entre d’abord ta clé ElevenLabs dans l’espace parents de cette page'},1500);
var crcT=(function(){var t=new Uint32Array(256);for(var n=0;n<256;n++){var c=n;for(var k=0;k<8;k++)c=c&1?0xEDB88320^(c>>>1):c>>>1;t[n]=c>>>0}return t})();
function crc(u){var c=0xFFFFFFFF;for(var i=0;i<u.length;i++)c=crcT[(c^u[i])&255]^(c>>>8);return (c^0xFFFFFFFF)>>>0}
function zip(files){var parts=[],cen=[],off=0,enc=new TextEncoder();
  files.forEach(function(f){var nm=enc.encode(f.n),d=f.d,c=crc(d),h=new DataView(new ArrayBuffer(30));
    h.setUint32(0,0x04034b50,true);h.setUint16(4,20,true);h.setUint16(8,0,true);h.setUint32(14,c,true);h.setUint32(18,d.length,true);h.setUint32(22,d.length,true);h.setUint16(26,nm.length,true);
    parts.push(new Uint8Array(h.buffer),nm,d);var ch=new DataView(new ArrayBuffer(46));ch.setUint32(0,0x02014b50,true);ch.setUint16(4,20,true);ch.setUint16(6,20,true);ch.setUint32(16,c,true);ch.setUint32(20,d.length,true);ch.setUint32(24,d.length,true);ch.setUint16(28,nm.length,true);ch.setUint32(42,off,true);
    cen.push(new Uint8Array(ch.buffer),nm);off+=30+nm.length+d.length});
  var cs=cen.reduce(function(a,x){return a+x.length},0),end=new DataView(new ArrayBuffer(22));end.setUint32(0,0x06054b50,true);end.setUint16(8,files.length,true);end.setUint16(10,files.length,true);end.setUint32(12,cs,true);end.setUint32(16,off,true);
  return new Blob(parts.concat(cen,[new Uint8Array(end.buffer)]),{type:'application/zip'})}
async function h12(t){var b=await crypto.subtle.digest('SHA-1',new TextEncoder().encode(t));return Array.from(new Uint8Array(b)).slice(0,6).map(function(x){return x.toString(16).padStart(2,'0')}).join('')}
var stop=false,busy=false;
async function count(){var e=E(),have=0,hc=0,need=0,nc=0;for(var i=0;i<LIST.length;i++){var t=LIST[i];if(await e.dget(e.ve+'|'+t)){have++;hc+=t.length}else{need++;nc+=t.length}}return{have:have,hc:hc,need:need,nc:nc}}
async function gen1(t){var e=E();for(var a=0;a<4;a++){var r=await fetch('https://api.elevenlabs.io/v1/text-to-speech/'+encodeURIComponent(e.ve),{method:'POST',headers:{'xi-api-key':e.key,'Content-Type':'application/json',Accept:'audio/mpeg'},body:JSON.stringify({text:t,model_id:'eleven_multilingual_v2',voice_settings:{stability:.5,similarity_boost:.75}})});
  if(r.ok){var b=await r.blob();await e.dput(e.ve+'|'+t,b);return}
  var d='';try{var j=await r.json();d=(j.detail&&(j.detail.status||j.detail.message||j.detail))||''}catch(x){}d=typeof d==='string'?d:JSON.stringify(d);
  if(r.status===429&&!/quota/i.test(d)){await new Promise(function(s){setTimeout(s,4000*(a+1))});continue}
  var er=new Error(r.status+' '+d);er.fatal=r.status===401||r.status===402||/quota|credit/i.test(d);throw er}throw new Error('trop de tentatives')}
function panel(html){var p=document.getElementById('voixp');if(!p){p=document.createElement('div');p.id='voixp';p.style.cssText='position:fixed;inset:auto 8px 56px auto;max-width:340px;z-index:99999;background:#fff;color:#1d1a4d;border:3px solid #7c3aed;border-radius:14px;padding:12px;font:15px system-ui;box-shadow:0 4px 16px #0005';document.body.appendChild(p)}p.innerHTML=html;return p}
async function openP(){if(busy)return;panel('Calcul en cours…');var c=await count();
  panel('<b>🎙️ Voix anglaises pour l’app Android</b><br>'+LIST.length+' phrases et mots, '+(c.hc+c.nc).toLocaleString('fr-CA')+' caractères en tout.<br>✅ Déjà prêtes (gratuites) : '+c.have+'<br>🆕 À générer : <b>'+c.need+'</b> ≈ <b>'+c.nc.toLocaleString('fr-CA')+' crédits</b> ElevenLabs (1 crédit par caractère, modèle Multilingual v2)<br><small>Voix utilisée : celle choisie dans l’espace parents. Ta clé reste dans ce navigateur.</small><div style="display:flex;gap:6px;flex-wrap:wrap;margin-top:8px">'+(c.need?'<button id="vgo" style="padding:6px 10px">▶ Générer les '+c.need+'</button>':'')+'<button id="vzip" style="padding:6px 10px">⬇️ Télécharger le zip ('+c.have+')</button><button id="vx" style="padding:6px 10px">Fermer</button></div><div id="vst" style="margin-top:6px"></div>');
  var g=document.getElementById('vgo');if(g)g.onclick=run;document.getElementById('vzip').onclick=dl;document.getElementById('vx').onclick=function(){document.getElementById('voixp').remove()}}
async function run(){var e=E();busy=true;stop=false;var todo=[];for(var i=0;i<LIST.length;i++)if(!(await e.dget(e.ve+'|'+LIST[i])))todo.push(LIST[i]);
  var done=0,fail=[],used=0,idx=0,fatal=null;
  panel('<b>🎙️ Génération…</b><div id="vpr" style="margin:6px 0">0 / '+todo.length+'</div><button id="vstop" style="padding:6px 10px">⏸ Arrêter</button><div id="vst"></div>');document.getElementById('vstop').onclick=function(){stop=true};
  async function worker(){while(!stop&&!fatal&&idx<todo.length){var t=todo[idx++];try{await gen1(t);used+=t.length}catch(x){if(x.fatal){fatal=x.message;break}fail.push(t)}done++;var pr=document.getElementById('vpr');if(pr)pr.textContent=done+' / '+todo.length+' · '+used.toLocaleString('fr-CA')+' crédits utilisés'}}
  await Promise.all([worker(),worker()]);busy=false;
  await openP();var st=document.getElementById('vst');if(st)st.innerHTML=(fatal?'❌ Arrêt : '+fatal+'<br>':stop?'⏸ Arrêté. Tu peux reprendre plus tard : ce qui est fait est gardé.<br>':'✅ Terminé!<br>')+(fail.length?'⚠️ '+fail.length+' phrases ont échoué (réessaie plus tard).':'')}
async function dl(){var e=E(),files=[],idxm={},miss=[];var enc=new TextEncoder();
  for(var i=0;i<LIST.length;i++){var t=LIST[i],b=await e.dget(e.ve+'|'+t);if(!b){miss.push(t);continue}var n='v'+(await h12(t))+'.mp3';idxm[t]=n;files.push({n:'voix/'+n,d:new Uint8Array(await b.arrayBuffer())})}
  files.push({n:'voix/index.json',d:enc.encode(JSON.stringify({voix:e.ve,modele:'eleven_multilingual_v2',cree:new Date().toISOString(),sons:idxm,manquants:miss}))});
  var a=document.createElement('a');a.href=URL.createObjectURL(zip(files));a.download='bobo-voix-android.zip';document.body.appendChild(a);a.click();setTimeout(function(){URL.revokeObjectURL(a.href);a.remove()},4000);
  var st=document.getElementById('vst');if(st)st.innerHTML='✅ Zip téléchargé : '+Object.keys(idxm).length+' sons'+(miss.length?' ('+miss.length+' pas encore générés)':'')+'.<br>Envoie-le à Claude (ou laisse-le dans Téléchargements).'}
btn.onclick=function(){if(!ready()){alert('Pour préparer les voix Android :\n\n1. Ouvre l’espace parents de CETTE page de test (elle a ses propres réglages, séparés du site normal).\n2. Section « Voix ElevenLabs » : colle ta clé API et ton Voice ID anglais, puis « 💾 Enregistrer et tester ».\n3. Reviens cliquer sur ce bouton violet « 🎙️ Voix Android ».');return}openP()};
})();
