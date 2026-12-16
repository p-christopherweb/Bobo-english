import json,re,glob,sys
K=[x['k'] for x in json.load(open('keys.json' if __import__('os').path.exists('keys.json') else 'keys_frozen.json'))]
L=['es','pt','ar','zh','th'];T={l:['']*len(K) for l in L}
seen=set();probs=[]
files=sorted(glob.glob('tr/c*.tsv'))+['tr/fix.tsv']+sorted(glob.glob('tr/rev*.tsv'))+sorted(glob.glob('tr/z*.tsv'))
for f in files:
  for ln,line in enumerate(open(f,encoding='utf-8')):
    line=line.rstrip('\n')
    if not line.strip():continue
    p=line.split('\t')
    if len(p)!=6: probs.append(f'{f}:{ln+1} colonnes={len(p)}');continue
    i=int(p[0]);seen.add(i)
    for l,v in zip(L,p[1:]):
      if v=='=':continue
      T[l][i]='' if v.strip()=='-' else v
missing=[i for i in range(len(K)) if i not in seen]
# contrôle des {} 
for i,k in enumerate(K):
  n=k.count('{}')
  for l in L:
    v=T[l][i]
    if not v:continue
    ph=re.findall(r'\{(\d?)(?:\|[^|}]*\|[^}]*)?\}',v)
    if re.search(r'\{\|',v): probs.append(f'{i} {l} pluriel sans numéro: {v}')
    if any(x=='' for x in ph) and any(x!='' for x in ph): probs.append(f'{i} {l} mélange {{}} et {{n}}: {v}')
    elif all(x=='' for x in ph) and len(ph)!=n and n>0: probs.append(f'{i} {l} {len(ph)}/{n} {{}}: {k} => {v}')
    elif any(x!='' and int(x)>=n for x in ph): probs.append(f'{i} {l} indice hors plage: {v}')
    if n==0 and ph: probs.append(f'{i} {l} {{}} en trop: {v}')
print('clés',len(K),'manquantes',missing[:20],len(missing))
print('\n'.join(probs[:60]),len(probs))
d={'keys':K}
for l in L:d[l]=T[l]
js=json.dumps(d,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
open('dict.js','w').write('window.BOBO_I18N='+js+';')
print('dict.js',len(js.encode()),'octets')
