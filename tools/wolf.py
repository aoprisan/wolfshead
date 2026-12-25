"""Sculpts the werewolf as a signed distance field, meshes it, skins it and covers it in fur."""
import numpy as np,fast_simplification
from skimage.measure import marching_cubes
import fur
BON=['hip','torso','neck','head','jaw','armL','armR','foreL','foreR','handL','handR','legL','legR','shinL','shinR','footL','footR','tail']
PAR=dict(torso='hip',neck='torso',head='neck',jaw='head',tail='hip',**{a+s:b+(s if b in('arm','fore','leg','shin') else '') for s in'LR' for a,b in(('arm','torso'),('fore','arm'),('hand','fore'),('leg','hip'),('shin','leg'),('foot','shin'))})
J=dict(hip=(0,1.08,-.05),torso=(0,1.30,-.08),neck=(0,1.70,.05),head=(0,1.87,.17),jaw=(0,1.85,.23),tail=(0,1.08,-.15),arm=(.235,1.62,.01),fore=(.335,1.27,-.05),hand=(.375,.90,.05),leg=(.135,1.02,-.03),shin=(.185,.66,.16),foot=(.175,.30,-.14))
# capsule: bone, a, ra, b, rb, blend
C=[]
def c(b,a,ra,e,rb,k=.05):C.append((b,np.array(a,float),ra,np.array(e,float),rb,k))
c('hip',(0,1.12,-.05),.125,(0,1.02,-.05),.125);c('hip',(0,1.18,-.045),.105,(0,1.30,-.05),.098,.07)
c('torso',(0,1.30,-.05),.098,(0,1.46,-.02),.155,.07);c('torso',(.05,1.46,.0),.15,(.07,1.58,.0),.142,.06);c('torso',(0,1.52,-.09),.12,(0,1.64,-.06),.12,.07)
c('torso',(.05,1.57,.10),.07,(.13,1.56,.075),.07,.04);c('torso',(.10,1.68,-.05),.075,(.19,1.655,-.02),.07,.05);c('torso',(.13,1.44,-.06),.085,(.10,1.30,-.06),.05,.05)
c('neck',(0,1.68,.01),.105,(0,1.82,.12),.092,.06);c('neck',(0,1.76,-.01),.075,(0,1.90,.10),.07,.05)
c('head',(0,1.915,.18),.083,(0,1.905,.235),.074,.03);c('head',(0,1.895,.27),.054,(0,1.862,.43),.029,.028);c('head',(.028,1.872,.27),.034,(.012,1.850,.43),.021,.02)
c('head',(.022,1.937,.285),.018,(.066,1.945,.235),.021,.018);c('head',(.055,1.88,.20),.045,(.052,1.875,.25),.034,.03);c('head',(0,1.872,.452),.017,(0,1.866,.462),.015,.012)
c('head',(.055,1.975,.155),.031,(.088,2.085,.115),.007,.022);c('head',(.040,1.972,.165),.02,(.072,2.05,.128),.008,.015)
c('jaw',(.03,1.838,.23),.03,(.012,1.795,.39),.016,.02);c('jaw',(0,1.835,.24),.028,(0,1.795,.385),.017,.02)
c('arm',(.225,1.62,.0),.085,(.28,1.50,-.01),.066,.05);c('arm',(.29,1.46,.012),.052,(.325,1.33,-.02),.045,.04);c('arm',(.285,1.48,-.045),.045,(.33,1.32,-.06),.04,.04)
c('fore',(.335,1.27,-.05),.047,(.352,1.16,-.015),.057,.03);c('fore',(.352,1.16,-.015),.055,(.374,.92,.045),.031,.03)
c('hand',(.375,.90,.05),.032,(.378,.82,.068),.044,.025)
for i,(z,l) in enumerate([(-.022,.12),(.014,.145),(.05,.145),(.086,.125)]):
    a=(.378+.012*(i%2),.80,.052+z*.9);m=(.392,.80-l*.52,.066+z*1.25);e=(.378,.80-l,.092+z*1.35);c('hand',a,.019,m,.0165,.012);c('hand',m,.0165,e,.012,.008)
