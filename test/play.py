"""A bot that plays the game to an ending. Usage: python3 test/play.py man wolf"""
import sys,time
import http.server,threading,functools,pathlib
ROOT=str(pathlib.Path(__file__).resolve().parent.parent)
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
def serve():
    s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=ROOT));threading.Thread(target=s.serve_forever,daemon=True).start();return s.server_port
from playwright.sync_api import sync_playwright
JS=r'''async(style)=>{const c=__c,G=c.G,P=c.P;c.hold(true);c.play();const log=[];let deaths=0,n=0,beasts=0,lastMode='';G.met.hild=G.met.oswin=0;
const go=(x,z)=>{G.yaw=Math.atan2(x-P.x,z-P.z)+Math.PI;c.inp.jy=-1;c.inp.jx=0};let stuck=0,px=0,pz=0,jig=0;const D=1/30;
while(n<30*60*25&&G.mode!='end'){n++;
 if(G.mode=='talk'){const t=G.talk;t.t=1;const o=document.querySelectorAll('#opts button');if(t.lines[t.i].opts)o[style=='wolf'&&o.length>1?1:0].click();else c.nextLine();c.tick(D);continue}
 if(G.mode=='dead'){if(lastMode!='dead')deaths++;lastMode='dead';c.inp.jy=0;c.tick(D);continue}lastMode=G.mode;
 const u=c.usable();if(u&&n%5==0){u.f();c.tick(D);continue}
 const f=c.wolves.filter(w=>w.hp>0&&!w.leave).sort((a,b)=>Math.hypot(a.x-P.x,a.z-P.z)-Math.hypot(b.x-P.x,b.z-P.z))[0];c.inp.jy=0;c.inp.jx=0;
 if(G.blood>=100&&G.beast<=0&&f){c.turn();beasts++}
 if(f){const d=Math.hypot(f.x-P.x,f.z-P.z);G.yaw=Math.atan2(f.x-P.x,f.z-P.z)+Math.PI;if(P.hp<45)c.drink();if(f.st=='strike'&&f.atk>.3&&f.atk<.5&&Math.random()<.35)c.dodge();else if(d<2.4)c.strike();else if(f.st=='charge'&&d<6&&Math.random()<.02)c.ward();else if(G.beast>0||d>13)c.inp.jy=-1}
 else{const o=c.objective()[1];if(o){let a=c.guide(o);if(jig>0){jig--;a+=1.3*(jig%80>40?1:-1)}G.yaw=a+Math.PI;c.inp.jy=-1}if(n%30==0){if(Math.hypot(P.x-px,P.z-pz)<.6)jig=40;px=P.x;pz=P.z}}
 c.tick(D);if(n%1800==0)log.push([n/1800,G.slain,Math.round(P.x),Math.round(P.z),Math.round(P.hp),Math.round(G.name),c.wolves.length].join());if(n%600==0)await 0}
c.step(200);return JSON.stringify({min:+(n/1800).toFixed(1),mode:G.mode,slain:G.slain,deaths,beasts,name:Math.round(G.name),fin:document.querySelector('#fin h2').textContent,dens:G.mode=='end'?0:Object.entries(c.DENS).map(([k,d])=>[k,d.on,d.left,d.told,d.dead,d.body&&[d.body.x|0,d.body.z|0,d.body.done]]),wv:c.wolves.map(w=>[w.st,w.x|0,w.z|0,w.hp,w.leave]),ob:G.mode=='end'?0:c.objective()[0],p:[P.x,P.z],log:G.mode=='end'?0:log.slice(-4)})}'''
port=serve()
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    for st in sys.argv[1:] or ['man','wolf']:
        pg=b.new_page(viewport={'width':320,'height':240});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)[:400]+(e.stack or '')[:300]));pg.route('**/*googleapis*/**',lambda r:r.abort());pg.route('**/*jsdelivr*/**',lambda r:r.abort())
        pg.goto(f'http://127.0.0.1:{port}/index.html',wait_until='domcontentloaded');pg.wait_for_function('window.__c',timeout=90000);t=time.time();print(st,pg.evaluate(f'({JS})("{st}")'),round(time.time()-t),'s',set(errs));pg.close()
    b.close()
