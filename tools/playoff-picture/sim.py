import json, itertools, numpy as np
d=json.load(open('/home/claude/bdi/data/scores.json'))
F=12; HL=float(__import__("os").environ.get("HL","999")); SD=d['race']['weeklySd']; K=d['race']['shrinkK']; N=400000
rng=np.random.default_rng(7)
out={}
for lg in d['leagues']:
    T=[t for t in d['teams'] if t['leagueId']==lg['id']]
    idx={t['rosterId']:i for i,t in enumerate(T)}; n=len(T)
    pts=np.array([sum(t['scores'][:F]) for t in T]); wins=np.array([t['race']['w']+0.5*t['race'].get('t',0) for t in T])
    wts=0.5**((F-1-np.arange(F))/HL); means=np.array([np.average(t["scores"][:F],weights=wts) for t in T]); lm=means.mean()
    mu=(F*means+K*lm)/(F+K)
    # weekly pairings
    p13=sorted({tuple(sorted((t['rosterId'],t['opp'][12]))) for t in T})
    p14raw=d['pairingsCache']['leagues'][lg['id']]['14']
    if isinstance(p14raw,dict): p14raw=list(p14raw.values())
    p14=[tuple(x) for x in p14raw]
    m=rng.normal(mu,SD/np.sqrt(F+K),size=(N,n))
    s13=rng.normal(m,SD); s14=rng.normal(m,SD)
    W=np.tile(wins,(N,1)).astype(float)
    r13={}
    for a,b in p13:
        ia,ib=idx[a],idx[b]; aw=s13[:,ia]>s13[:,ib]
        W[:,ia]+=aw; W[:,ib]+=~aw; r13[(a,b)]=aw
    for a,b in p14:
        ia,ib=idx[a],idx[b]; aw=s14[:,ia]>s14[:,ib]; W[:,ia]+=aw; W[:,ib]+=~aw
    P=pts+s13+s14
    IN=np.zeros((N,n),bool)
    order=np.argsort(-P,axis=1); top2=order[:,:2]
    rows=np.arange(N)[:,None]; IN[rows,top2]=True
    key=W*1e5+P; key[rows,top2]=-1e18
    rec2=np.argsort(-key,axis=1)[:,:2]; IN[rows,rec2]=True
    # also: who gets in by points
    names={t['rosterId']:t['name'] for t in T}
    res={'teams':[],'p13':[(names[a],names[b]) for a,b in p13],'p14':[(names[a],names[b]) for a,b in p14]}
    # literals: (game, a wins)
    lits=[((a,b),True) for a,b in p13]+[((a,b),False) for a,b in p13]
    def litmask(l): g,aw=l; return r13[g] if aw else ~r13[g]
    def littext(l): g,aw=l; w,lz=(g[0],g[1]) if aw else (g[1],g[0]); return f"{names[w]} beats {names[lz]}"
    for t in sorted(T,key=lambda t:-sum(t['scores'][:F])):
        i=idx[t['rosterId']]; p=IN[:,i].mean()
        my=[g for g in p13 if t['rosterId'] in g][0]; iwin=(my,my[0]==t['rosterId'])
        pw=IN[litmask(iwin),i].mean(); pl=IN[~litmask(iwin),i].mean()
        ptsTop2=np.isin(order[:,:2],i).any(axis=1).mean()
        # clinch/elim conditions with up to 2 literals
        cl=[];el=[]
        for k in (1,2):
            for combo in itertools.combinations(lits,k):
                if len({c[0] for c in combo})<k: continue
                mask=np.logical_and.reduce([litmask(c) for c in combo])
                if mask.sum()<2000: continue
                q=IN[mask,i].mean()
                if q>=0.995 and not any(set(c)<=set(combo) for c in cl): cl.append(combo)
                if q<=0.005 and not any(set(c)<=set(combo) for c in el): el.append(combo)
        res['teams'].append(dict(name=t['name'],pts=round(float(pts[i]),1),rec=f"{t['race']['w']}-{t['race']['l']}",p=round(float(p),3),pwin=round(float(pw),3),ploss=round(float(pl),3),ptsSpot=round(float(ptsTop2),3),
            clinch=[' and '.join(littext(c) for c in combo) for combo in cl][:6],elim=[' and '.join(littext(c) for c in combo) for combo in el][:6]))
    out[lg['name']]=res
json.dump(out,open('/tmp/claude-0/sc/out.json','w'),indent=1)
for L,r in out.items():
    print('=====',L); print('W13',r['p13']); print('W14',r['p14'])
    for t in r['teams']:
        print(f"{t['name']:22s} {t['pts']:7.1f} {t['rec']} P={t['p']:.3f} win={t['pwin']:.3f} loss={t['ploss']:.3f} ptsSpot={t['ptsSpot']:.3f}")
        if t['clinch']: print('   CLINCH:',t['clinch'])
        if t['elim']: print('   ELIM  :',t['elim'])
