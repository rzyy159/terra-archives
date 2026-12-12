from books import *
from playwright.sync_api import sync_playwright
with sync_playwright()as p:
 b=p.chromium.launch(channel='msedge',headless=True)
 for size in [(390,844),(1420,960)]:
  c=b.new_context(viewport=dict(width=size[0],height=size[1]),is_mobile=size[0]<600,has_touch=size[0]<600)
  c.set_default_timeout(4300)
  page=c.new_page()
  page.goto((T/'read.html').resolve().as_uri()+'?id=75')
  page.evaluate('cmd.read("vn",3,15)')
  page.locator('#mark').click()
  page.close()
  page=c.new_page()
  page.goto(Path('打开时间轴.html').resolve().as_uri())
  page.wait_for_selector('#resume button')
  print(size,page.locator('#resume button').inner_text())
  page.locator('#resume button').click()
  page.wait_for_selector('#mark.marked')
  assert page.evaluate('[volumeId,pos.s,pos.l,screenName]')==[75,3,15,'vn']
  page.goto((T/'index.html').resolve().as_uri())
  page.get_by_text('全部书签',exact=True).first.click()
  page.wait_for_selector('[data-do="visit:75:3:15"]')
  page.locator('[data-do="visit:75:3:15"]').last.click()
  page.wait_for_selector('#mark.marked')
  assert page.evaluate('[volumeId,pos.s,pos.l]')==[75,3,15]
  print('bookmarks and resume ok')
  c.close()
 b.close()
