#!/usr/bin/env bash
# Prépare android-app/lib : three.js 0.160.0 + GLTFLoader (même instance) + police Baloo 2, tout local.
set -euo pipefail
cd "$(dirname "$0")"
rm -rf lib && mkdir -p lib/baloo
echo "export * from 'three';" > /tmp/three-entry.mjs
echo "export { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';" > /tmp/gltf-entry.mjs
npx esbuild /tmp/three-entry.mjs --bundle --format=esm --minify --outfile=lib/three.mjs --resolve-extensions=.mjs,.js --nodePaths=node_modules
npx esbuild /tmp/gltf-entry.mjs --bundle --format=esm --minify --external:three --outfile=lib/gltf.mjs --nodePaths=node_modules
# le GLTFLoader doit utiliser exactement le même three.js que le jeu
sed -i -E 's#from ?"three"#from"./three.mjs"#g' lib/gltf.mjs
grep -q '"./three.mjs"' lib/gltf.mjs
cp node_modules/@fontsource/baloo-2/files/*latin*-{500,700,800}-normal.woff2 lib/baloo/ 2>/dev/null || true
{ for w in 500 700 800; do sed 's#\./files/#./#g' node_modules/@fontsource/baloo-2/$w.css; done; } > lib/baloo/baloo.css
# ne garder dans le CSS que les fichiers woff2 copiés (latin / latin-ext)
python3 - <<'P'
import re,os
p='lib/baloo/baloo.css';css=open(p).read()
blocks=re.findall(r'/\*[^*]*\*/\s*@font-face\s*{[^}]*}|@font-face\s*{[^}]*}',css)
keep=[]
for b in blocks:
    m=re.search(r'url\(\./([^)]+\.woff2)\)',b)
    if m and os.path.exists('lib/baloo/'+m.group(1)):
        keep.append(re.sub(r',\s*url\([^)]*\.woff\)\s*format\([^)]*\)','',b))
open(p,'w').write('\n'.join(keep)+'\n')
print('Baloo : %d @font-face'%len(keep))
P
ls -la lib lib/baloo
