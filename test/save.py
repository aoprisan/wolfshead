"""Save, reload the page, load; then both restarts. Usage: python3 test/save.py"""
import functools,http.server,json,pathlib,sys,threading
from playwright.sync_api import sync_playwright
ROOT=str(pathlib.Path(__file__).resolve().parent.parent)
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=ROOT));threading.Thread(target=srv.serve_forever,daemon=True).start()
START='''async n=>{const c=__c,w=ms=>new Promise(r=>setTimeout(r,ms));c.hold(true);c.card(n,{name:71,max:125,draughts:4});for(let i=0;i<400;i++){await w(50);const b=document.querySelector('#again');if(!b.disabled){b.click();break}}c.step(3)}'''
STATE='''()=>{const c=__c,G=c.G,P=c.P,r=v=>Math.round(v*10)/10;return JSON.stringify({night:G.n,step:G.si,kind:c.cur.t,at:[r(P.x),r(P.z)],hp:Math.round(P.hp),max:P.max,draughts:P.draughts,name:Math.round(G.name),blood:Math.round(G.blood),beast:G.beast>0,lit:Object.keys(c.W.F).filter(k=>c.W.F[k].on).sort(),dead:c.men.filter(m=>m.st=='dead').length,goal:c.objective()[0],coat:G.coat||0,i:c.cur.i??null})}'''
LOADED='''async()=>{const w=ms=>new Promise(r=>setTimeout(r,ms));__c.hold(true);document.querySelector('#load').click();for(let i=0;i<400&&__c.G.mode!='play';i++)await w(50);return __c.G.mode}'''
# night, how far to get before saving
CASES=[(0,"G.said.oswin=G.said.hild=G.met.hild=1;c.step(3);P.x=-20;P.z=26"),
 (0,"G.said.oswin=G.said.hild=G.met.hild=1;c.step(3);P.x=-40;P.z=12;c.step(10);for(const w of c.wolves)w.hp=1;P.dir=0;for(let i=0;i<2000&&!G.den.told;i++){P.hp=100;const w=c.wolves.find(w=>w.hp>0);if(w){P.x=w.x+1.5;P.z=w.z;c.strike()}c.tick(1/30)}"),
 (1,"c.W.F.west.on=true;P.x=-38;P.z=30;P.hp=63"),(2,"c.done();c.done();P.x=0;P.z=-30"),(3,"c.W.F.one.on=c.W.F.two.on=true;P.x=16;P.z=20"),
 (4,"G.said.hild=1;c.step(3);c.cur.i=1;P.x=13;P.z=30"),(5,"G.coat=1;c.done();c.men[3].hp=0;c.men[3].st='yield';c.men[3].t=1;c.strike;P.x=-33;P.z=8"),
 (6,"c.cur.i=2;c.W.F.north.hp=40;P.x=2;P.z=4"),(7,"c.cur.got.chapel=1;P.x=0;P.z=-60"),(8,"c.W.F.one.on=true;P.x=-40;P.z=46"),(9,"c.W.F.chapel.on=true;c.step(3);P.x=2;P.z=-14")]
bad=0
def check(name,ok,why=''):
    global bad;print('ok  ' if ok else 'FAIL',name,'' if ok else why,flush=True);bad+=not ok
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);ctx=b.new_context(viewport={'width':320,'height':240});pg=ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)[:300]))
    def open_():pg.goto(f'http://127.0.0.1:{srv.server_port}/index.html',wait_until='domcontentloaded');pg.wait_for_function('window.__c',timeout=90000);pg.evaluate('__c.hold(true)')
    open_();check('nothing to load at first',pg.evaluate("document.querySelector('#load').hidden"))
    for n,do in CASES:
        pg.evaluate(START,n);pg.evaluate('do_=>{const c=__c,G=c.G,P=c.P;G.ambush=999;eval(do_);if(c.L.beast)P.hp=P.max;c.tick(1/60)}',do)
        no=pg.evaluate("()=>{__c.menu(true);document.querySelector('#mSave').click();return document.querySelector('#mNote').textContent}");was=json.loads(pg.evaluate(STATE))
        open_();mode=pg.evaluate(LOADED);now=json.loads(pg.evaluate(STATE));check(f"night {n+1}, {was['kind']}: saved and loaded",no=='Saved.' and mode=='play' and was==now and not errs,(no,mode,was,now,errs))
        pg.evaluate('()=>{const G=__c.G;G.ambush=999;__c.step(40)}');check(f'night {n+1}: goes on',not errs,errs);errs.clear()
    pg.evaluate(START,1);check('no saving in a fight',pg.evaluate("()=>{const c=__c;c.wolf(c.P.x+5,c.P.z);const r=c.saveGame();return r}")!='')
    click="async id=>{const w=ms=>new Promise(r=>setTimeout(r,ms)),c=__c;c.menu(true);const e=document.querySelector(id);e.click();const asked=c.G.mode=='pause';e.click();for(let i=0;i<400;i++){await w(50);const b=document.querySelector('#again');if(!b.disabled){b.click();break}}return [asked,c.G.mode,c.G.n,c.G.si,Math.round(c.G.name),c.P.max]}"
    pg.evaluate(START,4);pg.evaluate("()=>{const c=__c;c.G.said.hild=1;c.step(3);c.G.name=20;c.P.max=100}");r=pg.evaluate(click,'#mNight');check('start this night again',r==[True,'play',4,0,71,125],r)
    r=pg.evaluate(click,'#mAll');check('start again from the first night',r==[True,'play',0,0,100,100],r);check('the save is still there',pg.evaluate('!!__c.saved()'))
    r=pg.evaluate("()=>{const c=__c,hp=k=>{document.querySelector(`#menu .hard [value=${k}]`).click();const w=c.wolf(c.P.x+9,c.P.z,{hp:50});return w.hp};return [hp('mild'),hp('even'),hp('cruel')]}");check('difficulty changes the wolves',r==[40,50,63],r)
    open_();check('difficulty is remembered',pg.evaluate("__c.hard.label=='Cruel'&&document.querySelector('#title .hard [aria-pressed=true]').value=='cruel'"))
    pg.evaluate("localStorage.setItem('wolfshead-saved','{\"v\":1,\"n\":99}')");open_();check('a broken save is ignored',pg.evaluate("document.querySelector('#load').hidden") and not errs,errs)
    b.close()
sys.exit(bool(bad))
