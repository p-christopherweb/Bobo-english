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
rep("const APPV='2026.12.27b'","const APPV='2026.12.27e'")
rep("const tree=(lx,lz,s)=>{const g=grp(", "const tree=(lx,lz,s)=>{if(TH==='river')try{return put(vToyTree(T,R,s),lx,lz,0,.5*s)}catch(e){console.warn('arbre',e)}const g=grp(")
rep("  const aura=new T.Mesh(new T.CylinderGeometry(1.2,1.5,6,24,1,true),new T.MeshBasicMaterial({color:'#ffe066',transparent:true,opacity:.18,depthWrite:false,side:T.DoubleSide,blending:T.AdditiveBlending}));aura.position.y=3;g.add(aura);",
    "  const aura=new T.Mesh(new T.CylinderGeometry(1.2,1.5,6,24,1,true),new T.MeshBasicMaterial({color:'#ffe066',transparent:true,opacity:.18,depthWrite:false,side:T.DoubleSide,blending:T.AdditiveBlending}));aura.position.y=3;aura.visible=false;g.add(aura);const cc0={x:c.x};try{vGiftFxBuild(T,g,cc0)}catch(e){aura.visible=true}")
rep("P.sc.add(g);P.sx.crys.push({...c,g,aura,dug:0});W3.TR.push([c.x,c.z,.9])", "P.sc.add(g);P.sx.crys.push({...c,g,aura,dug:0,halo:cc0.halo,spk:cc0.spk});W3.TR.push([c.x,c.z,.9])")
rep("X.crys.forEach(c=>{c.aura.material.opacity=.12+Math.sin(t*2+c.x)*.07;c.aura.rotation.y=t;", "X.crys.forEach(c=>{if(c.halo)vGiftFx(c,t);else{c.aura.material.opacity=.12+Math.sin(t*2+c.x)*.07;c.aura.rotation.y=t}")
open(out,'w',encoding='utf-8').write(s);print('ok',len(s))
