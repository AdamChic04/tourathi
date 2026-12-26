import json,statistics as S
d=json.load(open('perf.json')); f=lambda x:f'{x:.2f}'
print('id tris verts l1 | acmr16 b a pack | vPack% | never any/vis | joint% thin% | cover layers order backvis | zipNow zipNew MB | gpuMB now new | ground%')
rows=[]
for k,v in d.items():
    L=v['lods'];l=L[0];w=v['views'][1] if len(v['views'])>1 else v['views'][0]
    gpu=sum(x['vertexBytes']+x['indexBytes'] for x in L)/1e6;gn=sum(x['packed']['vertexBytes']+x['packed']['indexBytes'] for x in L)/1e6
    n=sum(x['packed']['zipDelta'] for x in L)/1e6;g=sum(c for e,c in v['evidence'].items() if int(e)<51)/l['tris'] if v['evidence'] else 0
    rows.append((l['tris'],l['verts'],l['before']['acmr16'],l['after']['acmr16'],l['afterPack']['acmr16'],v['fileZip']/1e6,n,gpu,gn,v['never']['anywhere'],v['never']['fromVisitor'],v['jointTris']/l['tris'],w['layers'],w['shadedInOrder'],w['cover'],g,max(x['backShareVisible'] for x in v['views']),L[1]['tris']/l['tris'] if len(L)>1 else 1,l['packed']['verts'],max(x['step16mm'] for x in L),sum(x['degenerate16'] for x in L)))
    print(k[:30].ljust(30),l['tris'],l['verts'],L[1]['tris'] if len(L)>1 else '-','|',f(l['before']['acmr16']),f(l['after']['acmr16']),f(l['afterPack']['acmr16']),'|',f(l['packed']['verts']/l['verts']),'|',f(v['never']['anywhere']),f(v['never']['fromVisitor']),'|',f(v['jointTris']/l['tris']),f(v['thinTris']/l['tris']),'|',f(w['cover']),f(w['layers']),f(w['shadedInOrder']),f(max(x['backShareVisible'] for x in v['views'])),'|',f(v['fileZip']/1e6),f(n),'|',f(gpu),f(gn),'|',f(g),l['packed']['chunks'],f(l['step16mm']),l['degenerate16'], [f(x['cover']) for x in v['views']])
c=list(zip(*rows));names='tris verts acmr acmrOrder acmrMerge zip zipNew gpu gpuNew never neverVis joint layers order cover ground backVis lodratio vpack step deg'.split()
for n,x in zip(names,c): print(n,'sum',round(sum(x),2),'mean',round(S.mean(x),3),'min',round(min(x),3),'max',round(max(x),3))
