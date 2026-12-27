"""The published build must open and run with the server gone. Usage: python3 test/offline.py"""
import functools,http.server,pathlib,subprocess,sys,threading
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(__file__).resolve().parent.parent
subprocess.run([sys.executable,str(ROOT/'tools/site.py')],check=True)
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
    def translate_path(s,p):return super().translate_path(p.removeprefix('/wolfshead')) # in a folder, as on Pages
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=str(ROOT/'_site')));threading.Thread(target=srv.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{srv.server_port}/wolfshead/';bad=0
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);ctx=b.new_context(viewport={'width':320,'height':240})
    pg=ctx.new_page();pg.goto(url,wait_until='domcontentloaded');pg.evaluate('navigator.serviceWorker.ready.then(()=>1)');pg.close()
    srv.shutdown();srv.server_close()
    for q in ('','index.html','?from=home','index.html?from=link'):
        pg=ctx.new_page();errs=[];pg.on('requestfailed',lambda r:errs.append(r.url));pg.on('pageerror',lambda e:errs.append(str(e)))
        try:
            pg.goto(url+q,wait_until='domcontentloaded');pg.wait_for_function('window.__c',timeout=90000,polling=50)
            if not pg.evaluate("Promise.all(['700 17px UnifrakturCook','17px \"IM Fell English\"','italic 17px \"IM Fell English\"'].map(f=>document.fonts.load(f))).then(a=>a.every(x=>x.length))"):errs.append('fonts missing')
            pg.evaluate('()=>{const c=__c;c.hold(true);c.play();c.step(60)}')
        except Exception as e:errs.append(str(e).split('\n')[0])
        print('FAIL' if errs else 'ok  ','offline: ./'+q,errs or '',flush=True);bad+=bool(errs);pg.close()
    b.close()
sys.exit(bad)
