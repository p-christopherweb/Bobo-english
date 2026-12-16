#!/usr/bin/env python3
"""Remplace le dictionnaire et le moteur de langues dans un index.html déjà traduit.
Usage : python3 update_html.py index.html dict.js runtime.js [sortie]"""
import sys
p,dj,rj=sys.argv[1:4];out=sys.argv[4] if len(sys.argv)>4 else p
s=open(p,encoding='utf-8').read();d=open(dj,encoding='utf-8').read();r=open(rj,encoding='utf-8').read()
a=s.index('<script>window.BOBO_I18N=');b=s.index('</script>',a)
s=s[:a]+'<script>'+d+s[b:]
a=s.index('<script>/* ---------- langues de départ');b=s.index('</script>',a)
s=s[:a]+'<script>'+r+s[b:]
open(out,'w',encoding='utf-8').write(s);print('mis à jour',len(s))
