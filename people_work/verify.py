from people import *
from PIL import Image
items=json.loads((OUT/'people.js').read_text('utf8').split('=',1)[1].strip()[:-1])
names={i['name'] for i in items}
aliases={n for i in items for n in [i['name'],*i['aliases']]}
recap=Path('babel/recap.js').read_text('utf8')
cast=set(y for m in re.findall(r'cast: (\[.*?\])',recap) for y in json.loads(m))
assert not cast-aliases, cast-aliases
roles=0
for i in items:
 for img in [i,i.get('variant')]:
  if not img:continue
  for key in ['portrait','avatar']:
   f=Path('babel')/img[key]
   with Image.open(f) as im:im.load();assert im.height>=80 and im.width>=60
   roles+=1
 for x in i['relations']:assert x['name'] in names,x['name']
 assert len(i['events'])>=2
 assert len(i['bio'])>=2
 assert all(0<=x<23 for x in i['scenes'])
 for key in ('files','records'):
  for a in i[key]:
   assert a['title'] and a['text']
   if key=='records':
    assert len(a['text'])>=3000
    assert not re.search(r'\\n|\{@nickname\}|\[name=',a['text'])
print('Verified',len(items),'profiles,',len(cast),'summary cast labels,',roles,'pictures,',sum(len(i['events']) for i in items),'events,',sum(len(i['relations']) for i in items),'links,',sum(len(i['records']) for i in items),'records,',sum(len(i['files']) for i in items),'files')
print('Total:',sum(f.stat().st_size for f in OUT.glob('*')),'bytes')

