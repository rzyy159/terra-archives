from source import *
from PIL import Image,ImageDraw
def sheet(name,files,col=5,w=214,h=126):
 im=Image.new('RGB',(col*w,((len(files)+col-1)//col)*h),'#222534')
 d=ImageDraw.Draw(im)
 for i,(label,f) in enumerate(files):
  img=Image.open(f)
  img.thumbnail((w,h))
  x=i%col*w;y=i//col*h;im.paste(img,(x+(w-img.width)//2,y),img if img.mode=='RGBA' else None)
  d.text((x+4,y+3),label,stroke_width=2,stroke_fill='black')
 im.save(C/(name+'.jpg'),quality=88)
if __name__=='__main__':sheet('cg',[(f.stem,f) for f in sorted((C/'cg').glob('*.png'))])
