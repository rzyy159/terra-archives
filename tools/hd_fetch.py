from resources import *
import shutil
HD=C/'native'
def data():
 inv=read(C/'inventory.json')
 sprites=json.loads((T/'portraits.js').read_text('utf8').split('=',1)[1].strip(';\n '))
 bases={a[0] for a in sprites if len(a)>1}
 return sorted((inv['actors']|inv['extra']).items(),key=lambda kv:(kv[0]not in bases,'mizuki'not in kv[1]))
def fetch_image(item):
 key,rel=item
 path=C/rel;dest=HD/(key+'.webp')
 try:
  if not dest.exists():
   if not path.exists():
    with u.urlopen('https://torappu.prts.wiki/assets/'+p.quote(rel),timeout=24) as resp:b=resp.read()
    if b[:8]!=b'\x89PNG\r\n\x1a\n':raise ValueError('invalid png')
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_bytes(b)
    time.sleep(.18)
   with Image.open(path) as im:
    im.load()
    im.save(dest.with_suffix('.tmp'),format='WEBP',quality=96,method=3)
    dest.with_suffix('.tmp').replace(dest)
  with Image.open(dest) as im:return key,*im.size
 except Exception as exc:return key,str(exc)
if __name__=='__main__':
 HD.mkdir(exist_ok=True)
 items=data()
 todo=[x for x in items if not (HD/(x[0]+'.webp')).exists()]
 print(len(todo),'of',len(items),flush=True)
 with cf.ThreadPoolExecutor(6)as pool,(C/'hd.log').open('w',encoding='utf8')as log:
  for j,task in enumerate(cf.as_completed([pool.submit(fetch_image,x)for x in todo])):
   a=task.result()
   print(*a,file=log,flush=True)
   if j%300==0:print(j,a,flush=True)
 print('ready',len(list(HD.glob('*.webp'))),flush=True)
