"""God mode: off until switched on in the menu; with it nothing hurts, and every step of every night can be skipped to an ending. Usage: python3 test/god.py"""
import functools,http.server,pathlib,sys,threading
from playwright.sync_api import sync_playwright
ROOT=str(pathlib.Path(__file__).resolve().parent.parent)
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=ROOT));threading.Thread(target=srv.serve_forever,daemon=True).start()
JS='''async()=>{const c=__c,G=c.G,w=ms=>new Promise(r=>setTimeout(r,ms)),seen=[];c.hold(true);[...document.querySelectorAll('#nights button')][0].click();
for(let i=0;i<4000&&G.mode!='end';i++){if(G.mode=='card'){const b=document.querySelector('#again');if(!b.disabled)b.click();else await w(50);continue}
 if(G.mode=='talk'){G.talk.t=1;const o=document.querySelector('#opts button');G.talk.lines[G.talk.i].opts?o.click():c.nextLine();continue}
 if(G.mode=='play'){const k=(G.n+1)+':'+c.cur.t;if(seen.at(-1)!=k)seen.push(k);c.wolf(c.P.x+2,c.P.z);c.step(60);c.P.sink=1;c.step(5);if(c.P.hp<c.P.max||G.name<100)return 'hurt at '+k;if(G.mode!='play')continue;c.menu(true);document.querySelector('#gSkip').click();continue}c.step(5)}
return G.mode+' '+new Set(seen.map(s=>s.split(':')[0])).size}'''
bad=0
def check(n,ok,why=''):
    global bad;print('ok  ' if ok else 'FAIL',n,'' if ok else why,flush=True);bad+=not ok
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);pg=b.new_page(viewport={'width':320,'height':240});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)[:300]))
    def open_(q):pg.goto(f'http://127.0.0.1:{srv.server_port}/index.html{q}',wait_until='domcontentloaded');pg.wait_for_function('window.__c',timeout=90000)
    open_('');check('off and hidden by default',pg.evaluate("!__c.god&&document.querySelector('#god').hidden&&document.querySelector('#nights').hidden"))
    r=pg.evaluate('''async()=>{const c=__c,$=s=>document.querySelector(s),go=async()=>{for(let i=0;i<400;i++){await new Promise(r=>setTimeout(r,50));const b=$('#again');if(!b.disabled){b.click();return}}};c.hold(true);c.play();c.step(3);const kept=()=>localStorage.getItem('wolfshead'),was=kept();c.menu(true);const hid=$('#god').hidden;$('#gOn').click();const shown=!$('#god').hidden;$('#gNights').children[6].click();await go();c.wolf(c.P.x+1.5,c.P.z);c.step(200);
     const out=[hid,shown,c.G.n,c.P.hp==c.P.max,kept()===was];c.menu(true);$('#gOn').click();out.push(c.god,$('#god').hidden);c.menu(false);for(let i=0;i<900&&c.P.hp==c.P.max;i++){if(!c.wolves.some(w=>w.hp>0))c.wolf(c.P.x+1.5,c.P.z);c.wolves.forEach(w=>w.prey=null);c.step(1)}out.push(c.P.hp<c.P.max);return out}''');check('switched on and off in the menu',r==[True,True,6,True,True,False,True,True],r)
    pg.evaluate("localStorage.removeItem('wolfshead')");open_('?god');check('every night is open',pg.evaluate("document.querySelectorAll('#nights button:not(:disabled)').length")==10)
    r=pg.evaluate('''async()=>{const c=__c;c.hold(true);document.querySelectorAll('#nights button')[1].click();for(let i=0;i<400;i++){await new Promise(r=>setTimeout(r,50));const b=document.querySelector('#again');if(!b.disabled){b.click();break}}c.step(3);const press=id=>{c.menu(true);document.querySelector(id).click()};press('#gGo');const o=c.objective()[1],near=Math.hypot(o.x-c.P.x,o.z-c.P.z)<3;c.done();press('#gGo');c.step(5);const n=c.wolves.length;press('#gKill');c.step(200);return [near,n>0,c.wolves.length,c.G.den.told]}''');check('go to the marker, clear the foes',r==[True,True,0,True],r);open_('?god')
    r=pg.evaluate(JS);check('unhurt through all ten nights',r=='end 10' and not errs,(r,errs));check('no progress recorded',pg.evaluate("localStorage.getItem('wolfshead')===null"))
    b.close()
sys.exit(bool(bad))
