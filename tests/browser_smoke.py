"""Browser workflow test. --offline-render uses Chromium's DOM with HTTP bridged
through Python (no browser navigation); actual Node API, not mocked business data.
Normal mode tests real browser navigation and cookies. Both launch a fresh demo.
"""
import argparse, base64, json, os, subprocess, time, urllib.request, urllib.error
from pathlib import Path
from http.cookiejar import CookieJar
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser();parser.add_argument('--offline-render',action='store_true');parser.add_argument('--port',type=int,default=3137);args=parser.parse_args()
base=f'http://127.0.0.1:{args.port}'
server=subprocess.Popen(['node','scripts/dev.mjs','--memory'],cwd=ROOT,env={**os.environ,'PORT':str(args.port)},stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
try:
 for _ in range(60):
  if server.poll() is not None: raise RuntimeError('Demo server exited')
  try:
   with urllib.request.urlopen(base,timeout=1) as r: assert r.status==200
   break
  except OSError: time.sleep(.1)
 else: raise RuntimeError('Server unavailable')
 with sync_playwright() as p:
  executable=os.environ.get('CHROMIUM_PATH') or ('/usr/bin/chromium' if Path('/usr/bin/chromium').exists() else None)
  b=p.chromium.launch(executable_path=executable,headless=True,args=['--no-sandbox']);page=b.new_page(viewport={'width':1440,'height':900});page.set_default_timeout(6000);errors=[];page.on('pageerror',lambda e: errors.append(str(e)))
  if args.offline_render:
   client=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(CookieJar()))
   def bridge(path,opts):
    assert path.startswith('/api/index?')
    body=opts.get('body');req=urllib.request.Request(base+path,data=body.encode() if body else None,headers=opts.get('headers',{}),method=opts.get('method','GET'))
    try:
     with client.open(req,timeout=10) as r:return {'status':r.status,'body':r.read().decode()}
    except urllib.error.HTTPError as e:return {'status':e.code,'body':e.read().decode()}
   page.expose_function('apiBridge',bridge)
   html=(ROOT/'public/index.html').read_text().replace('<script type="module" src="/app.js"></script>','')
   html=html.replace('<link rel="stylesheet" href="/legacy.css">','').replace('<link rel="stylesheet" href="/app.css">','')
   page.set_content(html);page.add_style_tag(content=(ROOT/'public/legacy.css').read_text()+'\n'+(ROOT/'public/app.css').read_text())
   page.evaluate("() => {window.fetch=async(path,opts={})=>{const r=await window.apiBridge(path,opts);return new Response(r.body,{status:r.status,headers:{'Content-Type':'application/json'}})};}")
   page.add_script_tag(content=(ROOT/'public/app.js').read_text())
  else: page.goto(base)
  def login(role):
   page.locator('#username').select_option(role);page.locator('#password').fill(os.environ.get({'student':'STUDENT_PASSWORD','private':'PRIVATE_PASSWORD','operator':'OPERATOR_PASSWORD'}[role],'demo1234'));page.locator('#login-form button').click();page.wait_for_selector('#shell:not([hidden])');page.wait_for_selector('#app h1')
  def logout():
   page.locator('#logout').click();page.wait_for_selector('#username')
  def nav(id):page.locator(f'#navigation [data-id={id}]').click()
  def submit(action):page.locator(f'form[data-submit={action}] button[type=submit]').click()
  def heading(text):page.wait_for_selector(f'h1:text("{text}")')
  def returns():
   nav('return');submit('returnPreview');page.wait_for_selector('form[data-submit=return]');submit('return');heading('Kết quả trả xe')
  login('student');returns() # seeded active trip must end before another pickup
  nav('search');page.wait_for_selector('[data-action=detail]');submit('search');page.wait_for_selector('[data-action=detail]');page.locator('[data-action=detail]').first.click();heading('Chi tiết xe');page.locator('#app [data-id=reserve]').click();page.wait_for_selector('[data-action=reserve]');page.locator('[data-action=reserve]').click();page.wait_for_selector('[data-action=pickup]');page.locator('[data-action=pickup]').click();page.wait_for_selector('#app :text("Đang sử dụng")');returns();logout()
  login('private');nav('charging');page.locator('#plate').fill('59-DEMO');submit('charge');heading('Theo dõi lịch sạc');assert page.locator('span[title=CONFIRMED]').count()>0;logout()
  login('operator');heading('Tổng quan mạng lưới');nav('redistribute');submit('previewDispatch');page.wait_for_selector('[data-action=dispatch]');page.on('dialog',lambda dialog:dialog.accept('test failure') if dialog.type=='prompt' else dialog.accept());page.locator('[data-action=dispatch]').click();page.wait_for_selector('[data-action=startDispatch]');page.locator('[data-action=startDispatch]').click();page.wait_for_selector('[data-action=failure]');page.locator('[data-action=failure]').first.click();page.wait_for_selector('td span[title=FAILED]');assert page.locator('span[title=IN_TRANSIT]').count()>=3
  page.locator('[data-action=arrival]').first.click();page.wait_for_selector('td span[title=COMPLETED]');page.locator('[data-action=arrival]').first.click();page.wait_for_selector('span[title=PARTIALLY_COMPLETED]');nav('simulation');submit('simulate');heading('Kết quả mô phỏng');assert not errors,errors
  print('PASS: browser DOM + actual Node API, student return/search/booking/pickup, private charging, operator partial dispatch/simulation; no page errors. Mode: '+('offline-render HTTP bridge' if args.offline_render else 'direct browser HTTP'))
  b.close()
finally:
 server.terminate();server.wait(timeout=10)
