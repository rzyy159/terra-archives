from archive import *
data={}
ppl=json.loads((T/'profiles.js').read_text('utf8').split('=',1)[1].strip(';\n '))
names={a for p1 in ppl for a in [p1['name'],*p1['aliases']]}
for f in sorted(Path('tools/recaps').glob('*.txt')):
 for line in f.read_text('utf-8-sig').splitlines():
  if not line.strip():continue
  a,b,title,cast,text=line.split('|')
  i,j=int(a),int(b)
  t=byid[i]
  assert 0<=j<len(books[i]),(i,j)
  for name in cast.split():
   assert name in names,('missing recap person',name,i)
  data.setdefault(i,[]).append(dict(date=t['date'],place=t['place'],title=title,stage=j,cast=cast.split(),paragraphs=text.split('~')))
for i,rows in data.items():
 rows.sort(key=lambda x:x['stage'])
 assert len({v['stage']for v in rows})==len(rows)
print(len(data),'books',sum(len(x)for x in data.values()),'sections',sum(len(re.findall('[一-龥]',s))for v in data.values()for r in v for s in r['paragraphs']),'zh chars')
js(T/'retelling.js','window.LONGFORM',data)
babel=(T/'recap.js').read_text('utf8').split('=',1)[1].strip(';\n ')
data[75]=json.loads(re.sub(r'(?m)^(\s+)(\w+):',r'\1"\2":',babel))
canonical={a:p for p in ppl for a in [p['name'],*p['aliases']]}
assert set(data)==set(byid)
search={}
for i,sections in data.items():
 words=set()
 for r in sections:
  words.add(r['title'])
  for n in r['cast']+[n for n,_ in byid[i]['cast']]:
   person=canonical[n]
   words.update([person['name'],*person['aliases']])
 search[i]=' '.join(sorted(words))
page=T/'index.html';s=page.read_text('utf8')
key='const recapKeywords='
if key in s:s=s[:s.index(key)]+s[s.index('const searchMap='):]
s=s.replace('const searchMap=',key+json.dumps(search,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')+';\nconst searchMap=').replace('[e.id,[e.name,e.date','[e.id,[recapKeywords[e.id],e.name,e.date')
page.write_text(s,'utf8')
dump(C/'retell-count.json',{i:sum(len(re.findall('[一-龥]',s))for r in rows for s in r['paragraphs'])for i,rows in data.items()})
dump(C/'recap-sections.json',{i:len(rows)for i,rows in data.items()})
print('Including Babel',len(data),sum(len(rows)for rows in data.values()),sum(read(C/'retell-count.json').values()))
