p='build_great_temple.py'; s=open(p,encoding='utf8').read()
def r(a,b):
    global s
    assert s.count(a)>=1,a
    s=s.replace(a,b)
r("def capital(mesh, x, z,","""def acanthus(mesh, base, out, side, width, height, lean, lod):
    \"\"\"One carved leaf: it stands off the stone, its tip hangs over and is closed on top.\"\"\"
    line = ((0, 0, .8), (.22, .10, .98), (.36, .16, .74), (.52, .25, 1), (.64, .36, .72), (.76, .60, .92), (.88, .92, .60), (.97, 1, .52), (1.02, .72, .40), (1.0, .05, .30))
    line = line[::3] if lod else line
    up = np.array([0, 1.0, 0])
    v = np.array([base + up * t * height + out * (d * lean + k * width * .10) + side * e * w * width / 2 for t, d, w in line for e, k in ((-1, -.6), (0, 1), (1, -.6))])
    f = np.array([q for k in range(len(line) - 1) for e in (0, 1) for q in ((3 * k + e, 3 * k + e + 1, 3 * k + e + 3), (3 * k + e + 1, 3 * k + e + 4, 3 * k + e + 3))])
    if np.cross(v[1] - v[0], v[3] - v[0]) @ out < 0:
        f = f[:, ::-1]
    n = np.zeros_like(v)
    for q in f:
        n[q] += np.cross(v[q[1]] - v[q[0]], v[q[2]] - v[q[0]])
    mesh.add(v, n, f, LIMESTONE, INFERRED)


def capital(mesh, x, z,""")
r("""            leaf(mesh, np.array([x, y0 + low * h, z]) + out * r * .97, out, side, r * wide, tall * h, lean * r, (8, 2)[lod], LIMESTONE, INFERRED, .28)""",
"""            acanthus(mesh, np.array([x, y0 + low * h, z]) + out * r * .97, out, side, r * wide, tall * h, lean * r, lod)""")
r("""        leaf(mesh, np.array([x, y0 + .52 * h, z]) + out * r * 1.02, out, side, r * .42, .33 * h, r * .58, 6, LIMESTONE, INFERRED, .2)""",
"""        acanthus(mesh, np.array([x, y0 + .52 * h, z]) + out * r * 1.02, out, side, r * .44, .22 * h, r * .45, 0)""")
r("from solids import abacus, leaf, scroll, tube","from solids import abacus, scroll, tube")
r("(y, radius(y) + .015) for y in np.linspace(y0, y1,","(y, radius(y) * (1 if near else 1.06) + .015) for y in np.linspace(y0, y1,")
r("""    count = 13
""","""    y = INNER_FLOOR + .005
    mesh.quad((-ORCHESTRA_R, y, zc + 2.6), (ORCHESTRA_R, y, zc + 2.6), (ORCHESTRA_R, y, zc - ORCHESTRA_R - .3), (-ORCHESTRA_R, y, zc - ORCHESTRA_R - .3), PURPLE, INFERRED)
    count = 13
""")
r("(144, 48) if fine else","(96, 32) if fine else")
r("np.linspace(y0, y1, 7 if fine","np.linspace(y0, y1, 5 if fine")
open(p,'w',encoding='utf8',newline='\n').write(s)
