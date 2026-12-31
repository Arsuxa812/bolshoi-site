"""Offline Chromium smoke test. Intercept every URL before opening a page."""
from pathlib import Path
import time
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright
from build_site import META, PUBLIC, ROOT

LOCAL = 'http://127.0.0.1:8731/'
OUT = ROOT / 'work' / 'screens'


def route_local(route):
    if not route.request.url.startswith(LOCAL):
        return route.abort()
    path = urlsplit(route.request.url).path.lstrip('/') or 'index.html'
    if path in ('revival.js','horeca-ai.js','geo-diff-lab.js'):
        # Exercise the first paint before dynamic panels receive data.
        time.sleep(0.18)
    return route.fulfill(path=ROOT / path)


OBSERVE = """window.shiftTotal = 0;
new PerformanceObserver(list => {
  for (const entry of list.getEntries()) if(!entry.hadRecentInput) window.shiftTotal += entry.value;
}).observe({type:'layout-shift', buffered:true})"""
MEASURE = """() => {
 const primary = document.querySelectorAll('main .action, #submitBtn, nav button[aria-pressed=true]');
 const fits = e => {
   const r=e.getBoundingClientRect();
   return r.height > 0 && r.top >= 0 && r.bottom <= innerHeight && r.left >= 0 && r.right <= innerWidth;
 };
 return {
   overflow:document.documentElement.scrollWidth-innerWidth, cls:window.shiftTotal,
   first: ['h1','.lead,.intro-copy,.sub,body>p'].every(q=>fits(document.querySelector(q))),
   actions:[...primary].filter(fits).map(a=>Math.round(a.getBoundingClientRect().bottom))
 };
}"""


def main():
    OUT.mkdir(exist_ok=True, parents=True)
    failures = []
    with sync_playwright() as runtime:
        browser = runtime.chromium.launch()
        for width in (360, 1280, 320, 768):
            page = browser.new_page(viewport={'width':width, 'height':800}, is_mobile=width<=360)
            page.route('**/*',route_local)
            page.add_init_script(OBSERVE)
            page.on('pageerror',lambda e: failures.append((name,width,str(e))))
            page.on('requestfailed',lambda r: failures.append((name,width,r.url)))
            for name in META:
                page.goto(LOCAL+name)
                page.evaluate('document.fonts.ready')
                page.wait_for_timeout(175)
                m=page.evaluate(MEASURE)
                if width==360:
                    print(name, m)
                if m['overflow']>0 or m['cls']>0 or (width==360 and
                       (not m['first'] or len(m['actions'])!=1)):
                    failures.append((name,width,m))
                if width in (360,1280) and name in PUBLIC:
                    page.screenshot(path=OUT/f'{width}-{Path(name).stem}.png')
            page.close()
        browser.close()
    if failures:
        raise SystemExit(str(failures))
    print('OK', len(META), 'pages at 320/360/768/1280')


if __name__=='__main__':
    main()
