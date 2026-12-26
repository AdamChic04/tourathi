p='build_great_temple.py'; s=open(p,encoding='utf8').read()
def r(a,b):
    global s
    assert s.count(a)>=1,a
    s=s.replace(a,b)
r("""    fine = lod == 0 and near
    sides, smooth = 144 if fine else 72 if lod == 0 else 48, 48 if fine else 24
""","""    fine, coarse = lod == 0 and near, lod == 1 and not near
    sides, smooth = (144, 48) if fine else (12, 12) if coarse else (48, 24)
""")
r("""    mesh.lathe(x, z, [(floor, r0 - .012), (stands, r0 - .012)], SANDSTONE, MEASURED, smooth)
    mesh.add([(x, stands, z)] + [(x + (r0 - .012) * math.cos(a), stands, z + (r0 - .012) * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 17)],
             [(0, 1, 0)] * 18, [(0, i + 1, i) for i in range(1, 17)], SANDSTONE, MEASURED)
""","")
r("""    # Flat coloured plaster below, ridged""","""    mesh.lathe(x, z, [(floor, r0), (stands, radius(stands))], SANDSTONE, MEASURED, smooth)
    q = radius(stands)
    mesh.add([(x, stands, z)] + [(x + q * math.cos(a), stands, z + q * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 17)],
             [(0, 1, 0)] * 18, [(0, i + 1, i) for i in range(1, 17)], SANDSTONE, MEASURED)
    # Flat coloured plaster below, ridged""")
s=s.replace("radius(y) + .01)","radius(y) + .015)").replace("1.012 + .01)","1.012 + .015)")
r("7 if fine else 4","7 if fine else 2 if coarse else 4")
r("WHITE, e, sides, flutes=24, depth=0.055)","WHITE, e, sides, flutes=0 if coarse else 24, depth=0.055)")
r("""    capital(mesh, x, z, top, COLUMN_HEIGHT, radius(top), 0 if fine else 1)
""","""    q = radius(top)
    if coarse:
        mesh.lathe(x, z, [(top - .002, q * .9), (top, q * 1.06), (top + cap * .3, q * 1.3), (top + cap * .5, q * 1.1), (top + cap * .87, q * 1.6)], LIMESTONE, INFERRED, 12)
        blocks(mesh, x - q * 1.5, x + q * 1.5, top + cap * .87, COLUMN_HEIGHT, z - q * 1.5, z + q * 1.5, LIMESTONE, INFERRED)
    else:
        capital(mesh, x, z, top, COLUMN_HEIGHT, q, 0 if fine else 1)
""")
r("mesh.lathe(x, z, [(y0, r * 1.06),","mesh.lathe(x, z, [(y0 - .002, r * .9), (y0, r * 1.06),")
r("""    ways = [around(z, 2.10, low, DOOR_HEIGHT, evidence=HYPOTHETICAL) for z in DOORS]
""","""    ways, rough = ([around(z, 2.10 + g, low, DOOR_HEIGHT + g / 2, evidence=HYPOTHETICAL) for z in DOORS] for g in (0, .08))
""")
r("2 * WALL, SANDSTONE, ways, stands,","2 * WALL, SANDSTONE, rough, stands,")
r("""        for face in (outside, inside):
            face.o = face.o + face.n * .02
            solid(mesh, face, BACK, -.6, low, COLUMN_HEIGHT, .02, PLASTER,""","""        for face, thick in ((outside, 2 * WALL + .03), (inside, .02)):
            face.o = face.o + face.n * .02
            frames(mesh, face, ways, low, lod)
            solid(mesh, face, BACK, -.6, low, COLUMN_HEIGHT, thick, PLASTER,""")
r("painting(mesh, inside, [w for w in ways],","painting(mesh, inside, ways,")
r("""    ways = [around(x, 2.10, low, DOOR_HEIGHT, evidence=HYPOTHETICAL) for x in REAR_DOORS]
""","""    ways, rough = ([around(x, 2.10 + g, low, DOOR_HEIGHT + g / 2, evidence=HYPOTHETICAL) for x in REAR_DOORS] for g in (0, .08))
""")
r("2 * WALL, SANDSTONE, ways, ((-e,","2 * WALL, SANDSTONE, rough, ((-e,")
r("""        face = Face((0, 0, z), (1, 0, 0), (0, 0, n))
        solid(mesh, face, -e, e, low, COLUMN_HEIGHT, .02,""","""        face = Face((0, 0, z), (1, 0, 0), (0, 0, n))
        frames(mesh, face, ways, low, lod)
        solid(mesh, face, -e, e, low, COLUMN_HEIGHT, 2 * WALL + .03 if n < 0 else .02,""")
