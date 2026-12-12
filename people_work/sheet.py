from pictures import *
from PIL import Image,ImageDraw
def npcimg(n):
 f=D/npcname(npcs[n])
 if not f.exists():f=f.with_name(f.name.replace('-1$','$'))
 return f
def openim(f):
 im=Image.open(f).convert('RGBA');return im.crop(im.getbbox())
if __name__=='__main__':
 out=Image.new('RGB',(7*152,3*340),'#929197')
 draw=ImageDraw.Draw(out)
 for i,n in enumerate(npcs):
  f=npcimg(n)
  im=openim(f)
  im.thumbnail((145,310));x=i%7*152;y=i//7*340
  out.paste(im,(x,y),im)
  draw.text((x,y+317),f'{npcs[n]}-{im.width}x{im.height}',fill='black')
 out.save(D/'proof.jpg',quality=92)
