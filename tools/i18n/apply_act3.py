"""2026.12.27h — contraste robuste (sans :has / light-dark), bilan, version dans l'espace parents. Après apply_act2.py."""
import sys,os,re
H=os.path.dirname(os.path.abspath(__file__))
src,out=sys.argv[1:3]
s=open(src,encoding='utf-8').read()
def rep(a,b,n=1):
    global s
    c=s.count(a);assert c==n,(c,a[:90]);s=s.replace(a,b)
# 1) sélecteurs :has() de nos feuilles → classes posées par JS
for a,b in [('.panel:has(.vq)','.panel.pvq'),('.panel:has(.end)','.panel.pend'),('main:has(.vq)','main.mvq'),('main:has(.end)','main.mend'),('body:has(.panel .end)','body.endv')]:
    assert a in s,a; s=s.replace(a,b)
assert ':has(' not in s, [s[m.start()-40:m.start()+30] for m in re.finditer(r':has\(',s)][:3]
# 2) repli si light-dark() n'existe pas : valeurs claires des jetons :root
css=''.join(re.findall(r'<style[^>]*>(.*?)</style>',s,re.S))
def first(v):
    i=v.find('light-dark(')
    while i>=0:
        j=i+11;d=1;k=j;comma=None
        while d:
            ch=v[k]
            if ch=='(':d+=1
            elif ch==')':d-=1
            elif ch==',' and d==1 and comma is None:comma=k
            k+=1
        v=v[:i]+v[j:comma].strip()+v[k:];i=v.find('light-dark(')
    return v
decl=[]
for body in re.findall(r':root\{([^{}]*)\}',css):
    for d in body.split(';'):
        if 'light-dark(' in d and d.strip().startswith('--'): decl.append(first(d.strip()))
FB='@supports not (color:light-dark(red,red)){:root{color-scheme:light;'+';'.join(decl)+'}}\n'
CSS=open(os.path.join(H,'act3.css'),encoding='utf-8').read()
rep("/* 2026.12.27b : boutons du monde 3D", FB+CSS+"\n/* 2026.12.27b : boutons du monde 3D")
# 3) classes posées par JS (observateur sur le panneau)
JS=r"""function creamSync(){try{const p=panel;if(!p)return;const q=!!p.querySelector('.vq'),e=!!p.querySelector('.end');p.classList.toggle('pvq',q);p.classList.toggle('pend',e);const m=p.closest('main');if(m){m.classList.toggle('mvq',q);m.classList.toggle('mend',e)}document.body.classList.toggle('endv',e||q)}catch(_){}}
try{new MutationObserver(creamSync).observe(panel,{childList:true})}catch(_){}
function webInfo(){const m=navigator.userAgent.match(/Chrome\/(\d+)/);const sup=(f)=>{try{return f()}catch(_){return false}};
  const hs=sup(()=>CSS.supports('selector(:has(a))')),ld=sup(()=>CSS.supports('color','light-dark(red,red)'));
  return (m?'moteur Chrome '+m[1]:'moteur web inconnu')+(hs&&ld?'':' · repli couleurs actif')}
"""
rep("function vilPlay(id){", JS+"function vilPlay(id){")
rep('<p style="margin:-.4em 0 .6em;font-size:12px;opacity:.55">Version ${APPV} · ',
    '<p class="verbadge">🔖 Version <b>${APPV}</b><small>${webInfo()}</small></p><p style="margin:0 0 .6em;font-size:12px;opacity:.7">')
rep("const APPV='2026.12.27g'","const APPV='2026.12.27h'")
open(out,'w',encoding='utf-8').write(s);print('ok',len(s),'repli',len(decl),'jetons')
