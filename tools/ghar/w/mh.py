# the human model: shapes, cartoon proportions, bones and poses (y up, face to +z, decimetres)
import json,numpy as np,os
D=os.path.dirname(os.path.abspath(__file__))
_d=np.load(D+'/mh.npz');V0=_d['V'].astype(float);UV=_d['uv'];Q=_d['quads'];FUV=_d['fuv'];MAT=_d['mat'];NAMES=[str(x) for x in _d['names']];SI=_d['si'];SW=_d['sw'].astype(float);T=_d['T'];TN={str(n):i for i,n in enumerate(_d['tn'])}
_b=json.load(open(D+'/bones.json'));BONES=_b['bones'];JOINT=_b['joints'];BN={b['name']:i for i,b in enumerate(BONES)}
# one shape of the source data has broken values for the lashes (2 metres away): leave those out
T=T.copy();_k=TN['eyes/r-eye-bag-max'];T[_k][np.abs(T[_k]).max(1)>1500]=0
def faces(*groups): return Q[np.isin(MAT,[NAMES.index(g) for g in groups])]
def verts(*groups): return np.unique(faces(*groups))
def shape(w):
    v=V0.copy()
    for k,a in w.items():
        if not a: continue
        ks=[k] if k in TN else [k.replace('*',s) for s in('l','r')] if '*' in k else None
        assert ks and all(x in TN for x in ks),k
        for x in ks: v+=T[TN[x]].astype(float)*1e-3*a
    return v
def macro(sex,old,eth,muscle=.5,weight=.5,height=0,ideal=.5):
    """old 0 young .. 1 old; eth dict caucasian/african/asian; muscle, weight 0..1; height -1..1"""
    w={};age={'young':1-old,'old':old}
    mu={'minmuscle':max(0,1-2*muscle),'averagemuscle':1-abs(2*muscle-1),'maxmuscle':max(0,2*muscle-1)}
    we={'minweight':max(0,1-2*weight),'averageweight':1-abs(2*weight-1),'maxweight':max(0,2*weight-1)}
    for a,wa in age.items():
        for e,x in eth.items(): w[f'macrodetails/{e}-{sex}-{a}']=wa*x
        for m,wm in mu.items():
            for g,wg in we.items():
                c=wa*wm*wg
                if c<1e-6: continue
                w[f'macrodetails/universal-{sex}-{a}-{m}-{g}']=c
                w[f'macrodetails/height/{sex}-{a}-{m}-{g}-'+('maxheight' if height>0 else 'minheight')]=c*abs(height)
                k=f'macrodetails/proportions/{sex}-{a}-{m}-{g}-idealproportions'
                if k in TN: w[k]=c*ideal
    return w
