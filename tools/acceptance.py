from books import *
from playwright.sync_api import sync_playwright
with sync_playwright()as p:
 b=p.chromium.launch(channel='msedge',headless=True)
 page=b.new_page(viewport=dict(width=390,height=840),is_mobile=True,has_touch=True)
 errors=[]
 page.on('pageerror',lambda e:errors.append(str(e)[:120]))
 page.on('requestfailed',lambda r:errors.append(r.url[-80:])if 'ERR_ABORTED'not in r.failure else None)
 page.on('request',lambda r:errors.append(r.url[:66])if r.url.startswith('http')else None)
 page.set_default_timeout(8500)
 page.goto(Path('逐篇验收清单.html').resolve().as_uri())
 assert page.locator('tbody tr:visible').count()==116
 assert page.locator('a[href*="page=recap"]').count()==116
 page.select_option('#kind','主线')
 assert page.locator('tbody tr:visible').count()==18
 page.fill('#q','黑暗时代')
 assert page.locator('tbody tr:visible').count()==2
 page.locator('tbody tr:visible a').first.click()
 page.wait_for_selector('.heroBody')
 ev=page.evaluate
 print(ev('book.name'))
 print(ev("""async()=>{
 const ps=people.filter(p=>p.k);
 for(let j=0;j<ps.length;j+=15)
 await Promise.all(ps.slice(j,j+15).map(p=>loadFile('dossiers/'+p.k+'.js')));
 await loadFile('modules.js');
 let files=0,records=0,issues=[],events=0,modules=0;
 for(const p of people){
  cmd.person(p.i);
  for(const k of (p.mc?[0,1,2,3,4,5,6]:[0,1,2,3,4,5])){
   cmd.bio(p.i,k);
   const c=$('bioContent');
   if(k===6){const m=c.querySelectorAll('details').length;modules+=m;if(m!==p.mc)issues.push([p.name,k,m])}
   if(k===1)events+=c.querySelectorAll('.event').length;
   if(k===3||k===4){
    let n=c.querySelectorAll('summary').length;
    if(k===3)files+=n;else records+=n;
    if(p.k&&n!==(k===3?p.fc:p.rc))issues.push([p.name,k,n]);
   }
  }
  cmd.dismiss()
 }
 if(modules!==921||files!==3862||records!==403||issues.length)throw new Error(JSON.stringify(issues.slice(0,6)));
 return [people.length,ps.length,files,records,events,modules,issues.slice(0,5)]
}"""),flush=True)
 ev('cmd.tab("recap");cmd.sections()')
 assert page.locator('.brief').count()>0
 ev('cmd.person(who("霜星").i);cmd.bio(who("霜星").i,1)')
 page.locator('#bioContent .event [data-do^="visit:"]').first.click()
 page.wait_for_timeout(700)
 print('event jump',page.url)
 print('errors',len(errors),errors[:6])
 assert not errors
 b.close()
