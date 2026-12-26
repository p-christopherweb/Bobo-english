// Test sur émulateur Android : pilote la vraie app (WebView Android) par le protocole DevTools.
// Chaque résultat imprimé est mesuré ; rien n'est supposé. Les captures d'écran vont dans ci-out/.
import { execSync } from 'node:child_process';
import { mkdirSync, writeFileSync } from 'node:fs';

const PKG = 'com.boboenglish.app';
const OUT = 'ci-out'; mkdirSync(OUT, { recursive: true });
const sh = c => execSync(c, { encoding: 'utf8', stdio: ['ignore', 'pipe', 'pipe'] }).trim();
const sleep = ms => new Promise(r => setTimeout(r, ms));
const R = []; const log = (k, v) => { const line = `${k} : ${typeof v === 'string' ? v : JSON.stringify(v)}`; console.log(line); R.push(line); };
let shotN = 0; const shot = name => { const f = `${OUT}/${String(++shotN).padStart(2, '0')}-${name}.png`; sh(`adb exec-out screencap -p > ${f}`); return f; };

async function connect() {
  let sock = '';
  for (let i = 0; i < 60 && !sock; i++) {
    const pid = sh(`adb shell pidof ${PKG} || true`);
    if (pid) { const m = sh(`adb shell "cat /proc/net/unix | grep webview_devtools_remote_${pid} || true"`).match(/@?(webview_devtools_remote_\d+)/); if (m) sock = m[1]; }
    if (!sock) await sleep(1000);
  }
  if (!sock) {
    shot('sans-devtools');
    log('Diagnostic pidof', sh(`adb shell pidof ${PKG} || true`));
    log('Diagnostic sockets', sh(`adb shell "cat /proc/net/unix 2>&1 | grep -a -i devtools || echo aucun"`));
    log('Diagnostic activité', sh(`adb shell "dumpsys activity activities | grep -E 'ResumedActivity' | head -3"`));
    throw new Error('socket DevTools du WebView introuvable');
  }
  sh('adb forward --remove-all || true'); sh(`adb forward tcp:9222 localabstract:${sock}`);
  let targets = [];
  for (let i = 0; i < 30; i++) { try { targets = await (await fetch('http://127.0.0.1:9222/json')).json(); if (targets.find(t => t.type === 'page')) break; } catch (e) {} await sleep(1000); }
  const t = targets.find(t => t.type === 'page'); if (!t) throw new Error('aucune page WebView');
  const ws = new WebSocket(t.webSocketDebuggerUrl); await new Promise((r, j) => { ws.onopen = r; ws.onerror = j; });
  let id = 0; const pend = new Map(); const errors = [];
  ws.onmessage = ev => { const m = JSON.parse(ev.data);
    if (m.id && pend.has(m.id)) { pend.get(m.id)(m); pend.delete(m.id); }
    if (m.method === 'Runtime.exceptionThrown') errors.push((m.params.exceptionDetails.exception || {}).description || m.params.exceptionDetails.text);
    if (m.method === 'Runtime.consoleAPICalled' && m.params.type === 'error') errors.push(m.params.args.map(a => a.value ?? a.description).join(' ')); };
  const send = (method, params = {}) => new Promise(r => { const i = ++id; pend.set(i, r); ws.send(JSON.stringify({ id: i, method, params })); });
  await send('Runtime.enable');
  const ev = async (expr, timeout = 15000) => { const r = await Promise.race([new Promise(res => setTimeout(() => res({ result: { result: { value: 'DÉLAI DÉPASSÉ' } } }), timeout + 5000)), send('Runtime.evaluate', { expression: expr, awaitPromise: true, returnByValue: true, timeout })]);
    if (r.result && r.result.exceptionDetails) return 'EXCEPTION ' + (r.result.exceptionDetails.exception || {}).description; return r.result && r.result.result ? r.result.result.value : r; };
  for (let i = 0; i < 40; i++) { if (await ev("!!window.BOBO_APP&&document.readyState==='complete'")) break; await sleep(500); }
  return { ev, errors, close: () => ws.close() };
}
const launch = async () => { sh(`adb shell am start -W -n ${PKG}/.MainActivity`); await sleep(6000); return connect(); };
const mk = (i, n, o = {}) => ({ id: i, name: n, age: 6, av: '🦄', stars: 5, stickers: [], best: {}, words: {}, badges: [], trophies: [], chests: [], cnt: {}, demo: {}, hist: [], lvl: 0, coins: 30, streak: 0, days: 1, last: '', owned: [], wear: {}, lv: 1, lvm: 1, chest: '2099-01-01', ...o });
const overflow = `(()=>{const w=innerWidth;const bad=[...document.querySelectorAll('button,.btn,.gcard,a')].filter(e=>{const r=e.getBoundingClientRect();return e.offsetParent&&r.width>0&&(r.right>w+1||r.left<-1)}).map(e=>(e.id||e.className||e.tagName)+':'+(e.innerText||'').slice(0,18).replace(/\\n/g,' '));return {vw:w,scrollW:document.documentElement.scrollWidth,coupes:bad.slice(0,8)}})()`;

