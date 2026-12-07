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
   html=html.replace('/assets/hcmut-logo.png','data:image/png;base64,'+base64.b64encode((ROOT/'public/assets/hcmut-logo.png').read_bytes()).decode())
   page.set_content(html);page.add_style_tag(content=(ROOT/'public/legacy.css').read_text()+'\n'+(ROOT/'public/app.css').read_text())
   page.evaluate("() => {window.fetch=async(path,opts={})=>{const r=await window.apiBridge(path,opts);return new Response(r.body,{status:r.status,headers:{'Content-Type':'application/json'}})};}")
   page.add_script_tag(content=(ROOT/'public/app.js').read_text().replace('/assets/hcmut-logo.png','data:image/png;base64,'+base64.b64encode((ROOT/'public/assets/hcmut-logo.png').read_bytes()).decode()))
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
  # Extension operator pages: publish a targeted notice and verify reports/exports.
  for route in ['fleet','analytics','simHistory','hubs','slots','help','notices','support']:
   nav(route);assert page.locator('#app .error-box').count()==0,route
  nav('fleet');
  with page.expect_download() as download_info: page.locator('[data-action=exportFleet]').click()
  download=download_info.value;assert download.suggested_filename=='mobility-fleet.csv';assert 'EV-014' in Path(download.path()).read_text(encoding='utf-8-sig')
  nav('notices');page.locator('#title').fill('Thông báo thử nghiệm');page.locator('#audience').select_option('shared');page.locator('#message').fill('Nội dung thử nghiệm');submit('publishAnnouncement');page.wait_for_selector('#app h2:text("Thông báo thử nghiệm")');logout()
  login('student')
  for route in ['dashboard','history','preferences','hubs','slots','help','notices','support']:
   nav(route);assert page.locator('#app .error-box').count()==0,route
  nav('notices');page.wait_for_selector('#app h2:text("Thông báo thử nghiệm")')
  nav('preferences');page.locator('#favoriteHub').select_option('H03');page.locator('#minBattery').fill('55');submit('savePreferences');page.wait_for_selector('#app :text("Cập nhật:")');page.wait_for_timeout(150);nav('search');assert page.locator('#hub').input_value()=='H03';assert page.locator('#battery').input_value()=='55'
  nav('hubs');page.locator('[data-action=hubSlots][data-id=H04]').click();heading('Tra cứu khung giờ sạc');page.wait_for_selector('#hub option[value=H04]:checked',state='attached');page.locator('[data-action=chooseSlot][data-id="10:00"]').click();heading('Yêu cầu sạc');assert page.locator('#hub').input_value()=='H04';assert page.locator('#slot').input_value()=='10:00'
  nav('support');page.locator('#subject').fill('Kiểm tra hỗ trợ');page.locator('#message').fill('Nội dung hỗ trợ');submit('createTicket');page.wait_for_selector('#replyMessage');logout()
  login('private');nav('notices');assert page.locator('#app h2:text("Thông báo thử nghiệm")').count()==0;nav('support');assert page.locator('#app :text("Kiểm tra hỗ trợ")').count()==0;logout()
  login('operator');nav('support');page.locator('[data-action=ticketDetail]').first.click();page.locator('#replyMessage').fill('Đã giải quyết');submit('replyTicket');page.wait_for_selector('[data-action=closeTicket]');page.locator('[data-action=closeTicket]').click();page.wait_for_selector('#app span[title=RESOLVED]');logout()
  login('student');nav('support');page.locator('[data-action=ticketDetail]').first.click();page.wait_for_selector('#app :text("Đã giải quyết")');assert page.locator('#app span[title=RESOLVED]').count()>0
  nav('preferences');assert page.locator('#favoriteHub').input_value()=='H03';assert page.locator('#minBattery').input_value()=='55'
  # Mobile layout: all new pages accessible through the original drawer.
  page.set_viewport_size({'width':390,'height':844});page.locator('#menu').click();nav('dashboard');assert page.locator('#app h1').is_visible();assert not errors,errors
  # v1.3: role-specific pages, search, notice read state, bookmarks and feedback.
  page.set_viewport_size({'width':1440,'height':900})
  for route in ['favorites','calendar','ratings']:
   nav(route);assert page.locator('#app .error-box').count()==0,route
  nav('hubs');page.locator('[data-action=bookmark][data-id=H01]').click();page.wait_for_selector('[data-action=bookmark][data-id=H01]:text("Đã lưu")');nav('favorites');assert page.locator('#app :text("Ga Metro ĐHQG")').count()>0
  if os.environ.get('UI_SCREENSHOTS'):
   nav('hubs');page.wait_for_timeout(4600);page.screenshot(path=str(Path(os.environ['UI_SCREENSHOTS'])/'hub-desktop.png'),full_page=True)
   nav('dashboard');page.screenshot(path=str(Path(os.environ['UI_SCREENSHOTS'])/'dashboard-desktop.png'),full_page=True)
  page.locator('#notice-shortcut').click();heading('Thông báo');assert page.locator('#notice-count').is_visible();page.locator('[data-action=readAllNotices]').click();page.wait_for_selector('#notice-count',state='hidden')
  nav('ratings');page.locator('#score').select_option('5');page.locator('#comment').fill('Dịch vụ tốt');submit('submitRating');page.wait_for_selector('#app :text("Dịch vụ tốt")')
  page.keyboard.press('Control+k');page.locator('#nav-query').fill('lich ca nhan');assert page.locator('#navigation button[data-id=calendar]').is_visible();assert not page.locator('#navigation button[data-id=ratings]').is_visible();nav('calendar');assert page.locator('.day-card').count()==7
  logout();login('private');nav('favorites');assert page.locator('#app :text("Chưa có Hub đã lưu")').count()>0;nav('ratings');assert page.locator('#app :text("Dịch vụ tốt")').count()==0;logout()
  login('operator');
  for route in ['workOrders','health','audit','quality']:
   nav(route);assert page.locator('#app .error-box').count()==0,route
  nav('quality');page.wait_for_selector('#app :text("Dịch vụ tốt")');nav('workOrders');page.locator('#assignee').fill('Kỹ thuật A');page.locator('#description').fill('Kiểm tra xe');submit('createWorkOrder');page.wait_for_selector('[data-action=startWorkOrder]');page.locator('[data-action=startWorkOrder]').click();page.wait_for_selector('[data-action=finishWorkOrder]');page.locator('[data-action=finishWorkOrder]').click();page.wait_for_selector('#app span[title=COMPLETED]');nav('audit');page.locator('#keyword').fill('finishWorkOrder');submit('extFilter');page.wait_for_selector('td:text("finishWorkOrder")');
  with page.expect_download() as audit_info: page.locator('[data-action=exportAudit]').click()
  assert 'finishWorkOrder' in Path(audit_info.value.path()).read_text(encoding='utf-8-sig')
  page.set_viewport_size({'width':390,'height':844});page.locator('#menu').click();assert page.locator('#drawer-overlay').is_visible();page.keyboard.press('Escape');assert not page.locator('#drawer-overlay').is_visible();assert not errors,errors
  if os.environ.get('UI_SCREENSHOTS'):
   page.screenshot(path=str(Path(os.environ['UI_SCREENSHOTS'])/'audit-mobile.png'),full_page=True)
  print('PASS: 7 v1.3 pages, bookmarks, rating, notice read state, operator maintenance, audit export, accent-insensitive navigation search, mobile overlay.')
  print('PASS: 11 supplemental pages, persisted preferences, slot handoff, targeted announcements, ticket privacy and reply/close, mobile navigation.')
  print('PASS: browser DOM + actual Node API, student return/search/booking/pickup, private charging, operator partial dispatch/simulation; no page errors. Mode: '+('offline-render HTTP bridge' if args.offline_render else 'direct browser HTTP'))
  b.close()
finally:
 server.terminate();server.wait(timeout=10)
