from resources import *
data=read(C/'figs.json')
for raw in read(C/'unknown.json'):
 if '$'not in raw:continue
 name=raw.split('$')[0].lower()
 base=name.partition('#')[0]
 if base in data:continue
 a=fig(base) or [base+'/'+base]
 test=render('actors',cid(a[0]),'avg/characters/'+a[0]+'.png')
 if test!='ok':
  if base not in data:
   print(base,test,flush=True)
   for variant in [base,base+'_1',base.replace('_1','')]:
    if render('actors',cid(a[0]),'avg/characters/'+variant+'.png')=='ok':data[base]=a;break
  continue
 if len(a)>1:render('faces',cid(a[1]),'avg/characters/'+a[1]+'.png')
 data[base]=a
dump(C/'figs.json',data)

