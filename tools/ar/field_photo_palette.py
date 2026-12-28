"""Apply a conservative field-photo chromaticity correction to a baked GLB.
Preserves all metric positions, normal vectors, indices, evidence and anchor data.
"""
import argparse,json,struct
from pathlib import Path
import numpy as np

def updated_palette(old, measurements):
    new=json.loads(json.dumps(old))
    w=np.array([.2126,.7152,.0722])
    for key,v in measurements.items():
        rgb=np.array(old['colors'][key]['new'],float)
        target=np.array(v['median_chromaticity']);target/=target.sum()
        chroma=.45*(rgb/rgb.sum())+.55*target
        chroma*=((rgb**2.2@w)/(chroma**2.2@w))**(1/2.2)
        new['colors'][key]['new']=np.rint(np.clip(chroma,0,255)).astype(int).tolist()
    return new

def apply(source,destination,old,new):
    raw=bytearray(Path(source).read_bytes())
    magic,version,total,size,kind=struct.unpack_from('<4sIIII',raw,0)
    if magic!=b'glTF' or version!=2 or total!=len(raw) or kind!=0x4e4f534a:raise ValueError('Invalid GLB')
    doc=json.loads(raw[20:20+size]);base=28+size
    changes=[(v['new'],new['colors'][k]['new']) for k,v in old['colors'].items() if v['new']!=new['colors'][k]['new']]
    count=0
    for mesh in doc['meshes']:
        for primitive in mesh['primitives']:
            a=doc['accessors'][primitive['attributes']['COLOR_0']];v=doc['bufferViews'][a['bufferView']]
            if a['componentType']!=5121 or a['type']!='VEC4' or v.get('byteStride',4)!=4:raise ValueError('Unexpected COLOR_0 layout')
            colors=np.frombuffer(raw,dtype=np.uint8,count=a['count']*4,offset=base+v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,4)
            original=colors.copy()
            for before,after in changes:
                mask=(original[:,:3]==before).all(1)
                colors[mask,:3]=after;count+=int(mask.sum())
            assert np.array_equal(colors[:,3],original[:,3])
    if not count:raise ValueError('Model is not the expected uncalibrated asset')
    Path(destination).write_bytes(raw)
    return count

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('source');p.add_argument('destination');p.add_argument('old_palette');p.add_argument('measurements');p.add_argument('new_palette');a=p.parse_args()
    old=json.loads(Path(a.old_palette).read_text());measurements=json.loads(Path(a.measurements).read_text());new=updated_palette(old,measurements)
    Path(a.new_palette).write_text(json.dumps(new,indent=2)+'\n')
    print('Changed vertex colors:',apply(a.source,a.destination,old,new))
    for k in measurements:print(k,old['colors'][k]['new'],'->',new['colors'][k]['new'])
