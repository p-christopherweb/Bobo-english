import json,sys
src,out=sys.argv[1:3]
s=open(src,encoding='utf-8').read()
R=[("var raw=localStorage.getItem('bobo-english-v2');","var raw=localStorage.getItem('bobo-test-v2');"),
("<title>Bobo English</title>\n<link rel=\"manifest\" href=\"manifest.webmanifest\">","<title>Bobo English — TEST 2026.12.26 (ponts, voix)</title>"),
("const KEY='bobo-english-v2';","const KEY='bobo-test-v2';"),
("indexedDB.open('bobo-audio',1)","indexedDB.open('bobo-test-audio',1)"),
("localStorage.getItem('bobo-dev')","localStorage.getItem('bobo-test-dev')"),("localStorage.setItem('bobo-dev',NET.dev)","localStorage.setItem('bobo-test-dev',NET.dev)"),
("indexedDB.open('bobo-assets',1)","indexedDB.open('bobo-test-assets',1)"),
("const SYK='bobo-cloud'","const SYK='bobo-test-cloud'"),
("const dput=(k,v)=>db().then(d=>{d.transaction('a','readwrite').objectStore('a').put(v,k)}).catch(()=>{});",
 "const dput=(k,v)=>db().then(d=>new Promise(r=>{const tx=d.transaction('a','readwrite');tx.objectStore('a').put(v,k);tx.oncomplete=()=>r();tx.onerror=()=>r()})).catch(()=>{});\nwindow.__EL={get key(){return S.el&&S.el.key},get ve(){return S.el&&S.el.ve},dget,dput};"),
('<script>if("serviceWorker" in navigator&&location.protocol==="https:")navigator.serviceWorker.register("sw.js").then(r=>r.update()).catch(()=>{})</script>',
 '<div id="testbadge" style="position:fixed;left:6px;bottom:6px;z-index:99999;background:#7c3aed;color:#fff;font:700 12px system-ui;padding:4px 8px;border-radius:10px;opacity:.85;pointer-events:none">🧪 TEST 2026.12.26 · ponts · voix · sauvegardes séparées</div>'
 '<script>'+open('/tmp/voix/gen_ui.js',encoding='utf-8').read().replace('__VOIX_LIST__',json.dumps(json.load(open('/tmp/voix/liste.json')),ensure_ascii=False))+'</script>')]
for a,b in R:
  assert s.count(a)==1,(s.count(a),a[:60]); s=s.replace(a,b)
assert s.count('bobo-english-v2')==0
open(out,'w',encoding='utf-8').write(s)
print('ok',len(s))
