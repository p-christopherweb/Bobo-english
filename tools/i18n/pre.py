import sys
s=open(sys.argv[1],encoding='utf-8').read()
def rep(a,b,n=1):
  global s
  c=s.count(a)
  if c!=n: sys.exit(f'pre: {c} au lieu de {n}: {a[:60]}')
  s=s.replace(a,b)
# un jeu lancé puis changement de joueur pendant l'animation de 0,4 s : ne pas démarrer sans enfant
rep("function start(m){mode=m;","function start(m){if(!kid())return;mode=m;")
rep("const APPV='2026.12.14'","const APPV='2026.12.15'")
open(sys.argv[2],'w',encoding='utf-8').write(s);print('pre ok')