r("""def painting(mesh""","""def frames(mesh, face, ways, y, lod):
    \"\"\"Plain limestone frame round each door; limestone thresholds were found.\"\"\"
    for w in () if lod else ways:
        for a, b, y0, y1, d in ((w['a'] - .24, w['a'], y, w['y1'], .06), (w['b'], w['b'] + .24, y, w['y1'], .06), (w['a'] - .24, w['b'] + .24, w['y1'], w['y1'] + .28, .06),
                                (w['a'] - .32, w['b'] + .32, w['y1'] + .28, w['y1'] + .40, .16)):
            face.box(mesh, a, b, y0, y1, 0, d, LIMESTONE, HYPOTHETICAL)


def painting(mesh""")
r("(w['a'] - .25, w['b'] + .25)","(w['a'] - .36, w['b'] + .36)")
a=s.index('def seats('); b=s.index('def superstructure('); t=s[a:b].replace("SANDSTONE","SEAT"); s=s[:a]+t+s[b:]
r("TILE, TIMBER = ","SEAT = (208, 190, 166)                  # white sandstone of the seats\nTILE, TIMBER = ")
r("RED_STONE: .85,","RED_STONE: .85, SEAT: .85,")
r("""    count = 10                                      # steps""","""    y0, y1, z = PRONAOS_FLOOR + .01, INNER_FLOOR + .01, SIDE_Z[0]
    mesh.quad((-e, y0, z), (e, y0, z), (e, y1, z), (-e, y1, z), PALE, INFERRED)
    for s in (-1, 1):                               # the two stretches of floor blocks under the front columns are there
        a, b = sorted((s * GAP, s * STYLOBATE_WIDTH / 2))
        z0, z1 = STYLOBATE_BACK - .01, STYLOBATE_EDGE + .01
        mesh.quad((a, .004, z1), (b, .004, z1), (b, .004, z0), (a, .004, z0), SANDSTONE, MEASURED)
        mesh.quad((a, -FORECOURT_DROP, z1), (b, -FORECOURT_DROP, z1), (b, .004, z1), (a, .004, z1), SANDSTONE, INFERRED)
        mesh.quad((b, y0, z0), (a, y0, z0), (a, .004, z0), (b, .004, z0), SANDSTONE, MEASURED)
        x = s * (STYLOBATE_WIDTH / 2 + .004)
        k = [(x, -FORECOURT_DROP, z1), (x, -FORECOURT_DROP, z0), (x, .004, z0), (x, .004, z1)]
        mesh.quad(*(k if s > 0 else k[::-1]), SANDSTONE, INFERRED)
    count = 10                                      # steps""")
r("return shade(mesh, (1.6, 3.2)[lod], ROUGHNESS)","return shade(mesh, (2.6, 6.0)[lod], ROUGHNESS)")
# entablature as one closed moulding, tiled roof
a=s.index("    bands = [(h, h + .22, 0, PLASTER)"); b=s.index("    count = (64, 26)[lod]")
s=s[:a]+"""    from church import roof_face
    from solids import sweep
    steps = [(0, 0), (0, .22), (.05, .24), (.05, .46), (.12, .47), (.12, .56), (.04, .57), (.04, 1.08), (.16, 1.09), (.16, 1.20), (.40, 1.22), (.46, 1.32), (.46, 1.50)]
    colors = [PLASTER] * 3 + [WHITE] * 3 + [RED] + [WHITE] * 2 + [LIMESTONE] * 3
    if lod:
        steps, colors = [steps[k] for k in (0, 5, 6, 7, 9, 10, 12)], [PLASTER, WHITE, RED, WHITE, LIMESTONE, LIMESTONE]
    path = [(0, back), (-e, back), (-e, front), (e, front), (e, back), (0, back)]
    sweep(mesh, path, [(o, h + y) for o, y in steps], colors, HYPOTHETICAL, caps=False)
    for x0, x1, z0, z1 in ((-e, e, -.85, front), (-e, e, back, back + 1.3), (-e, -e + 1.3, back + 1.3, -.85), (e - 1.3, e, back + 1.3, -.85)):
        blocks(mesh, x0 + .01 * (x0 == -e), x1 - .01 * (x1 == e), h + .001, h + 1.4, z0 + .01 * (z0 == back), z1 - .01 * (z1 == front), PLASTER, HYPOTHETICAL)
"""+s[b:]
a=s.index("        rows = (40, 1)[lod]"); b=s.index("        for k, color in quads:")
s=s[:a]+"""        k = [(s * w, y0, b), (s * w, y0, a), (0, y1, a), (0, y1, b)]
        roof_face(mesh, k[::-1][2:] + k[::-1][:2] if s > 0 else k, lod, HYPOTHETICAL, TILE, TIMBER)
"""+s[b:]
open(p,'w',encoding='utf8',newline='\n').write(s)
import json
p='materials/palette/petra-great-temple.json'; d=json.load(open(p,encoding='utf8')); d['colors']['SEAT']={"old":[208,190,166],"new":[208,190,166],"class":"sandstone","sure":"medium","masonry":{"joint":"none"}}
open(p,'w',encoding='utf8').write('{"colors": {\n'+',\n'.join('  '+json.dumps(k)+': '+json.dumps(v) for k,v in d['colors'].items())+'\n}}\n')
