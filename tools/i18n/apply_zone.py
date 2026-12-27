"""2026.12.27c — zone pilote (maison, arbre, Bobo) : à appliquer après apply_toy.py.  usage : python3 apply_zone.py entree.html sortie.html"""
import sys,os
H=os.path.dirname(os.path.abspath(__file__))
src,out=sys.argv[1:3]
s=open(src,encoding='utf-8').read()
def rep(a,b,n=1):
    global s
    c=s.count(a);assert c==n,(c,a[:90]);s=s.replace(a,b)
ZONE=open(os.path.join(H,'zone.js'),encoding='utf-8').read()
rep("function vWorld(T,sc,P,TH,R,st){", ZONE+"function vWorld(T,sc,P,TH,R,st){")
rep("const APPV='2026.12.27b'","const APPV='2026.12.27c'")
rep("const tree=(lx,lz,s)=>{const g=grp(", "const tree=(lx,lz,s)=>{if(TH==='river')try{return put(vToyTree(T,R,s),lx,lz,0,.5*s)}catch(e){console.warn('arbre',e)}const g=grp(")
open(out,'w',encoding='utf-8').write(s);print('ok',len(s))
