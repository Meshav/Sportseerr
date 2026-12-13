import os,subprocess,tempfile,time,sys
from playwright.sync_api import sync_playwright
with tempfile.TemporaryDirectory() as d:
 env={**os.environ,'MODE':'demo','BIND':'127.0.0.1','PORT':'18788','PUBLIC_ORIGIN':'http://127.0.0.1:18788','DATA_DIR':d,'COOKIE_SECURE':'false'}
 proc=subprocess.Popen([sys.executable,'-m','sportseerr.server'],env=env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
 try:
  time.sleep(.5)
  with sync_playwright() as p:
   b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']); page=b.new_page(viewport={'width':390,'height':844}); errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
   page.route('https://**/*',lambda r:r.abort())
   page.goto('http://127.0.0.1:18788');page.locator('[name=username]').fill('demo');page.locator('[name=password]').fill('demo');page.locator('#loginform button').click();page.locator('.event h2').first.wait_for();page.locator('#theme-toggle').click();theme=page.locator('html').get_attribute('data-theme');page.reload();page.locator('.event h2').first.wait_for();assert page.locator('html').get_attribute('data-theme')==theme
   page.locator('#nfl-mode').click();page.locator('#team-mode').click();assert page.locator('.team-choice').count()==32;page.locator('.team-choice').filter(has_text='Packers').click();page.locator('.week-choice').first.click();page.locator('.event h2').first.wait_for();assert page.evaluate('document.documentElement.scrollWidth <= innerWidth');page.locator('#week-mode').click();page.locator('.week-choice').first.click();page.locator('.event h2').first.wait_for();page.locator('#ufc-mode').click();page.get_by_role('button',name='Request',exact=True).first.click();page.get_by_role('button',name='Requested',exact=True).first.wait_for();assert not errors,errors
   for width in [320,390,768,1440]:
    page.set_viewport_size({'width':width,'height':900});assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'),width
   print('Browser workflow passed; theme persistence, 32 teams, both navigation paths, request, widths 320/390/768/1440, no JS errors.');b.close()
 finally:proc.terminate();proc.wait()
