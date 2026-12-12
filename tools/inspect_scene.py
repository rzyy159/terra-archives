from books import *
from playwright.sync_api import sync_playwright
tag=sys.argv[1] if len(sys.argv)>1 else 'before'
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='msedge',headless=True)
 page=b.new_page(viewport={'width':1920,'height':1080})
 errors=[]
 page.on('pageerror',lambda e:errors.append(str(e)))
 page.on('requestfailed',lambda r:errors.append(r.url)if 'ERR_ABORTED'not in r.failure else None)
 page.goto((T/'read.html').resolve().as_uri()+'?id=34&s=1&l=1&mode=vn')
 ev=page.evaluate
 print(ev('[volumeId,pos,stages[1].title,frames[1][1],sprites[1817]]'))
 for n,(w,h)in enumerate([(1920,1080),(390,844),(1440,900)]):
  page.set_viewport_size({'width':w,'height':h})
  page.wait_for_function("()=>document.querySelector('#cast img')&&[...document.querySelectorAll('#cast img')].every(x=>x.complete&&x.naturalWidth)")
  page.wait_for_timeout(200)
  print(ev("[...document.querySelectorAll('#cast img,#cast canvas')].map(x=>[x.naturalWidth||x.width,x.getBoundingClientRect().x,x.getBoundingClientRect().width])"))
  page.screenshot(path=str(C/f'{tag}{n}.png'),clip=None if n else {'x':605,'y':50,'width':720,'height':580})
 print(errors[:3])
 b.close()
