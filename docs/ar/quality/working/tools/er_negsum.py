import json
from er_table import *
R,_=rows(); N=json.load(open(HERE+'/cache/neg.json')); s=[]
for mode in('wide','mark'):
    t=tune([o for o in R if o['mode']==mode]); n=[o for o in N if o['mode']==mode]; k=[o for o in n if rule(o,t)]; s.append(f"{'rough start' if mode=='wide' else 'after marking'}: {len(k)} of {len(n)} accepted"+(f" (e.g. {', '.join(sorted({o['id']+' in '+o['other'].split(':')[0] for o in k})[:3])})" if k else ''))
open(HERE+'/cache/neg_summary.txt','w').write('; '.join(s)); print(s)
