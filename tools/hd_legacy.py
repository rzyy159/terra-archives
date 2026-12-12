from hd_fetch import *
inv=dict(data())
names={cid(v[0]):v[0]for v in read(C/'figs.json').values() if cid(v[0]) not in inv}
for k,v in names.items():
 if '#' in v:
  f=C/'skin'/('Avg_'+v.replace('#','-',1).replace('#','$')+'.png')
  with Image.open(f) as im:
   print(v,im.size)
   im.save(HD/(k+'.webp'),'WEBP',quality=96,method=3)
 else:
  print(v,fetch_image((k,'avg/characters/'+v+'.png')))
