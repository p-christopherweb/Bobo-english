import re,json,sys
s=open('../../index.html').read()
i=s.index('<script>');pre=s[:i];js=s[i:]
FR=re.compile(r"[éèêàçùôîûëïœÉÈÀÇ]|\b(le|la|les|des|du|un|une|ton|ta|tes|tu|toi|pour|avec|est|et|sur|dans|pas|plus|au|aux|ou|ce|cette|il|elle|nous|vous|on|qui|que|mon|ma|mes|son|sa|ses|par|en)\b",re.I)
def lits(code):
  out=[]
  # template literals (rough, nested-safe enough by scanning)
  k=0;n=len(code)
  while k<n:
    c=code[k]
    if c in "'\"":
      j=k+1;buf=''
      while j<n and code[j]!=c:
        if code[j]=='\\': buf+=code[j:j+2];j+=2;continue
        if code[j]=='\n':break
        buf+=code[j];j+=1
      out.append(('s',buf));k=j+1;continue
    if c=='`':
      j=k+1;buf='';depth=0
      while j<n:
        if code[j]=='\\': buf+=code[j:j+2];j+=2;continue
        if code[j]=='$' and code[j+1:j+2]=='{':
          # skip balanced
          d=1;j+=2;start=j
          while j<n and d:
            if code[j]=='{':d+=1
            elif code[j]=='}':d-=1
            elif code[j]=='`':
              # nested template: skip it
              j2=j+1
              while j2<n and code[j2]!='`':
                if code[j2]=='\\':j2+=1
                j2+=1
              # recurse later
              out.extend(lits(code[j:j2+1]))
              j=j2
            j+=1
          buf+='\x00';continue
        if code[j]=='`':break
        buf+=code[j];j+=1
      out.append(('t',buf));k=j+1;continue
    if c=='/' and code[k+1:k+2]=='/' : 
      j=code.find('\n',k);k=j if j>0 else n;continue
    if c=='/' and code[k+1:k+2]=='*':
      j=code.find('*/',k);k=j+2;continue
    k+=1
  return out
L=lits(js)
keys={}
def add(t,src):
  t=re.sub(r'\s+',' ',t).strip()
  if not t or not FR.search(t.replace('\x00',' ')):return
  if re.fullmatch(r'[\W\d\x00_]+',t):return
  keys.setdefault(t,src)
for kind,v in L:
  v=v.replace("\\'","'").replace('\\"','"').replace('\\n',' ')
  if '<' in v:
    for seg in re.split(r'<[^>]*>',v): add(seg,kind)
  else: add(v,kind)
print(len(L),'literals',len(keys),'keys',sum(len(k) for k in keys),'chars')
json.dump(keys,open('keys_raw.json','w'),ensure_ascii=False,indent=0)
