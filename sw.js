const C='bobo-v35',CORE=['./','index.html','manifest.webmanifest','icon-192.png','icon-512.png'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(C).then(c=>c.addAll(CORE)).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==C).map(x=>caches.delete(x)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{const r=e.request;if(r.method!=='GET')return;const u=new URL(r.url);
  if(u.hostname.includes('elevenlabs'))return;
  const same=u.origin===location.origin,cdn=u.hostname==='cdn.jsdelivr.net';if(!same&&!cdn)return;
  if(same&&(r.mode==='navigate'||u.pathname.endsWith('/index.html')||u.pathname.endsWith('/'))){
    e.respondWith(fetch(r.url,{cache:'no-cache'}).then(res=>{const cp=res.clone();caches.open(C).then(c=>c.put(r,cp));return res}).catch(()=>caches.match(r).then(m=>m||caches.match('index.html'))));return}
  e.respondWith(caches.match(r).then(m=>m||fetch(r).then(res=>{if(res.ok&&!r.headers.has('range')){const cp=res.clone();caches.open(C).then(c=>c.put(r,cp))}return res})))});
