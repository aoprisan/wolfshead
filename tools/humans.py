"""Recasts the CC0 MakeHuman people as the folk of a fourteenth-century hamlet: new clothes, cloaks, fur, beards."""
import numpy as np,copy
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
import pack,fur
B=['hip','torso','head','armL','armR','foreL','foreR','legL','legR','shinL','shinR'];SRC=pack.read('humans_src.json')
rng=np.random.default_rng(11)
def comp(m):
    N=len(m['p']);_,u=np.unique(np.round(m['p']*3000).astype(int),axis=0,return_inverse=True);u=u.ravel();f=u[m['f']];n=u.max()+1
    return connected_components(coo_matrix((np.ones(len(f)*2),(np.r_[f[:,0],f[:,1]],np.r_[f[:,1],f[:,2]])),(n,n)),False)[1][u]
def part(kind,mat,ids=None,to=None,col=None,keep=.0,g=None):
    m=next(x for x in SRC[kind]['meshes'] if x['mat']==mat);m=copy.deepcopy(m)
    if ids is not None:m=cut(m,np.isin(comp(m),ids))
    if to:m['mat']=to
    if col is not None:
        l=m['c'].mean(1,keepdims=True);l=l/max(l.mean(),1e-4);m['c']=np.clip(np.array(col)*(l*.6+.4),0,1.2)
    if g is not None:m['g'][:]=g
    return m
def cut(m,q):
    r=np.cumsum(q)-1;f=m['f'][q[m['f']].all(1)];o={k:(m[k] if k=='mat' else m[k][q]) for k in m if k!='f'};o['f']=r[f];return o
def inflate(m,d,mat,col,uvs=6):
    m=copy.deepcopy(m);m['p']=m['p']+m['n']*np.reshape(d,(-1,1));m['mat']=mat;m['c'][:]=np.array(col);m['uv']=np.stack([np.arctan2(m['p'][:,2],np.abs(m['p'][:,0])-.3)*.35,m['p'][:,1]],1)*uvs;return m
def grime(m,y0,y1,k=.35): # mud on the hem
    t=np.clip((y1-m['p'][:,1]+.05*np.sin(m['p'][:,0]*37))/(y1-y0),0,1)[:,None];m['c']=m['c']*(1-t*(1-k))+np.array([.03,.022,.014])*t;return m
def cape(K,col,hem,front=1.25,w=.36,d=.27,neck=.09,nt=44,nv=16,fold=.028,sway=.045,full=False,push=0,bust=0):
    a=np.array(K['joints']['armL']);h=np.array(K['joints']['head']);ty=a[1];ny=h[1]-.045;P=[];U=[];S=[];si=[];sw=[];V=[]
    for j in range(nv):
        v=j/(nv-1)
        for i in range(nt):
            op=front*(.45+.55*min(1,v*4)) if not full else front;t=op+(6.283-2*op)*i/(nt-1);s,c=np.sin(t),np.cos(t)
            if v<.22:
                q=v/.22;e=np.sin(q*1.571);rx=neck+(a[0]+.06-neck)*e;rz=neck*.9+(.155+bust-neck*.9)*e;y=ny-(ny-ty-.02)*(1-np.cos(q*1.571))
            else:
                q=(v-.22)/.78;rx=a[0]+.06+(w-a[0]-.085)*q**.8;rz=.155+bust+(d-.155-bust)*q;y=ty+.02+(hem-ty-.02)*q+ (.03*np.sin(t*9)*q)
            f=fold*np.sin(t*13+np.sin(t*4)*1.3)*np.clip((v-.12)*1.6,0,1);x=s*(rx+f);z=c*(rz+f)-.015-.03*np.clip((v-.25),0,1)-push*np.clip(v-.2,0,1)
            P.append((x,y,z));U.append((t*1.6,v*4));S.append(sway*np.clip(v-.25,0,1)**1.5);V.append(v)
            side=np.clip(abs(s)-.35,0,1)*np.clip(1-abs(v-.24)/.16,0,1)*.55;lo=np.clip((v-.45)*1.2,0,.6);A=3 if x>0 else 4;L=7 if x>0 else 8
            ids=[1,A,0,L];ww=[max(0,1-side-lo),side,lo*.5,lo*.5];si.append(ids);sw.append(ww)
    P=np.array(P);F=[]
    for j in range(nv-1):
        for i in range(nt-1):k=j*nt+i;F+=[[k,k+nt,k+1],[k+1,k+nt,k+nt+1]]
    F=np.array(F);n=np.zeros_like(P);fn=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]);[np.add.at(n,F[:,i],fn) for i in range(3)];n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)
    if (n*np.stack([P[:,0],0*P[:,0],P[:,2]],1)).sum()<0:n=-n;F=F[:,::-1]
    tone=(.75+.35*rng.random(len(P)))*(.62+.5*np.clip(np.sin(np.arctan2(P[:,0],P[:,2])*13)*.5+.5,0,1));m=dict(mat='cloth',p=P,n=n,uv=np.array(U),c=np.array(col)*tone[:,None],g=np.zeros(len(P)),s=np.array(S),si=np.array(si),sw=np.array(sw,float),f=F);m['v']=np.array(V);return m
