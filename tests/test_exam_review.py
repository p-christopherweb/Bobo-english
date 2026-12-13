import json,sys,re
src=open(__import__('os').path.join(__import__('os').path.dirname(__file__),'test_decisions.py')).read();exec(src[:src.index('with sync_playwright() as p:')])
with sync_playwright() as p:
  e={'id':'E1','wi':0,'st':'pending','t':0,'items':[{'type':'pick','s':'a ___','en':'cat','a':'cat'},{'type':'pick','s':'a ___','en':'dog','a':'cow'},{'type':'pick','s':'a ___','en':'fish','a':'fish'}]}
  b,pg,errs=P(p,{'kids':[mk('a','Zoe',exams=[e])],'cur':'a'})
  pg.click('#parentBtn');pg.wait_for_timeout(400);q=pg.evaluate("document.querySelector('.lead').innerText");m=re.findall(r'\d+',q);pg.fill('#ga',str(int(m[0])*int(m[1])));pg.click('#go');pg.wait_for_timeout(700)
  pg.evaluate("document.querySelectorAll('details').forEach(d=>d.open=true)")
  for g in ['E1|0|1','E1|1|0','E1|2|1']:
    el=pg.query_selector(f'[data-g="{g}"]');el and el.click();pg.wait_for_timeout(150)
  f=pg.query_selector('[data-fin]');f and f.click();pg.wait_for_timeout(800)
  k=KD(pg)['kids'][0];ex=k['exams'][0]
  print('examen corrigé :',ex.get('score'),'%',ex.get('st'),'| mots à réviser :',k.get('miss'),'| errs',errs)
  pg.goto(base,wait_until='domcontentloaded');pg.wait_for_timeout(800);print('Continuer →',pg.inner_text('#cont').replace('\n',' | '))
  b.close()
