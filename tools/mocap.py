"""Turns CMU motion capture into small looping clips for the 11-bone people. Usage: mocap.py <cmu repo>"""
import sys,subprocess,json,numpy as np
def load(repo,name):
    t=subprocess.run(['git','-C',repo,'show',f'HEAD:data/{name.split("_")[0].zfill(3)}/{name}.bvh'],capture_output=True,text=True,check=True).stdout.split('\n')
    J=[];st=[];i=0
    while 'MOTION' not in t[i]:
        w=t[i].split()
        if w and w[0] in('ROOT','JOINT','End'):J.append(dict(n=w[1] if w[0]!='End' else J[st[-1]]['n']+'_end',p=st[-1] if st else -1,ch=[]));st.append(len(J)-1)
        elif w and w[0]=='OFFSET':J[st[-1]]['o']=np.array([float(x) for x in w[1:]])
        elif w and w[0]=='CHANNELS':J[st[-1]]['ch']=w[2:]
        elif w and w[0]=='}':st.pop()
        i+=1
    ft=float(t[i+2].split()[-1]);D=np.array([[float(x) for x in l.split()] for l in t[i+3:] if l.strip()]);n=len(D);R=[];P=[];c=0
    def ax(a,q):
        q=np.radians(q);C,S=np.cos(q),np.sin(q);M=np.zeros((n,3,3));k='XYZ'.index(a);u,v=(k+1)%3,(k+2)%3;M[:,k,k]=1;M[:,u,u]=C;M[:,v,v]=C;M[:,u,v]=-S;M[:,v,u]=S;return M
    for j in J:
        r=np.tile(np.eye(3),(n,1,1));o=np.tile(j['o'],(n,1))
        for ch in j['ch']:
            x=D[:,c];c+=1
            if 'pos' in ch:
                if ch[0]=='X':o=np.zeros((n,3))
                o[:,'XYZ'.index(ch[0])]=x
            else:r=r@ax(ch[0],x)
        if j['p']<0:R.append(r);P.append(o)
        else:R.append(R[j['p']]@r);P.append(P[j['p']]+(R[j['p']]@o[...,None])[...,0])
    return {j['n']:p for j,p in zip(J,P)},ft
nz=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def frame(up,right): # columns x,y,z ; x is the character's left
    y=nz(up);x=nz(right-(right*y).sum(-1,keepdims=True)*y);return np.stack([x,y,np.cross(x,y)],-1)
def swing(d): # smallest turn taking -Y to d, as a matrix
    a=np.array([0,-1.,0]);v=np.cross(np.tile(a,(len(d),1)),d);c=d@a;K=np.zeros((len(d),3,3));K[:,0,1]=-v[:,2];K[:,0,2]=v[:,1];K[:,1,0]=v[:,2];K[:,1,2]=-v[:,0];K[:,2,0]=-v[:,1];K[:,2,1]=v[:,0];return np.eye(3)+K+K@K/(1+c)[:,None,None]
def quat(M):
    from scipy.spatial.transform import Rotation as Q;q=Q.from_matrix(M).as_quat()
    for i in range(1,len(q)):
        if q[i]@q[i-1]<0:q[i]*=-1
    return q
