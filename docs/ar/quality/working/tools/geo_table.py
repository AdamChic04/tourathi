import json
d=json.load(open('mesh_check.json',encoding='utf8'))
print('id | tris | flickV flickO cop<1mm | backV backO | openSeen | loose bur | degen sliv | wind n60 | dup | unseenV unseenAny | LOD outline/over10cm/colour (visitor,near,far,orbit)')
for k in sorted(d):
    x=d[k];a=x['lod0'];b=x.get('lod1',{}); o=lambda l:(l['visitor']['flickerShare'],l['orbit']['flickerShare'],l['coplanar']['otherColourUnder1mm_m2'])
    print(k,a['triangles'],'|',*o(a),'|',a['visitor']['backShare'],a['orbit']['backShare'],'|',a['openEdgesSeen_m'],'|',a['loosePieces'],a['buriedTriangles'],a['belowGround_m'],'|',a['degenerate'],a['slivers'],'|',a.get('againstWinding'),a.get('normalsOver60deg'),'|',a['duplicateTriangles'],a['coplanar']['same_m2'],'|',a['visitor']['neverSeenShare'],a['neverSeenAnywhereShare'],'|',[(q['outline'],q['over10cm'],q['colourChanged']) for q in x.get('lodDifference',[])])
