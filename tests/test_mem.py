exec(open(__import__('os').path.join(__import__('os').path.dirname(__file__),'test_r.py')).read().split('with sync_playwright() as p:')[0])
AN={'cat':'🐱','dog':'🐶','bird':'🐦','fish':'🐟','horse':'🐴','cow':'🐮','pig':'🐷','lion':'🦁','frog':'🐸','rabbit':'🐰'}
def play(pg,misses):
  cards=pg.evaluate("[...document.querySelectorAll('.mc')].map(b=>b.querySelector('.mfr').innerText.trim())")
  key=[]
  for c in cards:
    k=None
    for w,e in AN.items():
      if c.lower()==w or e in c: k=w
    key.append(k)
  groups={}
  for i,k in enumerate(key):groups.setdefault(k,[]).append(i)
  pairs=list(groups.values())
  m=0
  while m<misses:
    a,b=pairs[0][0],pairs[1][0]
    pg.click(f'.mc[data-i="{a}"]');pg.wait_for_timeout(350);pg.click(f'.mc[data-i="{b}"]');pg.wait_for_timeout(1500);m+=1
  for pr in pairs:
    pg.click(f'.mc[data-i="{pr[0]}"]');pg.wait_for_timeout(350);pg.click(f'.mc[data-i="{pr[1]}"]');pg.wait_for_timeout(1300)
  pg.wait_for_timeout(2500)
  return pg.evaluate("(document.querySelector('.end h2')||{}).innerText||'(pas fini)'").replace('\n',' '),len(pg.query_selector_all('.bigstars .on'))
with sync_playwright() as p:
  for miss in [2,0]:
    b,pg,errs=P(p,{'kids':[mk('a','Luna')],'cur':'a','view3d':False,'lastW':'w0'})
    openMode(pg,'memory');print(f'Memory avec {miss} paires ratées →',play(pg,miss),'errs',errs);b.close()