def clip(repo,name,a=None,b=None,loop=True,span=(.8,1.6)):
    P,ft=load(repo,name);g=lambda k:P[k];step=max(1,round(1/30/ft));T=np.transpose
    hipL,hipR=g('LeftUpLeg'),g('RightUpLeg');mid=(hipL+hipR)/2;fw=nz(np.cross(nz(hipL-hipR),[0,1,0]));yaw=np.arctan2(fw[:,0],fw[:,2])
    if loop:yaw=np.full(len(yaw),np.unwrap(yaw).mean()) if a is None else np.full(len(yaw),np.unwrap(yaw)[a:b].mean())
    c,s=np.cos(-yaw),np.sin(-yaw);Y=np.zeros((len(yaw),3,3));Y[:,0,0]=c;Y[:,0,2]=s;Y[:,2,0]=-s;Y[:,2,2]=c;Y[:,1,1]=1
    r=lambda v:(Y@v[...,None])[...,0];A=lambda x,y:nz(r(g(y)-g(x)))
    neck='Neck' if 'Neck' in P else 'Neck1';HB=frame(r(g('Spine')-mid)*0+[0,1.,0]+.0*r(g('Spine')-mid),r(hipL-hipR));up=r(g(neck)-mid);TB=frame(up,r(g('LeftArm')-g('RightArm')));hd='Head';he=[k for k in P if k.startswith('Head') and k.endswith('_end')];HD=frame(r(g(he[0])-g(hd)) if he else up,r(g('LeftArm')-g('RightArm')))
    L={'hip':HB,'torso':T(HB,(0,2,1))@TB,'head':T(TB,(0,2,1))@HD}
    for S,n in(('L','Left'),('R','Right')):
        for par,x,y,(u,k,e) in((TB,'arm','fore',(n+'Arm',n+'ForeArm',n+'Hand')),(HB,'leg','shin',(n+'UpLeg',n+'Leg',n+'Foot'))):
            d=(T(par,(0,2,1))@A(u,k)[...,None])[...,0];q=swing(d);G=par@q;d2=(T(G,(0,2,1))@A(k,e)[...,None])[...,0];L[x+S]=q;L[y+S]=swing(d2)
    leg=np.linalg.norm(g('LeftUpLeg')-g('LeftLeg'),axis=1).mean()+np.linalg.norm(g('LeftLeg')-g('LeftFoot'),axis=1).mean();h=(mid[:,1]-min(P['LeftFoot'][:,1].min(),P['RightFoot'][:,1].min()))/leg;pos=r(mid)
    ph=(r(g('LeftFoot')-g('RightFoot')))[:,2]
    if a is None:a,b=0,len(ph)
    if loop: # one stride: best matching pair of frames
        lo,hi=int(span[0]/ft),int(span[1]/ft);best=(9e9,)
        X=np.concatenate([L[k][a:b].reshape(b-a,9) for k in L],1);V=np.gradient(X,axis=0)*.15/ft/8
        for i in range(0,b-a-hi-2,4):
            for q in range(lo,hi,2):
                if i+q<b-a:
                    e=((X[i]-X[i+q])**2).sum()+((V[i]-V[i+q])**2).sum()
                    if e<best[0]:best=(e,i,q)
        _,i,q=best;a,b=a+i,a+i+q;n=max(8,round(q*ft*30))
    else:n=max(2,round((b-a)*ft*30))
    ts=np.linspace(a,b,n,endpoint=not loop);out={}
    for k in L:
        q=quat(L[k][a:b+1]);y=np.stack([np.interp(ts,np.arange(a,a+len(q)),q[:,i]) for i in range(4)],1)
        if loop: # hide the seam
            e=q[-1]*(1 if q[-1]@q[0]>0 else -1);y=y-np.linspace(0,1,n,endpoint=False)[:,None]*(q[-1]-q[0])
        out[k]=np.round(nz(y),4).tolist()
    y=np.interp(ts,np.arange(len(h)),h);y=y-(np.linspace(0,1,n,endpoint=False)*(h[b]-h[a]) if loop else 0)
    d=np.linalg.norm((mid[b]-mid[a])[[0,2]])/leg
    print(name,'frames',n,'dur',round((b-a)*ft,2),'stride/leg',round(float(d),2),'hip',y.min().round(3),y.max().round(3));return dict(d=round((b-a)*ft,3),stride=round(float(d),3),h=np.round(y,4).tolist(),q=out)
if __name__=='__main__':
    R=sys.argv[1];o={}
    for k,n,kw in(('walk','02_01',{}),('run','09_01',dict(span=(.55,.95))),('creep','77_29',dict(span=(1.0,2.6))),('look','77_01',dict(span=(5,9)))):
        try:o[k]=clip(R,n,**kw)
        except Exception as e:print(n,'FAILED',repr(e)[:200])
    json.dump(o,open('../moves.json','w'),separators=(',',':'))
