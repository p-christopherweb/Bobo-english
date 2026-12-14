import re,json
exec(open('extract3.py').read().split("ks={}")[0])
K=json.load(open('keys.json'));have={x['k'] for x in K}
cand=set()
for m in re.finditer(r"'((?:[^'\\\n]|\\.){2,})'|\"((?:[^\"\\\n]|\\.){2,})\"",js):
  t=(m.group(1) or m.group(2) or '').replace("\\'","'").replace('\\"','"')
  for seg in (re.split(r'<[^>]*>',t) if '<' in t else [t]):
    seg=re.sub(r'\s+',' ',seg).strip()
    if seg and not re.fullmatch(r'[\W\d_]+',seg) and '${' not in seg and isfr(seg) and seg not in have: cand.add(seg)
# concat 'a'+x  (fin) et x+'b' (début)
for m in re.finditer(r"'((?:[^'\\\n]|\\.){2,})'\s*\+\s*[A-Za-z_$][\w$.()\[\]]*(?:\s*\+\s*'((?:[^'\\\n]|\\.)*)')?",js):
  a=m.group(1).replace("\\'","'");b=(m.group(2) or '').replace("\\'","'")
  k=(a+'{}'+b).strip()
  if '<' not in k and isfr(k.replace('{}',' ')) and k not in have: cand.add(k)
cand=sorted(cand)
print(len(cand))
for c in cand:print(repr(c))
json.dump(cand,open('cand4.json','w'),ensure_ascii=False)
