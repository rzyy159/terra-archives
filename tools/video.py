from books import *
import subprocess,imageio_ffmpeg
def one(path):
 out=C/path; out.parent.mkdir(parents=True,exist_ok=True)
 if not out.exists():
  try:
   with u.urlopen('https://torappu.prts.wiki/assets/'+path,timeout=60)as r1:b=r1.read()
   if b'ftyp'in b[:25]:out.write_bytes(b)
   else:return print(path,'not mp4')
  except Exception as e:return print(path,e,flush=True)
 dest=T/path.lower();dest.parent.mkdir(exist_ok=True,parents=True)
 print(path,out.stat().st_size,flush=True)
 if not dest.exists():subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-hide_banner','-loglevel','error','-i',str(out),'-vf','scale=960:-2','-threads','2','-crf','25','-preset','veryfast','-c:v','libx264','-pix_fmt','yuv420p','-movflags','faststart','-c:a','aac','-b:a','96k',str(dest)],check=True)
if __name__=='__main__':
 print(avatar('char_459_tachak'),flush=True)
 for i in [12,13,14,16,10,15,19,97,91,87]:
  for f in books[i]:
   for v in re.findall(r'(?i)\[video\(res="(.*?)"',txt(f)):one(v)

