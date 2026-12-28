# pose.py: world matrices of a first-person clip's frames at a time; row vectors, LS3D quaternion (see render4ds.py)
import struct
import numpy as np, cut, hd2_5ds as A, render4ds as R4
def trs(p,q,s): return np.array(R4.local_matrix({'pos':p,'rot':q,'scale':s}))
def model(path):
    d,m,o=cut.meshes(path); M={n:L for n,a,b,L in o}; F=[]
    for n in m['nodes']:
        q=n['at']+1+(3 if n['frame']=='visual' else 0)+2; v=struct.unpack_from('<10f',d,q); F.append([n['name'],n['parent'],v[:3],v[3:7],v[7:10]])
    return F,M,m
def clip(path):
    d=open(path,'rb').read()[18:]; n,mx=struct.unpack_from('<HH',d,0); T={}
    for i in range(n):
        no,ro=struct.unpack_from('<II',d,4+8*i); nm=d[no:d.index(b'\0',no)].decode('latin1').lower(); fl,=struct.unpack_from('<I',d,ro); p=ro+4; t={}
        for bit,k,c,al in((4,'rot',4,16),(2,'pos',3,4),(8,'scl',3,4)):
            if fl&bit:
                m,=struct.unpack_from('<H',d,p); fr=struct.unpack_from('<%dH'%m,d,p+2); p=(p+2+2*m+al-1)//al*al; t[k]=(fr,np.frombuffer(d,'<f4',m*c,p).reshape(m,c)); p+=4*c*m
        T[nm]=t
    return mx,T
def at(tr,f):
    fr,va=np.array(tr[0]),tr[1]; i=int(np.clip(np.searchsorted(fr,f,'right')-1,0,len(fr)-1)); return va[i]
def pose(F,T,f):
    W=[];N={}
    for n,p,po,ro,sc in F:
        t=T.get(n.lower(),{})
        if 'pos' in t: po=at(t['pos'],f)
        if 'rot' in t: ro=at(t['rot'],f)
        M=trs(po,ro,sc); M=M@W[p-1] if p else M; W.append(M); N[n]=M
    return N