c('hand',(.352,.85,.09),.018,(.335,.785,.135),.013,.012)
c('leg',(.125,1.05,-.05),.115,(.165,.84,.055),.090,.05);c('leg',(.15,.96,.02),.085,(.185,.68,.155),.056,.04);c('leg',(.14,.98,-.10),.075,(.175,.76,.03),.05,.05)
c('shin',(.185,.66,.155),.053,(.182,.52,.02),.056,.03);c('shin',(.182,.55,.055),.05,(.176,.33,-.115),.028,.03)
c('foot',(.175,.30,-.14),.034,(.176,.10,-.035),.031,.02);c('foot',(.176,.10,-.035),.034,(.180,.045,.05),.036,.025)
for i,x in enumerate((-.05,-.017,.017,.05)): c('foot',(.18+x*.7,.05,.05),.024,(.18+x*1.25,.026,.155-abs(x)*.6),.018,.012)
c('tail',(0,1.08,-.14),.042,(0,.90,-.28),.034,.04);c('tail',(0,.90,-.28),.034,(0,.64,-.33),.014,.03)
def cap(p,a,ra,b,rb):
    ab=b-a;t=np.clip(((p-a)@ab)/(ab@ab),0,1);return np.linalg.norm(p-a-t[:,None]*ab,axis=1)-(ra+(rb-ra)*t)
def field(p,per=False):
    q=p.copy();q[:,0]=np.abs(q[:,0]);d=np.full(len(q),9.);D={}
    for b,a,ra,e,rb,k in C:
        x=cap(q,a,ra,e,rb)
        if per:D[b]=np.minimum(D.get(b,9.),x)
        # the jaw keeps a gap from the skull so the mouth can open
        kk=k if b!='jaw' else .012
        h=np.clip(.5+.5*(d-x)/kk,0,1);d=d*(1-h)+x*h-kk*h*(1-h)
    # eye sockets, ribs, sinew
    e=np.linalg.norm(q-np.array([.043,1.916,.292]),axis=1)-.017;h=np.clip(.5-.5*(d+e)/.012,0,1);d=d*(1-h)-e*h+.012*h*(1-h)
    rib=np.exp(-((q[:,1]-1.45)/.11)**2)*np.clip((q[:,0]-.04)/.06,0,1);d+=rib*.0055*np.sin(q[:,1]*150+q[:,2]*38)
    d+=.0016*np.sin(q[:,1]*61+q[:,0]*40)*np.sin(q[:,2]*77+q[:,1]*20)
    return (d,D) if per else d
def cone(a,b,r,n=6):
    a,b=np.array(a,float),np.array(b,float);d=b-a;u=np.cross(d,[.3,.2,.9]);u/=np.linalg.norm(u);v=np.cross(d,u);v/=np.linalg.norm(v);m=(a+b)/2
    P=[a+r*(u*np.cos(t)+v*np.sin(t)) for t in np.arange(n)*6.283/n]+[b];P=np.array(P);F=[[i,(i+1)%n,n] for i in range(n)];N=P-a;N[n]=d;return P,N/np.linalg.norm(N,axis=1,keepdims=True),np.array(F)
def ball(o,r,n=10):
    P=[];
    for i in range(n+1):
        for j in range(n*2):t=np.pi*i/n;f=np.pi*j/n;P.append((np.sin(t)*np.cos(f),np.cos(t),np.sin(t)*np.sin(f)))
    P=np.array(P);F=[]
    for i in range(n):
        for j in range(n*2):a=i*n*2+j;b=i*n*2+(j+1)%(n*2);F+=[[a,b,a+n*2],[b,b+n*2,a+n*2]]
    return np.array(o)+P*r,P,np.array(F)[:,::-1]
