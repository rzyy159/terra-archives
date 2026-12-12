from books import *
from playwright.sync_api import sync_playwright
out=Path('典藏版验收截图')
out.mkdir(exist_ok=True)
with sync_playwright()as play:
 b=play.chromium.launch(channel='msedge',headless=True)
 errors=[]
 for w,h in [(390,844),(1440,950)]:
  page=b.new_page(viewport=dict(width=w,height=h),is_mobile=w<500,has_touch=w<500)
  page.set_default_timeout(6200)
  page.on('pageerror',lambda e:errors.append(str(e)[:160]))
  page.on('requestfailed',lambda r:errors.append(r.url[-100:]) if 'ERR_ABORTED'not in r.failure else None)
  page.on('request',lambda r:errors.append(r.url[:60]) if r.url.startswith('http')else None)
  ev=page.evaluate
  def go(i):
   page.goto((T/'read.html').resolve().as_uri()+'?id='+str(i))
  def save(n):
   page.wait_for_timeout(240)
   assert ev('document.documentElement.scrollWidth<=innerWidth+1')
   page.screenshot(path=str(out/(n+str(w)+'.png')))
  go('34&s=1&l=1&mode=vn');page.wait_for_selector('#cast canvas');save('水月')
  go(35)
  assert ev("loneEnding===3&&!!document.querySelector('[data-do=\"openExtra:35:3\"]')")
  page.locator('[data-do="openExtra:35:3"]').click()
  assert ev("document.querySelector('#extra3').open && !document.querySelector('#extra3 [data-do^=\"read:\"]')")
  save('短暂光芒')
  page.locator('#pin3').click();ev('go("shelf")');page.locator('[data-do="openExtra:35:3"]').click()
  assert ev("document.querySelector('#extra3').open")
  page.locator('#pin3').click()
  page.fill('#suppFind','终始')
  assert ev("document.querySelectorAll('.supp').length>0")
  go('2&page=supp&entry=17')
  assert '隐藏剧情'in page.locator('details[open] summary').inner_text()
  save('隐藏剧情')
  go(2)
  def query(k,s):
   ev('if(panel.open)cmd.dismiss();cmd.global()')
   page.locator('[data-scope="'+str(k)+'"]').click()
   page.fill('#qAll',s)
   page.wait_for_function("document.querySelector('#entries').textContent.includes('找到')")
   print(w,k,s,ev("document.querySelector('#entries p').textContent"),flush=True)
   assert page.locator('#entries .result').count()
  for k,t in [(3,'【代号】陈'),(4,'长路至此'),(6,'麦哲伦证章'),(2,'教宗'),(1,'骑士'),(5,'短暂光芒')]:
   query(k,t)
   if k==6:save('模组检索')
   if k==1:
    if page.locator('[data-next="60"]').count():
     page.locator('[data-next="60"]').click()
     assert page.locator('[data-next="-60"]').count()
   page.locator('#entries .result').first.click()
   if k in (3,4,6):
    page.wait_for_selector('#bioContent details[open] .recordText')
    assert ev("!!document.querySelector('#bioContent details[open] .recordText').textContent")
    if k==6:save('模组资料')
   elif k==2:
    page.wait_for_selector('#bioContent')
   elif k==1:page.wait_for_selector('.recapNav')
   else:
    page.wait_for_selector('.supp[open]')
  go('63&page=supp')
  page.fill('#suppFind','阿格尼尔')
  page.locator('.supp summary').filter(has_text='街头任务').first.click()
  page.wait_for_selector('.supp[open] .recordText')
  save('街头任务')
  go('57&person=杜小姐')
  assert ev("who('杜小姐')===who('杜遥夜')&&who('雅儿')===who('耶拉')&&who('教宗')===who('伊万杰利斯塔十一世')")
  save('人物资料')
  assert ev("people.every(p=>p.relations.every(r=>!!who(r.name)))")
  assert ev("people.every(p=>!!p.avatar||p.fig!=null&&!!sprites[p.fig])")
  query(0,'博士')
  page.locator('[data-next="60"]').click()
  assert '61–120'in page.locator('#entries p').inner_text()
  page.locator('#entries .result').first.click()
  page.wait_for_function("typeof isReader==='function'&&isReader()")
  for i in [86,88,97]:
   go(i)
   page.locator('[data-do="opening"]').click()
   page.wait_for_function("!!panel.querySelector('video')&&panel.querySelector('video').currentTime>0")
   assert ev("panel.querySelector('video').error===null")
   ev('cmd.dismiss()')
  page.close()
 print('errors',errors[:5])
 assert not errors
 b.close()
