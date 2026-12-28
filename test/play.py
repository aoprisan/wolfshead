"""A bot that plays all ten nights to an ending. Usage: python3 test/play.py [man] [wolf] [mild|even|cruel] [night numbers...]
With numbers it plays only those nights, one at a time, each from a fresh start; -v prints where the bot was each minute."""
import json,sys,time
import http.server,threading,functools,pathlib
ROOT=str(pathlib.Path(__file__).resolve().parent.parent)
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
def serve():
    s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=ROOT));threading.Thread(target=s.serve_forever,daemon=True).start();return s.server_port
from playwright.sync_api import sync_playwright
# plays one night; returns what happened and whether the next one opened
JS=r'''async([style,from,trace])=>{const c=__c,G=c.G,P=c.P;c.hold(true);const wait=ms=>new Promise(r=>setTimeout(r,ms));
if(from!==null){await wait(400);c.card(from,{name:80,max:100,draughts:3})}else if(G.mode=='title')c.play();
for(let i=0;G.mode=='card'&&i<400;i++){const b=document.querySelector('#again');if(!b.disabled)b.click();else await wait(50)}
const night=G.n,log=[],dist=(a,b)=>Math.hypot(a.x-b.x,a.z-b.z);let deaths=0,n=0,beasts=0,lastMode='',blown=0;
let px=0,pz=0,jig=0,lull=0,hp0=0;const D=1/30,LIMIT=30*60*20;
while(n<LIMIT&&G.n==night&&G.mode!='end'&&G.mode!='card'){n++;
 if(G.mode=='talk'){const t=G.talk;t.t=1;const o=document.querySelectorAll('#opts button');if(t.lines[t.i].opts)o[style=='wolf'&&o.length>1?1:0].click();else c.nextLine();c.tick(D);continue}
 if(G.mode=='dead'||G.mode=='lost'){if(lastMode!=G.mode)deaths++;lastMode=G.mode;c.inp.jy=0;c.tick(D);continue}lastMode=G.mode;
 c.inp.jy=0;c.inp.jx=0;if(P.work){c.tick(D);continue}
 const u=G.mode=='play'&&c.usable();if(u&&n%5==0){u.f();c.tick(D);continue}
 const prey=c.cur.t=='siege'||c.cur.t=='escort',foes=[...c.wolves.filter(w=>w.hp>0&&!w.leave&&!w.undying),...c.men.filter(m=>m.hp>0&&(m.st=='hunt'||m.st=='strike'||m.st=='stagger')&&dist(m,P)<9)];
 const f=foes.sort((a,b)=>dist(a,P)-dist(b,P))[0],un=c.wolves.find(w=>w.undying&&!w.leave);
 if(G.blood>=100&&G.beast<=0&&f&&f.hp>30){c.turn();beasts++}
 if(P.hp<45)c.drink();
 if(un&&dist(un,P)<6&&(un.st=='charge'||un.st=='strike')){if(P.wcd<=0&&P.fuel>=6)c.ward();else if(un.st=='strike'&&un.atk>.3&&un.atk<.5)c.dodge()}
 const hp=foes.reduce((s,w)=>s+w.hp,0);lull=hp!=hp0?0:lull+1;hp0=hp; // nobody hurt for a while: go to them
 if(P.sink>.25&&c.objective()[1]){G.yaw=c.guide(c.objective()[1])+Math.PI;c.inp.jy=-1}
 else if(f&&!(un&&dist(f,P)>4)){const d=dist(f,P);G.yaw=Math.atan2(f.x-P.x,f.z-P.z)+Math.PI;if((f.st=='strike'&&f.atk>.3&&f.atk<.5&&Math.random()<.35)||(d<1.2&&Math.random()<.01))c.dodge();else if(d<2.4)c.strike();else if(f.st=='charge'&&d<6&&Math.random()<.02)c.ward();else if(G.beast>0||d>(prey||lull>400?2.2:13))c.inp.jy=-1;if(jig>0){jig--;c.inp.jx=jig%80>40?1:-1;c.inp.jy=-1}if(n%30==0){if(c.inp.jy&&d>3&&Math.hypot(P.x-px,P.z-pz)<.6)jig=30;px=P.x;pz=P.z}}
 else{const o=c.objective()[1];if(o&&!(dist(o,P)<1.6)){let a=c.guide(o);if(jig>0){jig--;a+=1.7*(jig%80>40?1:-1)}G.yaw=a+Math.PI;c.inp.jy=-1}if(n%30==0){if(o&&Math.hypot(P.x-px,P.z-pz)<.6)jig=40+Math.random()*80|0;px=P.x;pz=P.z}}
 c.tick(D);if(n%1800==0)log.push([n/1800,G.si,c.cur.t,P.x|0,P.z|0,P.hp|0,G.name|0,c.wolves.length].join());if(n%600==0)await 0}
if(G.mode=='end')c.step(200);
const ok=G.mode=='end'||G.mode=='card'||G.n!=night;return JSON.stringify({ok,night:night+1,min:+(n/1800).toFixed(1),deaths,name:Math.round(G.name),life:P.max,killed:G.killed||0,mode:G.mode,fin:G.mode=='end'?document.querySelector('#finH').textContent:'',...(ok&&!trace?{}:{ob:c.objective()[0],body:G.den?.body&&[G.den.body.x,G.den.body.z,G.den.told],p:[P.x,P.z],wv:c.wolves.map(w=>[w.st,w.x|0,w.z|0,w.hp]),log:log.slice(trace?0:-5)})})}'''
args=sys.argv[1:];trace='-v' in args;hard=next((a for a in args if a in('mild','even','cruel')),'even');args=[a for a in args if a not in('-v',hard)];nights=[int(a)-1 for a in args if a.isdigit()];styles=[a for a in args if not a.isdigit()] or ['man','wolf'];ENDS={'man':'Edric','wolf':'The wood keeps you'};bad=0
port=serve()
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    for st in styles:
        ctx=b.new_context(viewport={'width':320,'height':240});pg=ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)[:400]+(e.stack or '')[:300]))
        pg.goto(f'http://127.0.0.1:{port}/index.html',wait_until='domcontentloaded');pg.wait_for_function('window.__c',timeout=90000);pg.evaluate('k=>__c.setHard(k)',hard)
        for i in nights or range(10):
            t=time.time();r=json.loads(pg.evaluate(JS,[st,i if nights else None,trace]));good=r['ok'] and not errs and r['night']==i+1
            if i==9 and not nights:good=good and (r['fin']==ENDS[st] or hard=='cruel') # the cruel wood may take the name of even a careful man
            print('ok  ' if good else 'FAIL',st,r,round(time.time()-t),'s',set(errs) or '',flush=True);bad+=not good
            if not r['ok']:break
        ctx.close()
    b.close()
sys.exit(bool(bad))