(async () => {
  log('Appareil', sh('adb shell getprop ro.product.model') + ' · Android ' + sh('adb shell getprop ro.build.version.release') + ' (API ' + sh('adb shell getprop ro.build.version.sdk') + ')');
  log('Permissions déclarées', sh(`adb shell dumpsys package ${PKG} | grep -E "android.permission|targetSdk" | sort -u | tr -s " " | head -20`).split('\n').map(s => s.trim()));
  log('Hors ligne', 'l\'app ne déclare pas INTERNET : chaque test ci-dessous se fait sans réseau pour l\'app');
  let A = await launch(); shot('premier-lancement');
  log('Version / app native / classe play', await A.ev("[BOBO_APP.APPV,!!(window.Capacitor&&Capacitor.isNativePlatform()),document.documentElement.className]"));
  log('Synchro, duel en ligne, ElevenLabs (doivent être absents)', await A.ev("({syc:(()=>{const e=document.getElementById('syc');return e?getComputedStyle(e).display:'absent'})(),onl:(()=>{const e=document.getElementById('onl');return e?getComputedStyle(e).display:'absent'})(),useEL:BOBO_APP.useEL()})"));
  log('Police Baloo 2 chargée localement', await A.ev("document.fonts.ready.then(()=>document.fonts.check('700 20px \"Baloo 2\"'))"));
  log('WebGL', await A.ev("(()=>{const c=document.createElement('canvas');const g=c.getContext('webgl2')||c.getContext('webgl');return g?(g.getParameter(g.VERSION)+' · '+(g.getParameter(g.RENDERER))):'aucun'})()"));
  log('three.js + GLTFLoader livrés (sans réseau)', await A.ev("Promise.all([BOBO_APP.loadThree(),BOBO_APP.loadGLTF()]).then(([t,g])=>'three r'+t.REVISION+' · GLTFLoader '+(typeof g)).catch(e=>'ÉCHEC '+e)", 30000));
  log('Voix Android (TTS) : voix disponibles', await A.ev("new Promise(r=>setTimeout(()=>r(speechSynthesis.getVoices().filter(v=>/^en/i.test(v.lang)).length+' en anglais / '+speechSynthesis.getVoices().length+' au total'),3000))"));
  log('Voix Android (TTS) : « Hello! » prononcé', await A.ev("new Promise(r=>{const u=new SpeechSynthesisUtterance('Hello! I am Bobo.');u.lang='en-US';const ev=[];u.onstart=()=>ev.push('start');u.onend=()=>{ev.push('end');r(ev.join('→'))};u.onerror=e=>{ev.push('error:'+e.error);r(ev.join('→'))};speechSynthesis.speak(u);setTimeout(()=>r(ev.join('→')+' (délai 10 s)'),10000)})", 15000));
  // micro retiré (2026.12.21) : aucune permission micro, aucune reconnaissance vocale dans l'app
  log('Permission micro déclarée', (() => { try { return /RECORD_AUDIO/.test(sh(`adb shell dumpsys package ${PKG} | grep -i permission`)) ? 'OUI (à corriger)' : 'non'; } catch (e) { return 'lecture impossible'; } })());
  log('Reconnaissance vocale dans l\'app', await A.ev("typeof window.SpeechRecognition+' / '+typeof window.webkitSpeechRecognition"));

  // profil, jeux, bouton Retour
  await A.ev(`(localStorage.setItem('bobo-english-v2',${JSON.stringify(JSON.stringify({ kids: [mk('a', 'Zoé'), mk('b', 'Milo', { av: '🐼' })], cur: 'a', view3d: false }))}),location.reload(),1)`);
  A.close(); await sleep(3000); A = await connect(); await sleep(1500);
  log('Accueil après création des profils', await A.ev("[BOBO_APP.view,document.querySelector('#cont')&&document.querySelector('#cont').innerText.replace(/\\n/g,' | ')]")); shot('accueil');
  log('Débordement à l\'accueil (taille par défaut)', await A.ev(overflow));
  await A.ev("document.querySelector('#cont').click(),1"); await sleep(1800);
  await A.ev("(()=>{const g=[...document.querySelectorAll('.btn.green')].find(x=>x.offsetParent&&/Got it/.test(x.innerText));g&&g.click();return 1})()"); await sleep(1500);
  log('Jeu ouvert par Continuer', await A.ev("BOBO_APP.view")); shot('jeu');
  const chain = [await A.ev('BOBO_APP.view')];
  for (let i = 0; i < 5; i++) { sh('adb shell input keyevent 4'); await sleep(1500); const v = await A.ev('BOBO_APP.view'); chain.push(v); if (v === 'hub') break; }
  log('Retour Android, écran par écran', chain.join(' → '));
  sh('adb shell input keyevent 4'); await sleep(2000);
  log('Retour Android depuis l\'accueil → fenêtre au premier plan', sh(`adb shell "dumpsys window | grep -E 'mCurrentFocus' | head -1"`));
  sh(`adb shell am start -n ${PKG}/.MainActivity`); await sleep(2500);
  log('Retour dans l\'app : écran (progression gardée)', await A.ev("[BOBO_APP.view,BOBO_APP.S.kids.length]"));

  // chanson : pause en arrière-plan
  await A.ev("(()=>{const c=document.querySelector('.gcard[data-a=\"songs\"]');c&&c.click();return 1})()"); await sleep(900);
  await A.ev("(()=>{const t=document.querySelector('.tileb[data-i]');t&&t.click();return 1})()"); await sleep(4000);
  log('Chanson lancée : bouton', await A.ev("(document.querySelector('#kpz')||{}).innerText||'(pas de bouton)'")); shot('chanson');
  sh('adb shell input keyevent 3'); await sleep(2000);
  log('Après bouton Accueil d\'Android (app en arrière-plan) : bouton', await A.ev("(document.querySelector('#kpz')||{}).innerText||'(pas de bouton)'"));
  sh(`adb shell am start -n ${PKG}/.MainActivity`); await sleep(1500);
  log('Au retour : la chanson attend Reprendre', await A.ev("(document.querySelector('#kpz')||{}).innerText||'(pas de bouton)'"));
  await A.ev("document.querySelector('#homeBtn')&&document.querySelector('#homeBtn').click(),1"); await sleep(800);

  // persistance : fermeture forcée, redémarrage
  await A.ev("(BOBO_APP.S.kids[0].coins=777,BOBO_APP.persist(),1)"); await sleep(300);
  log('Copie native avant fermeture (diagnostic)', await A.ev("(async()=>{const P=window.Capacitor&&Capacitor.Plugins&&Capacitor.Plugins.Preferences;if(!P)return 'Preferences absent';const r=await P.get({key:'bobo-save'});if(!r||!r.value)return 'vide';const o=JSON.parse(r.value);return {t:o.t,coins:JSON.parse(o.v).kids[0].coins,lsT:localStorage.getItem('bobo-native-t')}})()"));
  A.close(); sh(`adb shell am force-stop ${PKG}`); await sleep(1500);
  A = await launch();
  log('Après fermeture forcée et relance : pièces (attendu 777), profil', await A.ev("[BOBO_APP.S.kids[0].coins,BOBO_APP.S.kids[0].name,BOBO_APP.view]"));
  log('Voix préparées (index + lecture d’un son)', await A.ev("(async()=>{try{const j=await (await fetch('voix/index.json')).json();const f=Object.values(j.sons)[0];const a=new Audio('voix/'+f);a.muted=true;await new Promise((r,x)=>{a.onloadedmetadata=r;a.onerror=()=>x(new Error('mp3 illisible'));a.load()});return {sons:Object.keys(j.sons).length,duree:+a.duration.toFixed(2)}}catch(e){return 'ERREUR '+e.message}})()"));
  log('Copie native après relance (diagnostic)', await A.ev("(async()=>{const P=window.Capacitor&&Capacitor.Plugins&&Capacitor.Plugins.Preferences;if(!P)return 'Preferences absent';const r=await P.get({key:'bobo-save'});if(!r||!r.value)return 'vide';const o=JSON.parse(r.value);return {t:o.t,coins:JSON.parse(o.v).kids[0].coins,lsT:localStorage.getItem('bobo-native-t'),restaure:sessionStorage.getItem('bobo-restored')}})()"));

  // monde 3D (niveau 2)
  await A.ev(`(localStorage.setItem('bobo-english-v2',${JSON.stringify(JSON.stringify({ kids: [mk('a', 'Zoé', { lv: 2, stars: 400 })], cur: 'a', unlockAll: true, view3d: false }))}),location.reload(),1)`);
  A.close(); await sleep(3000); A = await connect(); await sleep(1500);
  const lv = [];
  for (const L of [2, 3, 4, 5, 6]) {
    await A.ev(`(()=>{const t=document.querySelector('.lvt[data-lv="${L}"]');t&&t.click();return 1})()`); await sleep(700);
    const card = await A.ev("(()=>{const c=document.querySelector('.gcard[data-a=\"vadv\"],.gcard[data-a=\"sadv\"],.gcard[data-a=\"spaceadv\"]');if(!c)return '';c.click();return c.dataset.a})()");
    await sleep(9000);
    const st = await A.ev("({w3:document.documentElement.classList.contains('w3mode'),canvas:!!document.querySelector('canvas'),msg:((document.querySelector('.gfxo')||{}).innerText||'').slice(0,60)})");
    lv.push({ niveau: L, carte: card, ...st }); shot('monde3d-niveau' + L);
    sh('adb shell input keyevent 4'); await sleep(1500);
    const back = await A.ev('BOBO_APP.view'); lv[lv.length - 1].apresRetour = back;
    if (back !== 'hub') { await A.ev("document.querySelector('#homeBtn')&&document.querySelector('#homeBtn').click(),1"); await sleep(800); }
  }
  log('Mondes avancés (aventures 3D)', lv);

  // tailles d'écran
  const sizes = [['390 px (téléphone étroit)', '1080x2340', 443], ['412 px (grand téléphone)', '1080x2400', 420], ['800 px (tablette)', '1600x2560', 320]];
  for (const [label, size, dens] of sizes) {
    sh(`adb shell wm size ${size}`); sh(`adb shell wm density ${dens}`); await sleep(2500);
    await A.ev("document.querySelector('#homeBtn')&&document.querySelector('#homeBtn').click(),1"); await sleep(800);
    log('Accueil ' + label, await A.ev(overflow)); shot('accueil-' + size);
    await A.ev("document.querySelector('#cont').click(),1"); await sleep(1500);
    await A.ev("(()=>{const g=[...document.querySelectorAll('.btn.green')].find(x=>x.offsetParent&&/Got it/.test(x.innerText));g&&g.click();return 1})()"); await sleep(1200);
    log('Jeu ' + label, await A.ev(overflow)); shot('jeu-' + size);
  }
  sh('adb shell wm size reset'); sh('adb shell wm density reset');
  log('Erreurs JavaScript pendant tout le test', A.errors.length ? A.errors.slice(0, 15) : 'aucune');
  A.close();
  writeFileSync(`${OUT}/resultats.txt`, R.join('\n') + '\n');
  process.exit(0);
})().catch(e => { console.error('ÉCHEC DU TEST', e); R.push('ÉCHEC DU TEST ' + e); writeFileSync(`${OUT}/resultats.txt`, R.join('\n') + '\n'); process.exit(1); });
