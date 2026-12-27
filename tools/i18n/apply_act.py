"""2026.12.27f — présentation des activités (après apply_zone.py). usage : python3 apply_act.py entree.html sortie.html"""
import sys,os
H=os.path.dirname(os.path.abspath(__file__))
src,out=sys.argv[1:3]
s=open(src,encoding='utf-8').read()
def rep(a,b,n=1):
    global s
    c=s.count(a);assert c==n,(c,a[:90]);s=s.replace(a,b)
CSS=open(os.path.join(H,'act.css'),encoding='utf-8').read()
rep("/* 2026.12.27b : boutons du monde 3D", CSS+"\n/* 2026.12.27b : boutons du monde 3D")
rep("const APPV='2026.12.27e'","const APPV='2026.12.27f'")
# Bobo 2D porte par défaut la même tuque rayée que Bobo en 3D (si aucun chapeau n'est choisi)
rep("$$('#bobo [data-w]').forEach(e=>e.classList.toggle('on',on.includes(e.dataset.w)));\n  $('#cap').style.display=k&&k.wear&&k.wear.head?'none':''}",
    "const hd=k&&k.wear&&k.wear.head;$$('#bobo [data-w]').forEach(e=>e.classList.toggle('on',on.includes(e.dataset.w)||(!hd&&e.dataset.w==='tuque')));   $('#cap').style.display='none'}")
open(out,'w',encoding='utf-8').write(s);print('ok',len(s))