def pelt(m,dens,L,count,col,W=.016,flow=(0,-1,0),lift=.45,droop=.2,grey=.2,outward=False,z=0):
    dens=np.asarray(dens,float);P,N,ix=fur.scatter(m['p'],m['n'],m['f'],dens,count,rng);l=L*rng.uniform(.7,1.3,count);c=np.array(col)*rng.uniform(.55,1.3,count)[:,None];c[rng.random(count)<grey]*=1.8;F=np.tile(np.array(flow,float),(count,1))
    if outward:F=F+N*np.array([1,0,1])*.4
    r=fur.cards(P+N*z,N,F,l,np.full(count,W),c,m['si'][ix],m['sw'][ix],rng,lift=lift,droop=droop);return r
def drop(m):m.pop('v',None);return m
def kind(src,ms,tex):K=SRC[src];return dict(joints=K['joints'],rot=K['rot'],palmR=K['palmR'],palmL=K['palmL'],top=K['top'],skin=tex,meshes=[drop(m) for m in ms])
def face(m,lo,hi,z,x=.09):p=m['p'];return ((p[:,1]>lo)&(p[:,1]<hi)&(p[:,2]>z)&(np.abs(p[:,0])<x)).astype(float)
def build():
    O={}
    # the woodward
    K=SRC['fallen'];sk=part('fallen','skin');w=lambda m,ids:(np.isin(m['si'],ids)*m['sw']).sum(1);hj=K['joints']['head'][1]
    arm=w(sk,[3,4])+w(sk,[1]);fo=w(sk,[5,6]);p=sk['p'];far=np.abs(p[:,0])<.475;body=(p[:,1]<K['joints']['head'][1]-.035)
    sl=cut(sk,body&far);r=np.abs(sl['p'][:,0]);sl=inflate(sl,.014+.010*np.sin(r*70+sl['p'][:,1]*50)+.012*np.clip((r-.36)/.1,0,1),'cloth',(.075,.060,.043))
    sk2=cut(sk,~(body&(np.abs(p[:,0])<.44)));tun=part('fallen','metal',[9],'cloth',(.075,.060,.043));tun['p']=tun['p']+tun['n']*.012;tun['uv']=tun['uv']*1.0
    skirt=part('fallen','leather',[0],'cloth',(.070,.055,.040));skirt['p'][:,0]*=1.02
    hose=part('fallen','leather',[1],'cloth',(.035,.033,.032));boots=part('fallen','metal',[3,22],'leather',(.055,.034,.022));belt=part('fallen','leather',[2],None,(.06,.032,.018))
    cp=cape(K,(.075,.082,.092),.48,front=1.75,push=.05);mant=pelt(cp,(cp['v']>.05)*(cp['v']<.36)*1.,.10,1500,(.060,.052,.046),W=.017,grey=.22,outward=True)
    hood=cut(cp,cp['v']<.4);hood=copy.deepcopy(hood);hood['p']=hood['p']+hood['n']*.02;hood['p'][:,2]-=.02;hood['c']*=.8
    hair=part('fallen','hair',None,None,(.030,.019,.012));beard=pelt(sk,face(sk,hj-.004,hj+.052,.075)+ .5*face(sk,hj+.03,hj+.085,.05)*(np.abs(p[:,0])>.045)*(np.abs(p[:,0])<.072),.030,420,(.035,.022,.015),W=.010,lift=.35,droop=.3,grey=.08)
    grime(boots,.0,.35);grime(cp,.25,.75);grime(skirt,.65,.8,.8)
    O['woodward']=kind('fallen',[sk2,part('fallen','plain'),sl,tun,skirt,hose,boots,belt,cp,mant,hair,beard],'skin_m')
    # Hild the healer
    K=SRC['strigoi'];sk=part('strigoi','skin');p=sk['p'];gown=(.105,.050,.036);cl=part('strigoi','cloth',[1,6,7,2],None,gown);grime(cl,0,.35)
    sh=cape(K,(.115,.105,.088),.80,front=.10,w=.35,d=.30,fold=.02,sway=.02,neck=.082,bust=.055);up=cut(sk,(p[:,1]>1.28)&(p[:,1]<K['joints']['head'][1]-.03));up=inflate(up,.007,'cloth',(.30,.28,.24))
    eyes=part('strigoi','plain',[5,2]);hair=part('strigoi','hair',None,None,(.055,.026,.013))
    O['hild']=kind('strigoi',[sk,eyes,cl,up,sh,hair,part('strigoi','leather')],'skin_f')
    # Alys, who was the miller's wife
    sk=part('strigoi','skin');sk['c']=sk['c']*np.array([.70,.74,.76]);cl=part('strigoi','cloth',[1,6,7,2],None,(.20,.185,.16));cl['c'][(np.sin(cl['p'][:,0]*31)+np.sin(cl['p'][:,1]*23+2)+np.sin(cl['p'][:,2]*27+np.sin(cl['p'][:,1]*60)*.8))>1.9]=[.085,.012,.008];grime(cl,0,.5)
    eyes=part('strigoi','plain',[5,2]);O['alys']=kind('strigoi',[sk,eyes,cl,part('strigoi','hair',None,None,(.13,.085,.04))],'skin_f')
    # Father Oswin
    K=SRC['priest'];hj=K['joints']['head'][1];blk=(.022,.020,.020);cl=part('priest','cloth',[1,5,0,2],None,blk);grime(cl,0,.3,.7);ca=part('priest','gold',None,'cloth',(.018,.016,.017));st=part('priest','cloth',[4],None,(.17,.15,.115));sk=part('priest','skin');p=sk['p']
    ton=((p[:,1]>hj+.075)&(p[:,1]<hj+.175)&(p[:,2]<.075)&(np.abs(p[:,0])<.12))*1.;hr=pelt(sk,ton,.035,700,(.20,.19,.175),W=.012,lift=.18,droop=.35,grey=.3)
    O['oswin']=kind('priest',[sk,part('priest','plain'),cl,ca,st,hr,part('priest','leather')],'skin_old')
    # Wat the charcoal burner
    sk=part('zealot','skin');sk['c']*=np.array([.62,.56,.50]);cl=part('zealot','cloth',None,None,None);cl['c']*=np.array([.62,.58,.55]);grime(cl,0,.4);O['wat']=kind('zealot',[sk,part('zealot','plain'),cl,part('zealot','leather')],'skin_old')
    # the men the wolves were
    for name,tone,hc,L,g in(('harry',(1.55,1.38,1.25),(.24,.23,.21),.05,.4),('anselm',(1.75,1.55,1.42),(.035,.022,.014),.045,.05)):
        K=SRC['thrall'];hj=K['joints']['head'][1];sk=part('thrall','skin');p=sk['p'];sk['c']=np.array([.50,.44,.39])*np.array(tone)*(.85+.25*np.sin(p[:,1:2]*19+p[:,0:1]*13));bl=(np.sin(p[:,0]*29+1)+np.sin(p[:,1]*17)+np.sin(p[:,2]*33+np.sin(p[:,1]*90)*.6))>2.1;sk['c'][bl]=[.16,.02,.014]
        sc=((p[:,1]>hj+.085)&(p[:,2]<.10))*1.+((p[:,1]>hj+.02)&(p[:,1]<hj+.09)&(p[:,2]<.03))*1.;hr=pelt(sk,sc,L,900,hc,W=.013,lift=.15,droop=.3,grey=g);bd=pelt(sk,face(sk,hj-.0,hj+.05,.07),.05,320,hc,W=.010,lift=.3,droop=.4,grey=g)
        cl=part('thrall','cloth',[0],None,(.10,.085,.065));O[name]=kind('thrall',[sk,part('thrall','plain'),cl,hr,bd],'skin_old' if name=='harry' else 'skin_m')
    eye=next(m for m in SRC['zealot']['meshes'] if m['mat']=='plain')['c'][:432]
    for K in O.values():
        for m in K['meshes']:
            if m['mat']=='plain' and len(m['p'])==432:m['c']=eye*np.array([.8,.85,.9]);m['g'][:]=0
    # join meshes that share a surface, so each person is only a few draw calls
    for K in O.values():
        by={}
        for m in K['meshes']:by.setdefault(m['mat'],[]).append(m)
        out=[]
        for k,ms in by.items():
            o=0;fs=[]
            for m in ms:fs.append(m['f']+o);o+=len(m['p'])
            out.append({**{q:np.concatenate([np.asarray(m[q]) for m in ms]) for q in('p','n','uv','c','g','s','si','sw')},'mat':k,'f':np.concatenate(fs)})
        K['meshes']=out;K['bones']=B
        K['rot']={b:K['rot'][b] for b in B}
    return O