def build():
    rng=np.random.default_rng(5);h=.0125;lo=np.array([-.55,-.02,-.45]);sh=np.array([89,175,82]);
    g=np.stack(np.meshgrid(*[lo[i]+np.arange(sh[i])*h for i in range(3)],indexing='ij'),-1).reshape(-1,3)
    v,f,_,_=marching_cubes(field(g).reshape(sh),0,spacing=(h,)*3);v=v+lo
    # finer head
    v,f=fast_simplification.simplify(v.astype('f4'),f.astype('i4')[:, ::1],target_count=15000);v=v.astype(float)
    for _ in range(3):  # pull back onto the surface
        e=.002;d=field(v);gr=np.stack([field(v+np.eye(3)[i]*e)-field(v-np.eye(3)[i]*e) for i in range(3)],1);gr/=np.maximum(np.linalg.norm(gr,axis=1,keepdims=True),1e-9);v-=gr*np.clip(d,-.01,.01)[:,None]
    fn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);
    if ((fn*gr[f[:,0]]).sum(1)<0).mean()>.5:f=f[:,::-1]
    n=gr;_,D=field(v,True);left=v[:,0]>0;W=np.zeros((len(v),len(BON)))
    dm=np.min(np.stack(list(D.values())),0)
    for b,d in D.items():
        w=np.exp(-np.maximum(d-dm,0)/.02)
        if b in('arm','fore','hand','leg','shin','foot'):
            W[:,BON.index(b+'L')]=np.where(left,w,0);W[:,BON.index(b+'R')]=np.where(left,0,w)
        else:W[:,BON.index(b)]=w
    W[W<.02]=0;si=np.argsort(-W,1)[:,:4];sw=np.take_along_axis(W,si,1);sw/=sw.sum(1,keepdims=True);dom=np.array(BON)[si[:,0]]
    ns=np.sin(v[:,0]*31+v[:,1]*17)*np.sin(v[:,1]*23+v[:,2]*29)*.5+.5
    col=np.array([.055,.047,.042])*(.6+.7*ns)[:,None];muz=(v[:,2]>.34)&(v[:,1]>1.7);col[muz]*=.6;nose=(v[:,2]>.443)&(v[:,1]>1.8);col[nose]=.008;sk=np.isin(dom,['handL','handR','footL','footR']);col[sk]=np.array([.05,.04,.036])
    # inside of the mouth reads wet and red
    inn=(v[:,2]>.27)&(np.abs(v[:,0])<.022)&(np.abs(v[:,1]-(1.838-.0*(v[:,2]-.27)))<.02)&(v[:,2]<.42);col[inn]=[.09,.012,.012]
    body=dict(mat='hide',p=v,n=n,uv=np.where(((v[:,2]>.16)&(v[:,1]>1.74))[:,None],np.stack([np.arctan2(v[:,0],v[:,1]-1.86)*.5,-v[:,2]*4],1),np.stack([np.arctan2(v[:,0],v[:,2]+.05)*1.2,v[:,1]*3],1)),c=col,g=np.zeros(len(v)),s=np.zeros(len(v)),si=si,sw=sw,f=f)
    # flow of the coat, length and density
    fl=np.zeros_like(v);fl[:]=(0,-1,-.15);
    for b,d in dict(arm=(.3,-1,0),fore=(.1,-1,-.25),hand=(0,-1,.2),leg=(.05,-.9,.1),shin=(0,-.9,-.5),foot=(0,-1,.3),tail=(0,-1,-.4),neck=(0,-1,-.45),head=(0,-.1,-1),jaw=(0,-.6,-.6)).items():
        fl[np.char.startswith(dom,b)]=d
    back=np.clip(-n[:,2]*.6+.5,0,1);L=np.full(len(v),.075)+back*.045
    st=lambda b:np.char.startswith(dom,b)
    L[st('neck')]=.15;L[(dom=='torso')&(v[:,1]>1.56)]=.14;L[(dom=='torso')&(n[:,2]>.3)&(v[:,1]<1.52)]=.05;L[st('arm')]=.085;L[st('fore')]=.085;L[st('hand')]=.03;L[st('leg')]=.08;L[st('shin')]=.07;L[st('foot')]=.035;L[st('tail')]=.13
    hd=st('head')|st('jaw');L[hd]=np.clip(.085-(v[hd,2]-.10)*.33,.012,.085);L[hd&(v[:,1]>1.985)]=.028
    de=.5/np.maximum(L,.03)**.9;de[nose]=0;de[inn]=0;de[muz]*=1.6;de[(dom=='torso')&(n[:,2]>.35)&(v[:,1]<1.5)]*=.6;de[sk&(v[:,1]<.86)&(v[:,1]>.2)]*=.12;de[(v[:,1]<.07)]*=.15
    eye=np.linalg.norm(np.abs(v)*[1,1,1]-[.043,1.916,.292],axis=1)<.024;de[eye]=0
    P,N,ix=fur.scatter(v,n,f,de,7800,rng);l=L[ix]*rng.uniform(.75,1.3,len(ix))
    tone=rng.uniform(.55,1.25,len(ix))*(.75+.5*ns[ix]);g0=np.where(rng.random(len(ix))<.18,1.9,1.)
    base=np.array([.120,.105,.092])*(tone*g0)[:,None];saddle=np.clip(-N[:,2],0,1);base*=(1-.45*saddle)[:,None];base[N[:,2]>.4]*=1.25
    fr=fur.cards(P,N,fl[ix],l,np.clip(l*.24,.006,.021),base,si[ix],sw[ix],rng,lift=.38,droop=.16,seg=2,sway=.006)
    # eyes, teeth, claws
    parts=[]
    def add(PNF,bone,col,gl=0):
        p,nn,ff=PNF;k=len(p);s=np.zeros((k,4),int);s[:,0]=BON.index(bone);w=np.zeros((k,4));w[:,0]=1;parts.append(dict(p=p,n=nn,uv=np.zeros((k,2)),c=np.tile(np.array(col,float),(k,1)),g=np.full(k,float(gl)),s=np.zeros(k),si=s,sw=w,f=ff))
    bone=(.42,.37,.27)
    for s in(-1,1):
        add(ball((s*.041,1.915,.288),.0125),'head',(1.,.58,.16),1.6);add(ball((s*.0425,1.9155,.2995),.0028,6),'head',(.0,.0,.0))
        for i,(z,l) in enumerate([(.428,.036),(.405,.014),(.385,.014),(.365,.017),(.345,.017),(.325,.015)]):
            x=.012+(.43-z)*.17;add(cone((s*x,1.850-(.43-z)*-.02,z),(s*x*1.02,1.850-l,z+.004),.0055),'head',bone)
        for i,(z,l) in enumerate([(.392,.032),(.37,.012),(.35,.014),(.33,.014),(.31,.012)]):
            x=.010+(.40-z)*.17;add(cone((s*x,1.803+(.39-z)*.24,z),(s*x*1.05,1.803+(.39-z)*.24+l,z+.004),.005),'jaw',bone)
        S='L' if s>0 else 'R'
        for (z,l) in [(-.022,.12),(.014,.145),(.05,.145),(.086,.125)]:
            e=np.array((.378,.80-l,.092+z*1.35));add(cone((s*e[0],e[1]+.012,e[2]-.004),(s*(e[0]-.022),e[1]-.055,e[2]+.03),.0105),'hand'+S,(.035,.03,.027))
        add(cone((s*.337,.79,.133),(s*.312,.742,.165),.0095),'hand'+S,(.035,.03,.027))
        for x in(-.05,-.017,.017,.05):add(cone((s*(.18+x*1.25),.028,.155-abs(x)*.6),(s*(.18+x*1.35),.004,.215-abs(x)*.6),.0105),'foot'+S,(.035,.03,.027))
    off=0;M=[]
    for q in [body,fr]+parts: # a heavier head
        h=(np.isin(q['si'],[BON.index('head'),BON.index('jaw')])*q['sw']).sum(1)[:,None];c0=np.array(J['head'],float);q['p']=q['p']+(q['p']-c0)*np.array([.20,.16,.16])*h
    for q in parts:q['f']=q['f']+off;off+=len(q['p'])
    plain={k:np.concatenate([q[k] for q in parts]) for k in parts[0]};plain['mat']='plain'
    Q={}
    for b in BON:
        r=b.rstrip('LR') if b[-1] in'LR' and b[:-1] in J else b;x=np.array(J[r],float)
        if b[-1]=='R' and r!=b:x[0]*=-1
        Q[b]=x.tolist()
    I=[1,0,0,0,1,0,0,0,1]
    return dict(bones=BON,parent=PAR,joints=Q,rot={b:I for b in BON},meshes=[body,fr,plain])
