from sheet import *
# Facial rectangles on the 7-column inspection grid in sheet.py, measured by hand.
faces=[(79,18,27),(77,36,54),(78,23,42),(67,29,44),(39,25,63),(64,24,59),(71,18,31),(64,27,34),(103,22,39),(74,27,28),(87,21,38),(77,36,65),(101,25,42),(67,27,41),(61,25,39),(62,29,50),(67,19,30),(72,35,29),(68,16,29),(102,29,45),(44,44,66)]
def render():
 art={}
 nmap={n:n for n in npcs if n not in ['阿米娅','曼弗雷德幼','奥达幼']}
 items={**nmap, **chars}
 for n,k in items.items():
  slug=k[5:] if k.startswith('char_') else f'npc_{npcs[n]}'
  dest=OUT/(slug+'.webp');avadest=OUT/(slug+'_face.webp')
  if n in nmap:
   f=npcimg(n)
   im=openim(f)
   x,y,w=faces[list(npcs).index(n)]
   factor=1/min(145/im.width,310/im.height,1)
   box=[round(z*factor) for z in [x-w/2,y-w*.45,x+w/2,y+w*.55]]
   avatar=im.crop(box)
  else:
   f=D/('立绘_'+n+'_1.png')
   im=openim(f)
   avatar=Image.open(D/('头像_'+n+'.png')).convert('RGBA')
  im.thumbnail((1000,1350),Image.Resampling.LANCZOS)
  avatar.thumbnail((192,192),Image.Resampling.LANCZOS)
  if not avadest.exists() or n in nmap:
   avatar.save(avadest,'WEBP',quality=94,method=4)
  if not dest.exists():im.save(dest,'WEBP',quality=91,method=4)
  art[n]=dict(avatar='people/'+avadest.name,portrait='people/'+dest.name,artSource=media(f.name))
 (D/'art.json').write_text(json.dumps(art,ensure_ascii=False),'utf8')
 print(len(items),list(items))
def inspect():
 imgs=json.loads((D/'art.json').read_text('utf8'))
 out=Image.new('RGB',(7*126,5*126),'#3d4a59')
 for i,a in enumerate(imgs.values()):
  im=Image.open('babel/'+a['avatar']).convert('RGBA').resize((120,120));x=i%7*126;y=i//7*126
  out.paste(im,(x,y),im)
 out.save(D/'thumb.jpg',quality=93)
if __name__=='__main__':render();inspect()
