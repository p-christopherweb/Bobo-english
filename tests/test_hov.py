exec(open(__import__('os').path.join(__import__('os').path.dirname(__file__),'test_r.py')).read().split('with sync_playwright() as p:')[0])
with sync_playwright() as p:
  b,pg,errs=P(p,{'kids':[mk('a','Luna',nr=1)],'cur':'a','view3d':False,'lastW':'w0'})
  openMode(pg,'yesno');pg.wait_for_timeout(2500)
  pg.evaluate("SAID.length=0")
  pg.mouse.move(10,10,steps=4);pg.wait_for_timeout(300);bx=pg.query_selector('#yes').bounding_box();pg.mouse.move(bx['x']+8,bx['y']+8,steps=8);pg.wait_for_timeout(1500)
  print('hover:',pg.evaluate("SAID"),'| bulle:',pg.inner_text('#bubble')[:30],'| ask:',pg.evaluate("document.querySelector('.ask').innerText"))
  b.close()
