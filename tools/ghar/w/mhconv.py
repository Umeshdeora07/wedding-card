# turns the three.js json of the human model into plain arrays
import json,numpy as np
P='/tmp/ghar/npm/makehuman-data/x/package/'
m=json.load(open(P+'public/data/models/human_full_size.json'))
V=np.array(m['vertices'],np.float32).reshape(-1,3)
uv=np.array(m['uvs'][0],np.float32).reshape(-1,2)
F=m['faces'];i=0;quads=[];fuv=[];mat=[];types={}
while i<len(F):
    t=F[i];i+=1;types[t]=types.get(t,0)+1
    n=4 if t&1 else 3
    q=F[i:i+n];i+=n
    mi=-1
    if t&2: mi=F[i];i+=1
    u=None
    if t&8: u=F[i:i+n];i+=n
    assert not (t&~(1|2|8)),t
    if n==3:q=q+[-1];u=(u or [0,0,0])+[-1]
    quads.append(q);fuv.append(u);mat.append(mi)
names=[x.get('DbgName') for x in m['materials']]
print(types,len(quads),[(n,mat.count(k)) for k,n in enumerate(names) if not n.startswith('joint-')])
B=m['bones'];print(len(B),B[0],B[1])
si=np.array(m['skinIndices'],np.int32).reshape(-1,4);sw=np.array(m['skinWeights'],np.float32).reshape(-1,4)
T=np.fromfile(P+'public/data/targets/targets.bin',np.int16).reshape(1258,-1,3)
tl=json.load(open(P+'src/json/targets/target-list.json'))['targets']
tn=[x.replace('data/targets/','').replace('.target','') for x in sorted(tl)]
np.savez('mh.npz',V=V,uv=uv,quads=np.array(quads),fuv=np.array(fuv),mat=np.array(mat),names=np.array(names),si=si,sw=sw,T=T,tn=np.array(tn))
json.dump(dict(bones=B,joints=m['metadata']['joint_pos_idxs']),open('bones.json','w'))
print(V.min(0),V.max(0));print(len(tn));print('\n'.join(x for x in tn if 'macro' in x)[:3000])
