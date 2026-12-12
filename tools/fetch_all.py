from source import *
import zipfile,shutil
dest=C/'cn'
z=C/'cn.zip'
if not z.exists():
 part=C/'cn.tmp'
 with u.urlopen('https://codeload.github.com/Kengxxiao/ArknightsGameData/zip/refs/heads/master',timeout=130) as r,part.open('wb') as out:
  print('reading',r.status,flush=True)
  shutil.copyfileobj(r,out,512*1024)
 part.replace(z)
with zipfile.ZipFile(z) as repo:
 files=[]
 for x in repo.namelist():
  name=x.partition('/zh_CN/gamedata/')[2]
  if not name or name.endswith('/') or '..' in name or not name.startswith(('story/','excel/')):continue
  f=dest/name
  if not f.resolve().is_relative_to(dest.resolve()):raise ValueError(x)
  files.append(f)
  if not f.exists():
   f.parent.mkdir(exist_ok=True,parents=True)
   f.write_bytes(repo.read(x))
 print('CN',len(files),'from',z.stat().st_size)

