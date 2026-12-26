import json
from pathlib import Path
Q=Path('C:/Users/ahmad/AppData/Local/Temp/claude/s/178361782638/scratchpad/qa'); R=Path('C:/Users/ahmad/StudioProjects/tourathi/docs/ar/research'); S=Q.parent/'sm/poses'
def P(what,severity,by,done,how): return {'what':what,'severity':severity,'found_by':by,'done':done,'how or why not':how}
def fixed(i,problems,views,score,open_,fit=None,colour=None):
    (Q/'fixed'/f'{i}.json').write_text(json.dumps({'id':i,'problems':problems,'views':views,'score':score,'open':open_,'fit':fit,'colour':colour},ensure_ascii=False,indent=1),encoding='utf8')
def research(i,text):
    f=R/f'{i}.md'; f=f if f.exists() else R/f"{i.replace('castle-','castle-palace-')}.md"; f=f if f.exists() else R/f"amman-{i.removeprefix('madaba-')}.md"; t=f.read_text(encoding='utf8'); m='\n## Quality phase 2026-12-25\n'
    f.write_text(t.split(m)[0].rstrip()+'\n'+m+'\n'+text.strip()+'\n',encoding='utf8',newline='\n')
def texts(i,aligned,evidence,part):
    d=lambda x:{'en':x[0],'ar':x[1]}
    (S/f'{i}.texts.json').write_text(json.dumps({'aligned':d(aligned),'evidence':d(evidence),'part':list(part)},ensure_ascii=False,indent=1),encoding='utf8')
