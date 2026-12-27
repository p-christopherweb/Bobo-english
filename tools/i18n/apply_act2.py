"""2026.12.27g — contraste, illustrations recolorables, bilan (après apply_act.py). usage : python3 apply_act2.py entree.html sortie.html"""
import sys,os
H=os.path.dirname(os.path.abspath(__file__))
src,out=sys.argv[1:3]
s=open(src,encoding='utf-8').read()
def rep(a,b,n=1):
    global s
    c=s.count(a);assert c==n,(c,a[:90]);s=s.replace(a,b)
CSS=open(os.path.join(H,'act2.css'),encoding='utf-8').read();ILL=open(os.path.join(H,'illu.js'),encoding='utf-8').read()
rep("/* 2026.12.27b : boutons du monde 3D", CSS+"\n/* 2026.12.27b : boutons du monde 3D")
rep("const APPV='2026.12.27f'","const APPV='2026.12.27g'")
rep("function vilPlay(id){", ILL+"function vilPlay(id){")
rep('<div class="card big vq">${head}<div class="emo">${v.e}</div><p class','<div class="card big vq">${head}<div class="emo">${vIllu(v)}</div><p class')
rep('Construis la phrase dans le bon ordre</small></h3><div class="emo">${v.e}</div>','Construis la phrase dans le bon ordre</small></h3><div class="emo">${vIllu(v)}</div>')
rep('Dis la phrase</small></h3><div class="emo">${v.e}</div>','Dis la phrase</small></h3><div class="emo">${vIllu(v)}</div>')
rep('<span class="emo">${o.e}</span></button>','<span class="emo">${vIllu(o)}</span></button>')
rep("const all=$$('.toast');t.style.top=84+(all.length-1)*78+'px';","const all=$$('.toast');t.style.top=84+(all.length-1)*78+'px';t.style.setProperty('--ti',all.length-1);")
open(out,'w',encoding='utf-8').write(s);print('ok',len(s))
