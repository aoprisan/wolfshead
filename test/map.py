"""The map, the mark, the way there and both kinds of zoom. Usage: python3 test/map.py"""
import functools,http.server,pathlib,sys,threading
from playwright.sync_api import sync_playwright
ROOT=str(pathlib.Path(__file__).resolve().parent.parent)
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=ROOT));threading.Thread(target=srv.serve_forever,daemon=True).start()
START='''async n=>{const c=__c,w=ms=>new Promise(r=>setTimeout(r,ms));c.hold(true);c.card(n,{name:71,max:125,draughts:4});for(let i=0;i<400;i++){await w(50);const b=document.querySelector('#again');if(!b.disabled){b.click();break}}c.G.ambush=999;c.step(3)}'''
bad=0
def check(name,ok,why=''):
    global bad;print('ok  ' if ok else 'FAIL',name,'' if ok else why,flush=True);bad+=not ok
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);errs=[]
    def page(**k):
        pg=b.new_context(**k).new_page();pg.on('pageerror',lambda e:errs.append(str(e)[:300]));return pg
    def open_(pg):pg.goto(f'http://127.0.0.1:{srv.server_port}/index.html',wait_until='domcontentloaded');pg.wait_for_function('window.__c',timeout=90000);pg.evaluate('__c.hold(true)')
    pg=page(viewport={'width':900,'height':600});open_(pg);E=pg.evaluate;mode=lambda:E('__c.G.mode')
    for n in range(10):
        E(START,n);r=E("""()=>{const c=__c,o=c.objective()[1];c.openMap(true);const m=c.G.mode,t=c.G.ambush;c.step(20);const w=o&&c.route(o),ok=!o||(!w.lost&&w.every(p=>p.every(Number.isFinite))&&Math.hypot(w.at(-1)[0]-o.x,w.at(-1)[1]-o.z)<.01),still=t===c.G.ambush;return[m,ok,still]}""");pg.wait_for_timeout(60)
        check(f'night {n+1}: opens, stops the night, knows the way',r==['map',True,True] and not errs,(r,errs));pg.click('#mapGo')
    E(START,0);pg.keyboard.press('Tab');check('Tab opens',mode()=='map');[pg.keyboard.press('+') for _ in range(6)];E('Object.assign(__c.sheet,{x:0,z:0})');k=E('__c.sheet.k')
    pg.mouse.move(420,350);at="([x,y])=>{const s=__c.sheet;return[s.x+(x-s.cx)/s.k,s.z+(y-s.cy)/s.k]}";was=E(at,[420,350]);pg.mouse.wheel(0,-300);pg.wait_for_function('k=>__c.sheet.k>k*1.3',arg=k,timeout=5000);now=E(at,[420,350]);check('the wheel zooms where it points',max(abs(a-c) for a,c in zip(was,now))<.01,(was,now))
    x=E('__c.sheet.x');pg.mouse.down();pg.mouse.move(480,350,steps=4);pg.mouse.up();check('dragging moves it and sets no mark',E('__c.sheet.x')<x and E('__c.G.mark===null'))
    for _ in range(12):pg.keyboard.press('-')
    lo=E('__c.sheet.k');check('it stops at the whole wood',pg.is_disabled('#mapOut'));[pg.keyboard.press('+') for _ in range(20)];check('and at the closest',E('__c.sheet.k')>lo*3 and pg.is_disabled('#mapIn'));[pg.keyboard.press('-') for _ in range(20)]
    pt=E("()=>{const s=__c.sheet;return[s.cx+(-14-s.x)*s.k,s.cy+(31-s.z)*s.k]}");pg.mouse.click(*pt);m=E('__c.G.mark');check('a click sets a mark',m and abs(m['x']+14)<1 and abs(m['z']-31)<1,m);check('it says how far',pg.inner_text('#mapD').startswith('Your mark'),pg.inner_text('#mapD'))
    pg.keyboard.press('Escape');check('Esc closes, and not into the menu',mode()=='play')
    E("()=>{const c=__c;c.G.said={oswin:1,hild:1}}");r=E("()=>{const c=__c,{G,P}=c;for(let i=0;i<900&&G.mark;i++){G.yaw=c.guide(G.mark)+Math.PI;c.inp.jy=-1;P.hp=P.max;c.tick(1/30)}c.inp.jy=0;return[G.mark,P.x,P.z]}");check('walking the way reaches the mark and clears it',r[0] is None and abs(r[1]+14)<5 and abs(r[2]-31)<5,r)
    E("__c.setMark({x:500,z:0})");check('no mark outside the wood',E('__c.G.mark.x')<84);E("__c.setMark({x:-20,z:-30})");no=E('__c.saveGame()');open_(pg);E("()=>{document.querySelector('#load').click()}");pg.wait_for_function("__c.G.mode=='play'",timeout=30000);check('the mark is saved',no=='' and E('__c.G.mark&&Math.abs(__c.G.mark.x+20)<1'),no)
    E(START,3);E("()=>{__c.openMap(true)}");pg.mouse.click(450,300);check('the blind mire: no place, no mark',E("__c.G.mark===null&&document.querySelector('#mapMe').hidden&&document.querySelector('#mini').classList.contains('off')"));pg.click('#mapGo')
    E(START,2);r=E("()=>{const c=__c,t=c.W.thornOb,w=c.route({x:-2,z:-58});return w.slice(1).every((p,i)=>{for(let k=0;k<=50;k++)if(Math.hypot(w[i][0]+(p[0]-w[i][0])*k/50-t.x,w[i][1]+(p[1]-w[i][1])*k/50-t.z)<1)return false;return true})}");check('the way goes round the thorns',r is True,r)
    # the camera
    E(START,0);D="()=>{const c=__c;c.step(60);return Math.hypot(c.cam.position.x-c.P.x,c.cam.position.z-c.P.z)}";E("()=>{__c.P.x=0;__c.P.z=46}");d=E(D);pg.mouse.move(450,300);pg.mouse.wheel(0,600);pg.wait_for_function('__c.view.zoom>1.3',timeout=5000);f=E(D);check('the wheel moves the camera away',f>d*1.2,(d,f));pg.wait_for_timeout(600);z=E('__c.view.zoom');open_(pg);check('and it is remembered',abs(E('__c.view.zoom')-z)<1e-6)
    # the view from above
    V="()=>{const c=__c;c.step(90);const p=c.cam.position;return{h:p.y,d:Math.hypot(p.x-c.P.x,p.z-c.P.z),yaw:c.G.yaw,on:c.view.iso,fov:c.cam.fov}}"
    E(START,0);E("()=>{__c.view.zoom=1;__c.G.yaw=1}");low=E(V);pg.keyboard.press('v');top=E(V);check('V looks from above, across',top['on'] and abs(top['yaw']-.7854)<.01 and top['h']>low['h']+8 and top['fov']<low['fov'],(low,top));check('and does not open the menu',mode()=='play')
    E("()=>{__c.G.yaw=2;__c.zoomCam(1.5)}");pg.click('#iso');r=E(V);check('its button puts a turned and zoomed view straight',r['on'] and abs(r['yaw']-.7854)<.01 and abs(r['d']-top['d'])<.2,(r,top))
    pg.mouse.move(300,200);pg.mouse.move(420,260,steps=4);check('the bare mouse does not turn it',abs(E('__c.G.yaw')-.7854)<.01);pg.mouse.down(button='right');pg.mouse.move(500,260,steps=4);pg.mouse.up(button='right');check('a drag with the right button does',abs(E('__c.G.yaw')-.7854)>.05)
    pg.mouse.click(420,300);E('__c.step(5)');check('a click strikes and does not catch the mouse',E('!document.pointerLockElement') and mode()=='play')
    E(START,1);r=E(V);check('it goes along into the next night',r['on'] and abs(r['yaw']-.7854)<.01,r);check('and is kept',E("JSON.parse(localStorage.getItem('wolfshead-view')).iso===true"));pg.click('#iso');r=E(V);check('pressed again it is behind the shoulder',not r['on'] and r['d']<6 and r['fov']==low['fov'],r)
    # fingers
    pg=page(viewport={'width':390,'height':844},has_touch=True,is_mobile=True);open_(pg);E=pg.evaluate;E(START,0);cdp=pg.context.new_cdp_session(pg)
    def pinch(y,x0,x1,wide):
        T=lambda g:[{'x':x0-g,'y':y,'id':0},{'x':x1+g,'y':y,'id':1}];s=cdp.send;s('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':T(0)[:1]});s('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':T(0)})
        for i in range(1,6):s('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':T(wide*i/5)})
        s('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]})
    pinch(400,250,300,30);check('a pinch brings the camera closer',E('__c.view.zoom')<.8,E('__c.view.zoom'));pg.tap('#mini');check('the small map opens the large one',E('__c.G.mode')=='map');k=E('__c.sheet.k');pinch(450,150,230,60);check('a pinch zooms the map and sets no mark',E('__c.sheet.k')>k*1.5 and E('__c.G.mark===null'),(k,E('__c.sheet.k')))
    pg.touchscreen.tap(120,420);check('a tap sets a mark',E('!!__c.G.mark'));pg.tap('#mapX');check('and it can be taken away',E('__c.G.mark===null'));pg.tap('#mapGo');pg.tap('#iso');check('a finger on the button looks from above, once',E('__c.view.iso'))
    for w,h in((390,844),(360,640),(780,360)):
        pg.set_viewport_size({'width':w,'height':h});r=E("()=>{const q=s=>document.querySelector(s).getBoundingClientRect(),a=q('#iso');return ['#mini','#acts #bW','#mn','#snd'].filter(s=>{const b=q(s);return a.left<b.right&&a.right>b.left&&a.top<b.bottom&&a.bottom>b.top})}");check(f'{w}x{h}: the button covers no other',not r,r)
    check('no errors',not errs,errs);b.close()
sys.exit(bool(bad))
