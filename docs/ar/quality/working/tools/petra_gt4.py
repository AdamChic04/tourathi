p='build_great_temple.py'; s=open(p,encoding='utf8').read()
def r(a,b):
    global s
    assert s.count(a)>=1,a
    s=s.replace(a,b)
r("(-5.9, 0.0), (1.1, 0.0))","(-5.99, -9.0), (1.1, -9.0))")
r("""    mesh.lathe(x, z, [(floor + y * k, q * k if q < .85 and q > .7 else b * q) for y, q in ((0.0, 1),""","""    mesh.lathe(x, z, [(floor + y * k, q * k if q < .85 and q > .7 else b * q) for i, (y, q) in enumerate(((0.0, 1),""")
r("(BASE_HEIGHT, COLUMN_RADIUS))], LIMESTONE, INFERRED, smooth)","(BASE_HEIGHT, COLUMN_RADIUS))) if fine or i in (0, 2, 4, 6, 8, 10, 12)], LIMESTONE, INFERRED, smooth)")
r("[(floor, r0), (stands, radius(stands))], SANDSTONE,","[(floor, r0), (stands, radius(stands))], DRUM,")
r("[(0, i + 1, i) for i in range(1, 17)], SANDSTONE,","[(0, i + 1, i) for i in range(1, 17)], DRUM,")
r("SEAT = (208","DRUM = (206, 161, 123)                  # the same stone as SANDSTONE, without joints of blocks\nSEAT = (208")
r("SEAT: .85,","SEAT: .85, DRUM: .92,")
r("""        for face, thick in ((outside,""","""        tops(mesh, outside, stands, rough)
        for face, thick in ((outside,""")
r("""    for z, n in ((BACK - .02, -1)""","""    tops(mesh, back, ((-e, 4.44), (-2, 4.44), (0, 6.0), (e, 6.0)), rough)
    for z, n in ((BACK - .02, -1)""")
r("""def frames(mesh""","""def tops(mesh, face, stands, ways):
    \"\"\"Upper side of the standing part, seen when the restored part is hidden.\"\"\"
    for (a, y0), (b, y1) in zip(stands, stands[1:]):
        cuts = sorted({a, b, *(w[k] for w in ways for k in 'ab' if a < w[k] < b)})
        at = lambda u: y0 + (y1 - y0) * (u - a) / (b - a)
        for p, q in zip(cuts, cuts[1:]):
            m = (p + q) / 2
            if min(y0, y1) > 0 and not any(w['a'] < m < w['b'] and w['y1'] > at(m) for w in ways):
                face.quad(mesh, ((p, at(p), 0), (q, at(q), 0), (q, at(q), -2 * WALL), (p, at(p), -2 * WALL)), SANDSTONE, MEASURED)


def frames(mesh""")
open(p,'w',encoding='utf8',newline='\n').write(s)
import json
p='materials/palette/petra-great-temple.json'; d=json.load(open(p,encoding='utf8')); d['colors']['DRUM']={"old":[206,161,123],"new":[183,147,123],"class":"sandstone","sure":"medium","masonry":{"joint":"none"}}
open(p,'w',encoding='utf8').write('{"colors": {\n'+',\n'.join('  '+json.dumps(k)+': '+json.dumps(v) for k,v in d['colors'].items())+'\n}}\n')
