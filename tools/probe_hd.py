from resources import *
def probe(item):
 g,key=item
 path=read(C/'inventory.json')[g][key]
 b=get(C/path,'https://torappu.prts.wiki/assets/'+p.quote(path),timeout=20)
 if b:print(path,Image.open(C/path).size,Image.open(pathfor(g,key)).size,flush=True)
a=read(C/'inventory.json')
batch(probe,[(g,k)for g in ['actors','faces','bg','cg']for k in (list(a[g])[:3]+[k for k,v in a[g].items()if 'mizukisummer'in v][:2])],4)
