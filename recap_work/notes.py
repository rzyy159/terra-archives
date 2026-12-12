import urllib.request as u,urllib.parse as p,json,pathlib,concurrent.futures as cf,time,html,re
D=pathlib.Path('recap_work')
urls=json.load(open('src/catalog.json',encoding='utf8'))['items'][0]['links']
def parse(tup):
 i,(_,url)=tup
 f=D/f'{i}.txt'
 if not f.exists():
  time.sleep(0.32)
  for host in ('prts.wiki','m.prts.wiki'):
   try:
    htmls=u.urlopen('https://'+host+'/w/'+p.quote(url),timeout=15).read().decode()
    start=max(htmls.find('[HEADER'),htmls.find('[header'))
    if start<0:start=htmls.find('[Dialog]')
    end=htmls.find('</',start)
    content=html.unescape(htmls[start:end])
    text=re.sub(r'\[name="([^"]+)".*?\]',r'\1 ',content,flags=re.I)
    text=re.sub(r'\[.*?\]','',text)
    text='\n'.join([s.strip() for s in text.splitlines() if s.strip()])
    if len(text)>10:
     f.write_text(text,'utf8');break
   except Exception as e:print(e,flush=True)
 print(i,f.exists() and f.stat().st_size,flush=True)
with cf.ThreadPoolExecutor(3) as e:list(e.map(parse,enumerate(urls)))
