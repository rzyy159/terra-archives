from books import *
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
 b=p.chromium.launch(channel='msedge',headless=True)
 page=b.new_page(viewport={'width':390,'height':844},is_mobile=True,has_touch=True,device_scale_factor=2)
 errors=[]
 page.on('pageerror',lambda e:errors.append(str(e)))
 page.set_default_timeout(7000)
 page.goto(Path('立绘校准报告.html').resolve().as_uri())
 ev=page.evaluate
 assert ev('document.documentElement.scrollWidth<=innerWidth')
 assert ev('Array.from(document.images).every(x=>x.naturalWidth>0)')
 for name,value in [('看旧版',100),('看新版',0),('对比',50)]:
  page.get_by_text(name,exact=True).click()
  assert ev('+document.querySelector("#bar").value')==value
 page.locator('a').first.click()
 page.wait_for_selector('#cast canvas')
 assert ev('[volumeId,pos.s,pos.l,screenName]')==[34,1,1,'vn']
 print('deep link',ev('[stages[1].title,$("cast").querySelector("canvas").width]'))
 ev("""()=>{
 window.startPlate=document.querySelector('#cast canvas');
 cmd.step(1);
 }""")
 print('reuse',ev("window.startPlate===document.querySelector('#cast canvas')"))
 ev("""()=>{
 const data=sprites[1817];
 const copy=[...data];
 copy[6]=900;
 const key=sprites.push(copy)-1;
 $('cast').innerHTML=actor(key);
 }""")
 page.wait_for_function("Array.from(document.querySelectorAll('#cast img')).every(x=>x.complete)")
 assert ev("!document.querySelector('#cast canvas')&&getComputedStyle(document.querySelector('#cast .expression')).visibility==='hidden'")
 ev("""()=>{for(let i=0;i<60;i++)jumpLine(i%15);jumpLine(1)}""")
 page.wait_for_selector('#cast canvas')
 assert ev("document.querySelectorAll('#cast canvas').length===1&&document.querySelector('#cast .actor').dataset.art==='1817'")
 print('fallback and rapid switching ok',errors[:3])
 assert not errors
 b.close()
