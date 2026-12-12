from resources import *
def skin(item):
 key,art=item;f=C/'skin'/art
 if not f.exists():
  b=get(f,media(art),silent=True)
  if not b:return None
 out=pathfor('actors',cid(key))
 im=Image.open(f);im.save(out,'WEBP',quality=96,method=3)
 return key
todo=[('avg_npc_%d_1#%d#1'%(n,j),'Avg_avg_npc_%d_1-%d$1.png'%(n,j))for n,g in [(598,10),(604,7)]for j in range(1,g+1)]
names=read(C/'figs.json')
for key in batch(skin,todo,3):
 if key:
  names[key]=[key]
  names.setdefault(key.partition('#')[0],[key])
print([(k,k in names)for k,v in todo])
dump(C/'figs.json',names)
