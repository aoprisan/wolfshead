"""Read and write the mesh container used by models.json (GLB-shaped, base64)."""
import json,base64,struct,numpy as np
SLOT8=4
def read(path):
    b=base64.b64decode(json.load(open(path))['glb']);n=struct.unpack('<I',b[12:16])[0];J=json.loads(b[20:20+n])['extras'];base=28+n
    A=lambda t,o,c:np.frombuffer(b,t,c,base+o)
    for K in J['kinds'].values():
        out=[]
        for m in K['meshes']:
            N=m['n'];c=A('u1',m['col'],N*4).reshape(N,4)
            out.append(dict(mat=m['mat'],p=np.array(m['pmin'])+A('<u2',m['pos'],N*4).reshape(N,4)[:,:3]/65535*np.array(m['psz']),n=A('i1',m['nor'],N*4).reshape(N,4)[:,:3]/127.,
              uv=np.array(m['uvmin'])+A('<u2',m['uv'],N*2).reshape(N,2)/65535*np.array(m['uvsz']),c=c[:,:3]/255*1.2,g=c[:,3]/255*4,s=A('u1',m['sway'],N)/2000,
              si=A('u1',m['si'],N*4).reshape(N,4).copy(),sw=A('u1',m['sw'],N*4).reshape(N,4)/255.,f=A('<u4' if m['big'] else '<u2',m['idx'],m['i']).reshape(-1,3).astype(int)))
        K['meshes']=out
    return J['kinds']
def write(path,kinds):
    B=bytearray();K2={}
    def put(a):
        while len(B)%4:B.append(0)
        o=len(B);B.extend(a.tobytes());return o
    for k,K in kinds.items():
        ms=[]
        for m in K['meshes']:
            p=m['p'];N=len(p);
            if not N: continue
            pm=p.min(0);ps=np.maximum(p.max(0)-pm,1e-6);um=m['uv'].min(0);us=np.maximum(m['uv'].max(0)-um,1e-6)
            P=np.zeros((N,4),'<u2');P[:,:3]=np.round((p-pm)/ps*65535);nn=np.zeros((N,4),'i1');nn[:,:3]=np.round(m['n']/np.maximum(np.linalg.norm(m['n'],axis=1,keepdims=True),1e-9)*127)
            c=np.zeros((N,4),'u1');c[:,:3]=np.clip(np.round(m['c']/1.2*255),0,255);c[:,3]=np.clip(np.round(m['g']/4*255),0,255)
            o=np.argsort(-m['sw'],1)[:,:4];si=np.take_along_axis(m['si'],o,1).astype('u1');sw=np.take_along_axis(m['sw'],o,1);sw=sw/sw.sum(1,keepdims=True);sw=np.round(sw*255).astype(int);sw[:,0]+=255-sw.sum(1)
            f=m['f'];big=bool(N>65535)
            ms.append(dict(mat=m['mat'],n=N,i=int(f.size),big=big,pmin=pm.tolist(),psz=ps.tolist(),uvmin=um.tolist(),uvsz=us.tolist(),pos=put(P),nor=put(nn),uv=put(np.round((m['uv']-um)/us*65535).astype('<u2')),col=put(c),
              sway=put(np.clip(np.round(m['s']*2000),0,255).astype('u1')),si=put(si),sw=put(sw.astype('u1')),idx=put(f.astype('<u4' if big else '<u2'))))
        K2[k]={**{q:v for q,v in K.items() if q!='meshes'},'meshes':ms}
    while len(B)%4:B.append(0)
    j=json.dumps({'asset':{'version':'2.0','generator':'wolfshead'},'extras':{'kinds':K2}}).encode();j+=b' '*(-len(j)%4)
    g=struct.pack('<III',0x46546C67,2,28+len(j)+len(B))+struct.pack('<II',len(j),0x4E4F534A)+j+struct.pack('<II',len(B),0x4E4942)+bytes(B)
    json.dump({'about':'GLB container, base64. Humans from MakeHuman CC0 data, wolves sculpted by tools/wolf.py; layout is read in rig.js.','glb':base64.b64encode(g).decode()},open(path,'w'))
