from archive import *
def doc(f):return json.JSONDecoder().raw_decode((T/f).read_text('utf8').split('=',1)[1].strip())[0]
rows=collections.defaultdict(list)
def add(kind,where,index,title,body):
 assert title and body and str(where)
 rows[kind].append([where,index,title,body])
data=doc('retelling.js')
babel=(T/'recap.js').read_text('utf8').split('=',1)[1].strip(';\n ')
data['75']=json.loads(re.sub(r'(?m)^(\s+)(\w+):',r'\1"\2":',babel))
for v,items in data.items():
 for j,r in enumerate(items):add(1,int(v),j,r['title'],'　'.join([r['date'],r['place'],*r['cast'],*r['paragraphs']]))
for v,num in doc('appendices.js').items():
 items=doc('books/extended'+v+'.js')
 assert len(items)==num
 for j,x in enumerate(items):add(5,int(v),j,x[0]+' · '+x[1],x[2])
people=doc('profiles.js');eq=doc('modules.js')
for i,p in enumerate(people):
 n=p['name']
 add(2,i,0,n,'　'.join(filter(None,[*p['aliases'],p['group'],p['role'],p.get('origin'),p.get('race'),*p['bio'],*p['roles'].values(),*[r['text']for r in p['events']],*[r['name']+' '+r['text']for r in p['relations']]])))
 files,records=doc('dossiers/'+p['k']+'.js')if p.get('k')else(p.get('files',[]),p.get('records',[]))
 assert p.get('mc',0)==len(eq.get(n,[]))
 for category,items in [(3,files),(4,records),(6,eq.get(n,[]))]:
  for j,r in enumerate(items):add(category,i,j,n+' · '+r['title'],r['text'])
for k,arr in rows.items():js(T/f'search/scope{k}.js',f'window.CATALOGUE[{k}]',arr)
dump(C/'scopes.json',{k:len(arr)for k,arr in rows.items()})
print([(k,len(arr))for k,arr in rows.items()])

