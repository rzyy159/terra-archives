from archive import *
for group in range(12):
 a=[]
 for i in list(books)[10*group:10*(group+1)]:
  rows=[]
  for s in read(C/'stages'/f'{i}.json'):
   rows.append([s['code']+' '+s['title'],[gameplain((n+'　' if n else '')+t)for n,t,r in s['lines']]])
  a.append([i,rows])
 js(T/'search'/f'{group}.js',f'window.SEARCHTEXT[{group}]',a)
