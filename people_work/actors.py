from fetch import *
from collections import Counter,defaultdict
s='\n'.join(Path(f'cache/{n}.txt').read_text('utf8') for n in range(23))
def actors():
 names=defaultdict(Counter);slots={};focus='none'
 for x in s.splitlines():
  if x.lower().startswith('[charslot'):
   d=dict(re.findall(r'(\w+)\s*=\s*"([^"]+)"',x))
   if not d:slots={};focus='none'
   def key(k):return d.get(k,'none')[0]
   if 'name' in d:slots[key('slot')]=d['name'].split('#')[0].split('$')[0]
   if 'focus' in d:focus=key('focus')
  if x.startswith('[name=') and focus in slots:
   n=x.split('"')[1]
   names[n][slots[focus]]+=1
 return names
if __name__=='__main__':
 for n,a in actors().items():
  print(n,','.join(k+':'+str(v) for k,v in a.most_common(3)))
