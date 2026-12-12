from pathlib import Path
import zipfile,hashlib,json
apk=Path('泰拉档案馆-典藏版.apk')
zip_pc=Path('泰拉档案馆-典藏版-电脑版.zip')
def index(z,root):
 return {f.filename.removeprefix(root):(f.file_size,f.CRC)for f in z.infolist() if f.filename.startswith(root)}
with zipfile.ZipFile(apk)as a,zipfile.ZipFile(zip_pc)as z:
 left=index(a,'assets/')
 right=index(z,'terra/')
 diff=[k for k in set(left)|set(right) if left.get(k)!=right.get(k)]
 assert not diff,diff[:8]
 assert set(left)=={f.relative_to('terra').as_posix() for f in Path('terra').rglob('*') if f.is_file()and not any(k.startswith('.')for k in f.parts)}
 assert z.testzip()is None and a.testzip()is None
 for filename in ['index.html','engine.js','shelves.js','reader.js','library.js','terra.css','retelling.js','recap.js','read.html','appendices.js','modules.js',*[f'search/scope{i}.js'for i in range(1,7)]]:
  assert a.read('assets/'+filename)==z.read('terra/'+filename)==(Path('terra')/filename).read_bytes()
 assert z.read('terra/profiles.js')==Path('terra/profiles.js').read_bytes()
 assert a.read('assets/profiles.js')==Path('terra/profiles.js').read_bytes()
 for fn in ['打开时间轴.html','典藏版使用说明.txt','人物关系速查.html','立绘校准报告.html','逐篇验收清单.html','逐篇验收清单.csv']:
  assert z.read(fn)==Path(fn).read_bytes()
 print('All',len(left),'assets match',sum(v[0]for v in left.values()),'bytes')
 print('PC extras',[n for n in z.namelist()if not n.startswith('terra/')])
profiles=json.loads(Path('terra/profiles.js').read_text('utf8').split('=',1)[1].strip(';\n '))
assert len(profiles)==len({p["name"]for p in profiles}) and sum(bool(d.get('isOperator'))for d in profiles)==446
assert next(p for p in profiles if p['name']=='Pith')['fc']==5
log=[]
for f in [apk,zip_pc]:
 with f.open('rb')as inp:
  h=hashlib.file_digest(inp,'sha256').hexdigest()
 log.append(h+'  '+f.name)
 print(f,f.stat().st_size,h)
Path('典藏版-SHA256.txt').write_text('\n'.join(log)+'\n','utf8')
