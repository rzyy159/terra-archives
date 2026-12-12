from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED,ZIP_STORED
T=Path('terra')
target=Path('泰拉档案馆-典藏版-电脑版.zip')
tmp=Path('cache/desktop.part')
with ZipFile(tmp,'w')as z:
 for f in sorted(T.rglob('*')):
  if f.is_file()and not any(x.startswith('.') for x in f.parts):
   z.write(f,f.as_posix(),compress_type=ZIP_DEFLATED if f.suffix in ['.html','.js','.css','.txt','.svg','.json']else ZIP_STORED)
 print('assets',len(z.filelist),flush=True)
 for n in ['打开时间轴.html','典藏版使用说明.txt','人物关系速查.html','立绘校准报告.html','逐篇验收清单.html','逐篇验收清单.csv']:
  z.write(n,n,compress_type=ZIP_DEFLATED)
with ZipFile(tmp)as z:
 assert z.testzip() is None
tmp.replace(target)
print(target,target.stat().st_size)
