from hd_fetch import *
from archive import js
def install(partial=False):
 file=T/'portraits.js'
 sprites=json.loads(file.read_text('utf8').split('=',1)[1].strip(';\n '))
 bases=set(a[0]for a in sprites)
 overlays=set(a[0]for a in sprites if len(a)>1)
 group=overlays if partial else bases
 ready={p.stem for p in HD.glob('*.webp')}
 assert not group-ready,sorted(group-ready)[:10]
 sizes={}
 for key in group:
  image=HD/(key+'.webp')
  with Image.open(image)as im:
   sizes[key]=im.size
  if key in overlays:assert sizes[key][0]==sizes[key][1],(image,sizes[key])
 for a in sprites:
  if len(a)>1:
   a[6:]=face_extent(a[0],sizes[a[0]],a[2:6])
 assert len(sprites)==9955
 old=C/'v2-backup';old.mkdir(exist_ok=True)
 if not (old/file.name).exists():shutil.copyfile(file,old/file.name)
 for key in group:
  image=HD/(key+'.webp')
  target=pathfor('actors',key)
  if not (old/image.name).exists():
   shutil.copyfile(target,old/image.name)
  elif target.stat().st_size==image.stat().st_size:continue
  tmp=target.with_suffix('.new')
  shutil.copyfile(image,tmp);tmp.replace(target)
 js(C/'corrected.js','window.FIGURES',sprites)
 (C/'corrected.js').replace(file)
 print('Installed',len(group),'of',len(bases),'bases,',len(overlays),'expression groups.',flush=True)
 if not partial:
  print('Size stats',collections.Counter(sizes.values()).most_common(5))
  print('Improved',sum(Image.open(old/(k+'.webp')).width<w for k,(w,h)in sizes.items()))
if __name__=='__main__':install('partial'in sys.argv)
