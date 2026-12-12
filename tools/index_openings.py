from openings import *
from archive import js
files={}
for path in paths:
 i=next(k for k,l in books.items()if l[0].split('/')[1]==path.split('/')[1])
 if (T/path).is_file():
  subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-nostdin','-loglevel','error','-xerror','-i',str(T/path),'-f','null','-'],check=True)
  files[i]=path
js(T/'openings.js','window.OPENINGS',files)
print(len(files),files,flush=True)
