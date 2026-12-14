import json
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.worksheet.datavalidation import DataValidation
K=[x['k'] for x in json.load(open('keys.json'))]
D=json.loads(open('dict.js').read()[len('window.BOBO_I18N='):-1].replace('<\\/','</'))
LN={'es':'Español','pt':'Português (Brasil)','ar':'العربية','zh':'中文（简体）','th':'ไทย'}
wb=Workbook();ws=wb.active;ws.title='Lisez-moi'
rows=["Bobo English — fichier de relecture des traductions (version 2026.12.15)","",
"Un onglet par langue. Chaque ligne = un texte du jeu.",
"Colonne B : le texte original en français. Colonne C : la traduction proposée par Claude (à vérifier).",
"Colonne D « Statut » : choisir OK ou À corriger. Colonne E « Correction » : écrire la bonne traduction seulement si besoin.",
"Colonne F : commentaire libre (ton, mot trop difficile pour un enfant de 5-8 ans, etc.).",
"",
"Règles importantes :",
"• Les {} et {0} {1}… sont remplacés par un nombre, un prénom ou un mot. Il faut les garder (on peut changer leur place avec {0} {1}).",
"• Les mots anglais (yes, no, Bobo says, I like…) doivent rester en anglais : c'est ce que l'enfant apprend.",
"• Garder les emojis et les symboles « » · → tels quels.",
"• Public : enfants de 5 à 8 ans. Phrases simples, ton chaleureux, tutoiement.",
"• Les textes de la Zone parents s'adressent aux parents.",
"",
"Une fois rempli, renvoyer le fichier à Chris : les corrections seront intégrées dans l'app."]
for r in rows: ws.append([r])
ws['A1'].font=Font(bold=True,size=14);ws.column_dimensions['A'].width=120
hdr=PatternFill('solid',fgColor='2457D6')
for l,n in LN.items():
  s=wb.create_sheet(l.upper()+' — '+n[:20])
  s.append(['N°','Français (original)',n+' (proposé)','Statut','Correction','Commentaire'])
  for c in s[1]: c.font=Font(bold=True,color='FFFFFF');c.fill=hdr
  dv=DataValidation(type='list',formula1='"OK,À corriger"',allow_blank=True);s.add_data_validation(dv)
  r=2
  for i,k in enumerate(K):
    v=D[l][i]
    if not v: continue
    s.append([i,k,v,'','',''])
    dv.add(f'D{r}');r+=1
  for col,w in zip('ABCDEF',[7,60,60,13,50,35]): s.column_dimensions[col].width=w
  for row in s.iter_rows(min_row=2):
    for c in row[1:3]: c.alignment=Alignment(wrap_text=True,vertical='top')
    if l=='ar': row[2].alignment=Alignment(wrap_text=True,vertical='top',horizontal='right',readingOrder=2)
  s.freeze_panes='B2';s.auto_filter.ref=f'A1:F{r-1}'
  print(l,r-2,'lignes')
wb.save('relecture.xlsx')
