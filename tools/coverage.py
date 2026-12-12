"""Build a line-by-line source inventory without copying story text."""
from archive import *
import csv
def doc(f):return json.JSONDecoder().raw_decode((T/f).read_text('utf8').split('=',1)[1].strip())[0]
index={}
def add(x,c,t,d=''):
 assert x not in index,(x,c)
 index[x]=[c,t,d]
for i,paths in books.items():
 for j,x in enumerate(paths):add(x,'正文',byid[i]['name'],f'terra/read.html?id={i}&s={j}&l=0')
for v in doc('appendices.js'):
 for j,row in enumerate(doc(f'books/extended{v}.js')):
  if len(row)==5:add(row[4],row[0],byid[int(v)]['name']+' / '+row[1],f'terra/read.html?id={v}&page=supp&entry={j}')
for k,n in roster.items():
 for g in hb[k]['handbookAvgList']:
  for a in g['avgList']:add(a['storyTxt'],'干员密录',n+' / '+g['storySetName'],'terra/read.html?id=2&person='+p.quote(n))
audit=read(C/'supplement-audit.json')
for k,label in [('empty','无可提取对白'),('control','参考、控制或测试')]:
 for x in audit[k]:add(x,label,'')
for x in audit['video']:
 path=re.search('(?i)video/[^"]+?mp4',txt(x))[0].lower()
 i=next(i for i,paths in books.items()if paths[0].split('/')[1]==path.split('/')[1])
 ok=(T/path).is_file()
 add(x,'活动开场' if ok else '开场片源未取得',byid[i]['name']+' / '+path,'terra/'+path if ok else '')
files={x.relative_to(S).as_posix()[:-4] for x in S.rglob('*.txt')if '[uc]' not in str(x)}
for x in sorted(files-set(index)):
 if x.startswith('obt/record/'):add(x,'行动记录',x.split('/')[2])
 elif x.startswith('obt/rogue/'):add(x,dict(month='月度记录',endbook='结局后记',challenge='挑战记录')[Path(x).name.split('_')[0]],x.split('/')[2])
assert set(index)==files,(sorted(files-set(index))[:5],list(set(index)-files)[:5])
with Path('典藏版脚本核对表.csv').open('w',encoding='utf-8-sig',newline='')as f:
 w=csv.writer(f)
 w.writerow(['国服脚本路径','归类','篇章或条目','入口'])
 for name,entry in sorted(index.items()):w.writerow([name,*entry])
print(len(files),'checked. Non-NONE entries:',len(named),set(named)-set(x['name']for x in catalog))
print(collections.Counter(y[0]for y in index.values()).most_common(18))
