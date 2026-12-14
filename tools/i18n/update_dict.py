#!/usr/bin/env python3
"""Remet le dictionnaire à jour dans index.html (déjà traduit) après une modification des fichiers tr/*.tsv.
Usage, depuis tools/i18n :  python3 build_dict.py && python3 update_dict.py ../../index.html"""
import sys,re
p=sys.argv[1];s=open(p,encoding='utf-8').read();d=open('dict.js',encoding='utf-8').read()
a=s.index('<script>window.BOBO_I18N=');b=s.index('</script>',a)
s=s[:a]+'<script>'+d+s[b:];open(p,'w',encoding='utf-8').write(s);print('dictionnaire remplacé',len(d))
