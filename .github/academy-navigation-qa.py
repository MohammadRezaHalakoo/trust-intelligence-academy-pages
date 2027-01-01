"""Native scoped navigation regression. Public fixture only; no external requests or model calls."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from threading import Thread
from functools import partial
import os
root=Path(os.environ.get('ACADEMY_NAV_ROOT',Path(__file__).resolve().parents[1]));negative=os.environ.get('ACADEMY_NAV_BASELINE')=='1';chrome=os.environ.get('CHROME_PATH')
class Quiet(SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
s=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=root));Thread(target=s.serve_forever,daemon=True).start();u='http://127.0.0.1:'+str(s.server_port)+'/';rows=[];errors=[];outside=[];http=[]
def geometry(p):return p.evaluate("""()=>{const h=document.querySelector('.header .top');const pad=getComputedStyle(h);return {gutter:[pad.paddingInlineStart,pad.paddingInlineEnd],width:innerWidth,scroll:document.documentElement.scrollWidth,links:document.querySelectorAll('#public-lesson-directory a').length,preview:document.querySelectorAll('.study-b .concept-preview').length}}""")
def hit(e):
 box=e.bounding_box();assert box and box['width']>=44 and box['height']>=44,box
 assert e.evaluate('''el=>{let r=el.getBoundingClientRect();return el.contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2))}''')
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=chrome,args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']);
 for w in ((320,390,768,1001,1280) if negative else (320,360,390,767,768,769,1000,1001,1280)):
  for theme in (('light',) if negative else ('light','dark')):
   c=b.new_context(viewport={'width':w,'height':600 if w<=1000 else 720},reduced_motion='reduce',color_scheme=theme);c.route('**/*',lambda q:q.continue_() if q.request.url.startswith(u) else(outside.append(q.request.url),q.abort()));c.add_init_script('localStorage.setItem("trust-theme","'+theme+'")');p=c.new_page();p.on('pageerror',lambda e:errors.append(str(e)));p.on('response',lambda x:http.append(x.url) if x.status>=400 else None);p.goto(u);p.locator('#app[data-frontend=react-home]').wait_for();p.locator('#academy-global-root[data-mounted=true]').wait_for();p.evaluate('()=>document.fonts.ready');g=geometry(p);assert g['gutter']==(['12px']*2 if w<=768 else ['24px']*2) and g['width']==g['scroll'] and g['links']==79 and g['preview']==1
   if w<=1000:
    toggle=p.locator('#nav-toggle');nav=p.locator('#academy-nav');more=p.locator('#academy-overflow');assert toggle.get_attribute('aria-expanded')=='false' and not nav.is_visible();toggle.focus();p.keyboard.press('Enter');assert nav.is_visible() and toggle.get_attribute('aria-expanded')=='true';assert not more.evaluate('e=>e.open');more.locator('summary').focus();p.keyboard.press('Enter');assert more.evaluate('e=>e.open');last=more.locator('button').last;last.focus();last.scroll_into_view_if_needed();hit(last);p.keyboard.press('Escape');
    if negative:assert toggle.get_attribute('aria-expanded')=='true';rows.append((w,theme,'confirmed Escape defect'));c.close();continue
    assert toggle.get_attribute('aria-expanded')=='false' and not nav.is_visible() and not more.evaluate('e=>e.open') and toggle.evaluate('e=>document.activeElement===e');hit(toggle)
    p.keyboard.press('Enter');assert nav.is_visible() and not more.evaluate('e=>e.open');p.keyboard.press('Escape');assert not nav.is_visible() and toggle.evaluate('e=>document.activeElement===e');
    p.keyboard.press('Enter');nav.locator('button[data-page="library"]').click();p.wait_for_url('**#library');nav.wait_for(state='hidden');p.wait_for_function("document.getElementById('nav-toggle').getAttribute('aria-expanded')==='false'");assert toggle.get_attribute('aria-expanded')=='false' and not nav.is_visible() and not more.evaluate('e=>e.open');p.goto(u+'#home');p.locator('#app[data-frontend=react-home]').wait_for();assert not nav.is_visible()
   else:
    buttons=p.locator('.academy-b-more button');assert buttons.count()==14
    if negative:assert all(x['height']<44 for x in [e.bounding_box() for e in buttons.all()]);rows.append((w,theme,'confirmed 14 undersized targets'));c.close();continue
    for e in buttons.all():e.focus();e.scroll_into_view_if_needed();hit(e);assert e.evaluate('el=>el===document.activeElement')
    buttons.last.click();p.wait_for_url('**#production-agents');p.goto(u+'#home');p.locator('#app[data-frontend=react-home]').wait_for()
   search=p.locator('.global-search-trigger');search.focus();p.keyboard.press('Enter');dialog=p.locator('.global-search-dialog');dialog.wait_for();p.keyboard.press('Escape');dialog.wait_for(state='detached');p.wait_for_function("document.activeElement?.classList.contains('global-search-trigger')");assert geometry(p)==g,(w,theme,geometry(p),g)
   rows.append((w,theme,'PASS'));print('PASS',w,theme,'actual route, focus, target/gutter, search Escape isolation',flush=True);c.close()
 if not negative:
  c=b.new_context(viewport={'width':1280,'height':720},java_script_enabled=False);p=c.new_page();p.goto(u);assert p.locator('#public-lesson-directory a').count()==79;assert p.locator('.academy-b-more button').count()==14;assert all(e.bounding_box()['height']>=44 for e in p.locator('.academy-b-more button').all());c.close()
 b.close()
assert not errors and not outside and not http,(errors,outside,http)
assert len(rows)==(5 if negative else 18);print('PASS',len(rows),'negative baseline cases' if negative else 'native navigation layouts + no-JS static lesson and target proof')
