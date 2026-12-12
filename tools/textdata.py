from books import *
parts=re.compile(r'(\w+)\s*=\s*(?:"((?:[^"\\]|\\.)*)"|([^,\)]+))')
tag=re.compile(r'^\[([^\(\]=\s]+)')
rich=re.compile(r'</>|<p=\d+>|<size=[^>]+>|</size>|<b>|</b>|<sprite[^>]*>|<align=[^>]+>|</align>',re.I)
def clean(t):return rich.sub('',t.replace('</><p=','\n<p=')).replace('\\n','\n').replace('\\r','').replace('\\"','"').replace('\u200b','').strip()
def attrib(s):return {k.lower():v or n.strip() for k,v,n in parts.findall(s)}
def parse(script,record=False):
 rows=[];changes={};prev=None;bg='bg_black';cg='';focus='';slots={};cut={};music=None;pictures={};branch={};choices={};gate=None;pending=None;last=None
 def canon(name):return name.replace('$','#').lower().strip()
 for line in script.splitlines():
  line=line.strip()
  if not line:continue
  name='';kind='';body=line
  if line.startswith('['):
   m=tag.match(line)
   if not m:continue
   op=m.group(1).lower()
   if op not in ('name','multiline','decision','predicate','subtitle','sticker','animtext','spellsticker','background','image','charslot','character','charactercutin','playmusic','stopmusic','gridbg','verticalbg','largebg'):continue
   action,_,body=line.partition(']')
   if op in ('name','multiline'):
    name=(action.split('"',2)+[''])[1].strip()
   elif op in ('subtitle','sticker','animtext','spellsticker'):
    if op in ('subtitle','sticker'):body=attrib(action).get('text','')
    kind='caption'
   elif op=='decision':
    a=attrib(action);body=a.get('options','');kind='response';name='博士'
    if body:
     gate=None;last=len(rows)
     choices[last]=[clean(t)for t in body.split(';')]
     pending=a.get('values','1').split(';')
   elif op=='predicate':
    if pending:
     refs=attrib(action).get('references','').split(';')
     gate=None if set(pending)<=set(refs) else [last,[pending.index(v)for v in refs if v in pending]]
    continue
   elif record:continue
   else:
    a=attrib(action)
    if op in ('background','image','largebg','gridbg','verticalbg'):
     pic=a.get('image',a.get('imagegroup','').split('/')[0]).lower().strip()
     if op=='image':
      cg=pic
      if cg:pictures.setdefault(cg,len(rows))
     elif op=='background' or pic:bg=pic or 'bg_black'
    elif op=='character':
     cut={};slots={};focus=''
     n=canon(a.get('name',a.get('name1','')));n2=canon(a.get('name2',''))
     if n and n!='char_empty':slots['l' if n2 else 'm']=n
     if n2 and n2!='char_empty':slots['r']=n2
     if n2:focus={'1':'l','2':'r'}.get(a.get('focus'),'')
    elif op=='charslot':
     side=a.get('slot','').lower()[:1]
     if not side:slots={};focus=''
     else:
      if 'name'in a:
       n=canon(a['name'])
       if n and n!='char_empty':slots[side]=n
       else:slots.pop(side,None)
       focus=''
      if 'focus'in a:focus=a['focus'].lower()[:1]
      if a.get('ato')in ('0','0.0','0.')or a.get('alpha')=='0':slots.pop(side,None)
    elif op=='charactercutin':
     side={'1':'l','2':'r','3':'m'}.get(a.get('widgetid'),'m')
     if a.get('name'):cut[side]=canon(a['name'])
     else:cut.pop(side,None)
    elif op=='playmusic'and a.get('key'):music=[a['key'].lstrip('$').lower(),a.get('intro','').lstrip('$').lower()]
    elif op=='stopmusic':music=None
    continue
  body=clean(body)
  if not body:continue
  pos=len(rows)
  if gate and gate[1]:branch[pos]=gate
  rows.append([name,body,kind])
  if record:continue
  state=[bg,cg,dict(cut or slots) if not cg else {},focus,music]
  if state!=prev:changes[pos]=state;prev=state
 if record:
  return '\n\n'.join((('【选项】'if kind=='response'else ('【回应 '+ '、'.join(str(t+1)for t in branch[j][1])+'】' if j in branch and branch.get(j-1)!=branch[j] else ''))+(n+'　' if n else '')+t)for j,(n,t,kind) in enumerate(rows))
 return dict(lines=rows,changes=changes,pictures={k:min(len(rows)-1,n)for k,n in pictures.items()},choices=choices,branch=branch)
def stage(i,j,f):
 title,wiki=byid[i]['links'][j]
 code=title.partition(' ')[0];part='幕间'
 if ' 'not in title or not re.search('[A-Za-z0-9]',code):
  code='IS'+str(i-31) if 32<=i<=38 else 'ST-'+str(j+1).zfill(2)
 else:title=title.partition(' ')[2]
 if title.endswith(('行动前','行动后')):title,_,part=title.rpartition(' ')
 if 32<=i<=38 or i in (39,40,41):
  part='序章'if not j else '结局 '+str(j)if i!=40 or j<3 else ('剧情' if j==3 else '结局 3')
  if i==41 and j>4:part='特别篇'
 p=S/('[uc]info/'+f+'.txt')
 intro=clean(p.read_text('utf-8-sig'))if p.exists()else ''
 raw=txt(f);scene=parse(raw)
 if not scene['lines']:print('EMPTY',i,j,f)
 return dict(code=code,title=title,part=part,intro=intro,url='https://prts.wiki/w/'+wiki,source=f,**scene)
if __name__=='__main__':
 total=collections.Counter()
 for i in order:
  a=[stage(i,j,f) for j,f in enumerate(books[i])]
  for s in a:
   total.update(dict(lines=len(s['lines']),choices=len(s['choices']),branches=len(s['branch']),pics=len(s['pictures']),intro=int(bool(s['intro']))))
  dump(C/'stages'/f'{i}.json',a)
 print(total,flush=True)
