"""Fur as small bent cards laid over a surface."""
import numpy as np
def cards(P,N,F,L,W,C,si,sw,rng,lift=.35,droop=.25,seg=2,sway=.0):
    """P points, N normals, F flow (any length), L length, W half width, C root colour"""
    n=len(P);F=F-(F*N).sum(1,keepdims=True)*N;F/=np.maximum(np.linalg.norm(F,axis=1,keepdims=True),1e-6)
    F=F+rng.normal(0,.22,(n,3));F-=(F*N).sum(1,keepdims=True)*N;F/=np.maximum(np.linalg.norm(F,axis=1,keepdims=True),1e-6)
    S=np.cross(N,F);tw=rng.uniform(-.7,.7,n)[:,None];S2=S*np.cos(tw)+N*np.sin(tw)
    p=[];nn=[];uv=[];cc=[];sy=[];q=rng.integers(0,4,n);fl=rng.random(n)<.5
    lf=(lift+rng.uniform(-.12,.2,n))[:,None]
    for s in range(seg+1):
        t=s/seg;d=F*(t*np.cos(lf))+N*(t*np.sin(lf)*(1-.45*t))+np.array([0,-1,0])*droop*t*t
        c=P-N*.006+d*L[:,None];w=W*(1-.35*t)
        for e in(-1,1):
            p.append(c+S2*(e*w)[:,None]);nn.append(N*.8+F*.25+S*e*.25+np.array([0,.15,0]));u=np.where(fl,(1-e)/2,(1+e)/2)
            uv.append(np.stack([(q%2+.02+.96*u)/2,1-((q//2)+.02+.96*(1-t))/2],1) if 0 else np.stack([(q%2+.02+.96*u)/2,((q//2)+.02+.96*(1-t))/2],1))
            cc.append(C*(.45+.85*t));sy.append(np.full(n,sway*t*t))
    k=2*(seg+1);st=lambda a:np.stack(a,1).reshape(n*k,-1)
    f=[]
    for s in range(seg):a=2*s;f+=[[a,a+1,a+2],[a+1,a+3,a+2]]
    f=(np.array(f)[None]+np.arange(n)[:,None,None]*k).reshape(-1,3);N2=st(nn);N2/=np.linalg.norm(N2,axis=1,keepdims=True)
    return dict(mat='fur',p=st(p),n=N2,uv=st(uv),c=np.clip(st(cc),0,1.2),g=np.zeros(n*k),s=st(sy)[:,0],si=np.repeat(si,k,0),sw=np.repeat(sw,k,0),f=f)
def scatter(p,n,f,dens,count,rng):
    a,b,c=p[f[:,0]],p[f[:,1]],p[f[:,2]];ar=np.linalg.norm(np.cross(b-a,c-a),axis=1)*dens[f].mean(1);i=rng.choice(len(f),count,p=ar/ar.sum())
    r=rng.random((count,2));r=np.where(r.sum(1,keepdims=True)>1,1-r,r);w=np.stack([1-r.sum(1),r[:,0],r[:,1]],1);T=f[i];P=(p[T]*w[...,None]).sum(1);N=(n[T]*w[...,None]).sum(1);N/=np.linalg.norm(N,axis=1,keepdims=True)
    return P,N,T[np.arange(count),w.argmax(1)]
def texture(path):
    import cairocffi as cairo
    S=512;s=cairo.ImageSurface(cairo.FORMAT_ARGB32,S,S);g=cairo.Context(s);rng=np.random.default_rng(3)
    for q in range(4):
        x0,y0=q%2*256,q//2*256;g.save();g.rectangle(x0,y0,256,256);g.clip()
        for i in range(150):   # root at v=1 (bottom of cell), tip at the top
            bx=128+rng.normal(0,46);tx=128+(bx-128)*rng.uniform(.5,1.5)+rng.normal(0,20);ty=abs(rng.normal(0,46))+6+abs(tx-128)*.7;b=np.clip(rng.uniform(.45,1),0,1);w=rng.uniform(3,6.5);bx=np.clip(bx,14,242);tx=np.clip(tx,8,248)
            mx=(bx+tx)/2+rng.normal(0,14);my=(256+ty)/2;g.move_to(x0+bx-w,y0+258);g.curve_to(x0+bx-w,y0+200,x0+mx-w*.7,y0+my,x0+tx,y0+ty);g.curve_to(x0+mx+w*.7,y0+my,x0+bx+w,y0+200,x0+bx+w,y0+258);g.close_path();g.set_source_rgba(b,b,b,1);g.fill()
        g.restore()
    a=np.frombuffer(s.get_data(),'u1').reshape(S,S,4).copy();al=a[...,3:].astype(float)/255;rgb=a[...,:3]/np.maximum(al,.02);import cv2;m=(al>.5).astype('u1');col=np.clip(rgb,0,255).astype('u1');col=cv2.inpaint(col,1-m[...,0],3,cv2.INPAINT_TELEA) if 0 else np.where(m>0,col,150)
    cv2.imwrite(path,np.dstack([col.astype('u1'),a[...,3]]),[cv2.IMWRITE_WEBP_QUALITY,88])

def pelt_texture(path):
    import cv2;rng=np.random.default_rng(4);S=512;n=np.zeros((S,S),'f4')
    for k,ln,w in((1,41,.6),(2,61,.5),(5,91,.5)):
        a=rng.random((S//k,S//k)).astype('f4');a=cv2.resize(a,(S,S),interpolation=cv2.INTER_CUBIC);a=np.tile(a,(3,3));a=cv2.filter2D(a,-1,np.ones((ln,1),'f4')/ln);a=cv2.GaussianBlur(a,(3,3),0)[S:2*S,S:2*S];n+=w*(a-a.mean())/a.std()
    n=n/n.std();gx=(np.roll(n,-1,1)-np.roll(n,1,1))*.42;gy=(np.roll(n,-1,0)-np.roll(n,1,0))*.42;N=np.dstack([-gx,gy,np.ones_like(n)]);N/=np.linalg.norm(N,axis=2,keepdims=True)
    cv2.imwrite(path+'.webp',np.clip(150+n*38,20,255).astype('u1'),[cv2.IMWRITE_WEBP_QUALITY,85]);cv2.imwrite(path+'_n.webp',((N[...,::-1]*.5+.5)*255).astype('u1'),[cv2.IMWRITE_WEBP_QUALITY,88])
def brows(path):
    import cv2;a=cv2.imread(path);r=a[440:620,810:862].copy();g=r.mean(2);m=(g<g.max()*.55).astype('u1')*255 if g.min()<60 else (g<np.percentile(g,20)).astype('u1')*255
    m=cv2.dilate(m,np.ones((3,3)));bare=cv2.inpaint(r,m,7,cv2.INPAINT_TELEA);rng=np.random.default_rng(1);al=cv2.GaussianBlur(m,(0,0),1.7).astype(float)/255;st=cv2.GaussianBlur(rng.random(m.shape).astype('f4'),(0,0),.8);al=np.clip(al*(.35+1.6*(st-st.min())/(np.ptp(st))),0,1)*.66
    a[440:620,810:862]=(bare*(1-al[...,None])+np.array([22,28,36])*al[...,None]).astype('u1');cv2.imwrite(path,a,[cv2.IMWRITE_WEBP_QUALITY,90])

def bark_texture(path):
    import cv2;rng=np.random.default_rng(8);S=512;h=np.zeros((S,S),'f4')
    for k,ln,w in((24,5,1.),(12,5,.6),(5,9,.35),(2,7,.2)):
        a=rng.random((S//k//3+1,S//k+1)).astype('f4');a=np.tile(a,(2,2));a=cv2.resize(a,(2*S,2*S),interpolation=cv2.INTER_CUBIC)[S//2:S//2+S,S//2:S//2+S];h+=w*(1-np.abs(a*2-1))
    x=np.linspace(0,1,S,dtype='f4');b=np.clip((x-.85)/.15,0,1);h=h*(1-b)+np.roll(h,S,1)[:,::-1][:, ::-1]*0+h[:,::-1]*b*0+h[:, (np.arange(S)-S+76)%76]*b if 0 else h
    r=np.clip(np.minimum(x,1-x)*12,0,1);f=np.roll(h,S//2,1);h=h*r+f*(1-r);r=r[:,None];f=np.roll(h,S//2,0);h=h*r+f*(1-r)
    h=(h-h.min())/np.ptp(h);gx=(np.roll(h,-1,1)-np.roll(h,1,1))*6;gy=(np.roll(h,-1,0)-np.roll(h,1,0))*6;N=np.dstack([-gx,gy,np.ones_like(h)]);N/=np.linalg.norm(N,axis=2,keepdims=True)
    mo=cv2.GaussianBlur(np.tile(rng.random((S,S)).astype('f4'),(3,3)),(0,0),38)[S:2*S,S:2*S];mo=(mo-mo.min())/np.ptp(mo);c=(38+120*h**1.3)[...,None]*np.array([.80,.92,1.])*(1-.35*mo[...,None])+mo[...,None]**3*np.array([8,26,14])
    cv2.imwrite(path+'.webp',np.clip(c,0,255).astype('u1'),[cv2.IMWRITE_WEBP_QUALITY,85]);cv2.imwrite(path+'_n.webp',((N[...,::-1]*.5+.5)*255).astype('u1'),[cv2.IMWRITE_WEBP_QUALITY,85])
def fern_texture(path):
    import cairocffi as cairo,cv2
    S=256;s=cairo.ImageSurface(cairo.FORMAT_ARGB32,S,S);g=cairo.Context(s);rng=np.random.default_rng(2)
    for i in range(46):
        t=i/46;y=250-t*240;l=112*np.sin(min(1,t*3.2+.15)*1.57)*(1-t)**.75+4
        for e in(-1,1):
            a=.30+.35*t;x2=128+e*l*np.cos(a);y2=y-l*np.sin(a)+rng.normal(0,3);w=5.2*(1-t)+1.6;b=rng.uniform(.55,1);g.move_to(128,y-w*.5);g.curve_to(128+e*l*.4,y-w-l*.1,128+e*l*.7,(y+y2)/2-w,x2,y2);g.curve_to(128+e*l*.7,(y+y2)/2+w*.8,128+e*l*.35,y+w*.5,128,y+w*.6);g.close_path();g.set_source_rgba(b,b,b,1);g.fill()
    g.move_to(128,256);g.line_to(128,8);g.set_line_width(3);g.set_source_rgba(.7,.7,.7,1);g.stroke()
    a=np.frombuffer(s.get_data(),'u1').reshape(S,S,4).copy();c=np.where(a[...,3:]>120,a[...,:3],150).astype('u1');cv2.imwrite(path,np.dstack([c,a[...,3]]),[cv2.IMWRITE_WEBP_QUALITY,85])
