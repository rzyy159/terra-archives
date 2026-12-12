from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED, ZIP_STORED
import hashlib
root=Path(__file__).resolve().parent.parent
source=root/'babel'
files={f.relative_to(source).as_posix():f for f in source.rglob('*') if f.is_file()}
files['使用说明.txt']=root/'巴别塔使用说明.txt'
dest=root/'泰拉档案馆-巴别塔-电脑版.zip'
with ZipFile(dest,'w') as out:
 for name,f in sorted(files.items()):
  out.write(f,name,ZIP_STORED if f.suffix in ('.webp','.mp3') else ZIP_DEFLATED)
with ZipFile(dest) as out:
 assert out.testzip() is None and set(out.namelist())==set(files)
 for name,f in files.items():assert out.read(name)==f.read_bytes(),name
print(dest.name, len(files), 'files OK,',dest.stat().st_size,'bytes',hashlib.sha256(dest.read_bytes()).hexdigest())
