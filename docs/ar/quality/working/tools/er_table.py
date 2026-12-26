import json,os,itertools,numpy as np,collections
HERE=os.path.dirname(os.path.abspath(__file__)); GOOD=.4; WRONG=.8      # degrees between the found and the solved place of the visible edges, seen from the camera
def rows(f='result.json'):
    from edge_refine import CAT
    R=[o for o in json.load(open(f'{HERE}/cache/{f}')) if 'end' in o]; return [o for o in R if o['dist']<=1.7*CAT[o['id']]['viewing']['maxMetres']],R
def rule(o,t): return o['z']>=t[0] and o['s']>=t[1] and o['s']-o['rival']>=t[2] and o['spread']>=.25
def tune(R,most=.02):
    best=((99,9,9),-1); a=np.array([[o['z'],o['s'],o['s']-o['rival'],o['spread'],o['end'][0]] for o in R]); g=a[:,4]<=GOOD; w=a[:,4]>WRONG
    for t in itertools.product(np.arange(1,8,.5),np.arange(.04,.3,.02),(0,.01,.02,.04,.08)):
        k=(a[:,0]>=t[0])&(a[:,1]>=t[1])&(a[:,2]>=t[2])&(a[:,3]>=.25); n=k.sum()
        if n and (k&w).sum()<=most*n and (k&g).sum()>best[1]: best=(t,int((k&g).sum()))
    return best[0]
def main():
    R,allr=rows(); print(len(R),'runs,',len({(o['id'],o['key']) for o in R}),'photos; left out because the photo was taken far outside the viewing area:',sorted({o['id'] for o in allr}-{o['id'] for o in R})); out={}
    for mode in('wide','mark'):
        A=[o for o in R if o['mode']==mode]; acc=collections.defaultdict(list)
        for id in {o['id'] for o in A}:
            t=tune([o for o in A if o['id']!=id])
            for o in A:
                if o['id']==id: acc[id].append((o,rule(o,t)))
        print(f'\n== {mode}: found = within {GOOD} deg, wrong = more than {WRONG} deg. The acceptance rule was tuned on the other monuments (at most 2% wrong there).')
        print(f"{'monument':34}photos runs  start   found  wrong | accepted  of these wrong | metres off, median start -> end | truth score"); tot=[]
        for id in sorted(acc):
            v=acc[id]; e=np.array([o['end'][0] for o,_ in v]); s=np.array([o['start'][0] for o,_ in v]); k=np.array([a for _,a in v]); m=[np.median([o[x][1] for o,_ in v]) for x in('start','end')]; tr=np.median([o['true'] for o,_ in v]); r=dict(photos=len({o['key'] for o,_ in v}),runs=len(v),start=round(float(np.median(s)),2),found=round(float((e<=GOOD).mean()),2),wrong=round(float((e>WRONG).mean()),2),accepted=round(float(k.mean()),2),false=int((k&(e>WRONG)).sum()),accepted_n=int(k.sum()),better=round(float((e<s).mean()),2),m0=round(float(m[0]),2),m1=round(float(m[1]),2),truth=round(float(tr),3)); out.setdefault(id,{})[mode]=r
            print(f"{id:34}{r['photos']:4}{r['runs']:6}  {r['start']:.2f}    {r['found']:.2f}   {r['wrong']:.2f} |   {r['accepted']:.2f}      {r['false']:3} of {r['accepted_n']:<4}   | {r['m0']:.2f} -> {r['m1']:.2f} | {r['truth']:.3f}")
        V=[x for v in acc.values() for x in v]; e=np.array([o['end'][0] for o,_ in V]); s=np.array([o['start'][0] for o,_ in V]); k=np.array([a for _,a in V]); m1=np.array([o['end'][1] for o,_ in V]); m0=np.array([o['start'][1] for o,_ in V])
        by=lambda x:np.mean([np.mean([f(o,a) for o,a in v]) for v in acc.values()]) if (f:=x) else 0
        print(f"ALL runs: found {(e<=GOOD).mean():.2f}, wrong {(e>WRONG).mean():.2f}, better than the start {(e<s).mean():.2f}; accepted {k.mean():.2f}, wrong among accepted {(k&(e>WRONG)).sum()}/{k.sum()} = {(k&(e>WRONG)).sum()/max(1,k.sum()):.3f}; found among accepted {(k&(e<=GOOD)).sum()/max(1,k.sum()):.2f}; error deg start {np.median(s):.2f} end {np.median(e):.2f} accepted {np.median(e[k]) if k.any() else 9:.2f}; metres start {np.median(m0):.2f} end {np.median(m1):.2f} accepted {np.median(m1[k]) if k.any() else 9:.2f}")
        print(f"every monument counted once: found {by(lambda o,a:o['end'][0]<=GOOD):.2f}, wrong {by(lambda o,a:o['end'][0]>WRONG):.2f}, accepted {by(lambda o,a:a):.2f}; monuments with at least one wrong lock accepted: {[i for i,v in acc.items() if any(a and o['end'][0]>WRONG for o,a in v)]}")
        # Does repeating help? Three searches of the same picture from different starts that agree within 0.3 deg / 0.3 m
        n=w=0; rng=np.random.default_rng(0)
        for (id,key),g in itertools.groupby(sorted(A,key=lambda o:(o['id'],o['key'])),key=lambda o:(o['id'],o['key'])):
            g=list(g)
            if len(g)<3: continue
            for _ in range(20):
                q=[g[i] for i in rng.choice(len(g),3,False)]; T=[np.array(x['where'])[:,3] for x in q]; Y=[np.arctan2(np.array(x['where'])[0][2],np.array(x['where'])[0][0]) for x in q]
                if max(np.linalg.norm(a-b) for a in T for b in T)<.3 and np.degrees(np.ptp(Y))<1: n+=1; w+=np.median([x['end'][0] for x in q])>WRONG
        print(f'three searches of one picture agree in {n} trials; of these wrong {w} = {w/max(1,n):.3f}')
        # Two different photos (two places at least 2 m apart) that put the building in the same place
        n=w=0
        for id in {o['id'] for o in A}:
            g=[o for o in A if o['id']==id]
            if len({o['key'] for o in g})<4: continue
            for _ in range(3000):
                a,b=[g[i] for i in rng.choice(len(g),2,False)]
                if a['key']==b['key']: continue
                Ta,Tb=np.array(a['where']),np.array(b['where']); 
                if np.linalg.norm(Ta[:,3]-Tb[:,3])<.3 and np.linalg.norm(Ta[:,:3]-Tb[:,:3])<.02: n+=1; w+=max(a['end'][0],b['end'][0])>WRONG
        print(f'two photos from different places agree within 0.3 m and 0.8 deg in {n} trials; of these wrong {w} = {w/max(1,n):.3f}')
    json.dump(out,open(HERE+'/cache/table.json','w'),indent=1)
if __name__=='__main__': main()
