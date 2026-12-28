# splice tool: cut.py get in.4ds out.npz | cut.py put in.4ds lods.npz out.4ds
import sys,struct; import fmt_4ds as Q, numpy as np
C=[]
def obj(r,l):
    p0=r.p; inst=r.take('H')
    if inst: C.append((p0,r.p,None)); return l[inst-1]
    n=r.take('B'); c=[]; L=[]
    for k in range(n):
        dist=r.take('f'); ex=r.take('I'); nv=r.take('H')
        assert ex==0 and nv!=0xFFFF
        v=np.frombuffer(r.d,'<f4',nv*8,r.p).reshape(-1,8); r.skip(nv*32); c.append(nv); F=[];Mt=[]
        for _ in range(r.take('B')):
            nf=r.take('H'); F.append(np.frombuffer(r.d,'<u2',nf*3,r.p).reshape(-1,3)); r.skip(nf*6); Mt.append(np.full(nf,r.take('H')))
        L.append((v,np.vstack(F),np.concatenate(Mt)))
    C.append((p0,r.p,L)); return c
Q.obj=obj
def meshes(p):
    C.clear(); d=open(p,'rb').read(); m=Q.parse(d); it=iter(C); o=[]
    for n in m['nodes']:
        if n['frame']=='visual' and n.get('visual') in('object','litobject','singlemesh','singlemorph','billboard','morph'):
            a,b,L=next(it)
            if n['visual']=='object' and L: o.append((n['name'],a,b,L))
    return d,m,o
if __name__=='__main__':
    d,m,o=meshes(sys.argv[2])
    if sys.argv[1]=='get':
        z={'names':np.array([x[0] for x in o]),'tex':np.array([x.get('diffuse') or '' for x in m['materials']])}
        for i,x in enumerate(o): z['v%d'%i],z['f%d'%i],z['m%d'%i]=x[3][0]
        np.savez(sys.argv[3],**z)
    else:
        z=np.load(sys.argv[3]); dist=[float(x) for x in sys.argv[5].split(',')]; out=bytearray(); p=0
        for i,(nm,a,b,L) in enumerate(o):
            out+=d[p:a]; p=b; out+=struct.pack('<HB',0,len(dist))
            for k,ds in enumerate(dist):
                v=z['v%d_%d'%(i,k)].astype('<f4'); f=z['f%d_%d'%(i,k)]; mt=z['m%d_%d'%(i,k)]; assert len(v)<65535
                out+=struct.pack('<fIH',ds,0,len(v))+v.tobytes(); u=np.unique(mt); out+=struct.pack('<B',len(u))
                for q in u: g=f[mt==q].astype('<u2'); out+=struct.pack('<H',len(g))+g.tobytes()+struct.pack('<H',int(q))
        out+=d[p:]
        if len(sys.argv)>6:  # new texture name for material 1
            old=str(z0:=m['materials'][0]['diffuse']).encode('latin1'); new=sys.argv[6].encode()
            k=out.index(bytes([len(old)])+old); out[k:k+1+len(old)]=bytes([len(new)])+new
        Q.parse(bytes(out)); open(sys.argv[4],'wb').write(out); print(sys.argv[4],len(d),'->',len(out))
