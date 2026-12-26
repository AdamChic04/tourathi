p='build_petra_qasr_al_bint.py'; s=open(p,encoding='utf8').read()
a=s.index("        end = lambda x: float(np.interp(x, [q[0] for q in line]"); b=s.index("        for z, along, out in ((z1, 1, 1), (z0, -1, -1)):   # its stucco")
s=s[:a]+'''        broken_top(mesh, x0, x1, 14.9, line, [h for h in HOLES if x0 + .5 < h < x1 - .5], z0, z1, lod)
'''+s[b:]
s=s.replace('''def door_wall(mesh, lod):''','''def broken_top(mesh, x0, x1, base, line, holes, z0, z1, lod):
    """Uneven top of a wall that still stands, with a row of round-headed holes that go right through it."""
    top = lambda x: float(np.interp(x, [q[0] for q in line], [q[1] for q in line]))
    turn = np.linspace(0, math.pi, (9, 5)[lod])
    marks = {x0, x1, *(q[0] for q in line if x0 < q[0] < x1), *(h - .45 * math.cos(t) for h in holes for t in turn)}
    marks = sorted(marks)
    quad = lambda *q: mesh.quad(*q, STONE, MEASURED)
    for a, b in zip(marks, marks[1:]):
        if b - a < 1e-6:
            continue
        hole = next((h for h in holes if abs((a + b) / 2 - h) < .45), None)
        under = lambda x: base if hole is None else 15.2 + math.sqrt(max(0, .45 ** 2 - (x - hole) ** 2))
        p, q, u, v = under(a), under(b), top(a), top(b)
        quad((a, p, z1), (b, q, z1), (b, v, z1), (a, u, z1))
        quad((b, q, z0), (a, p, z0), (a, u, z0), (b, v, z0))
        quad((a, u, z1), (b, v, z1), (b, v, z0), (a, u, z0))
        if hole is not None:
            quad((a, p, z0), (b, q, z0), (b, q, z1), (a, p, z1))
    for x, n in ((x0, -1), (x1, 1)):
        q = [(x, base, z0), (x, base, z1), (x, top(x), z1), (x, top(x), z0)]
        quad(*(q if n < 0 else q[::-1]))
    for h in holes:
        for x, n in ((h - .45, 1), (h + .45, -1)):
            q = [(x, base, z0), (x, base, z1), (x, 15.2, z1), (x, 15.2, z0)]
            quad(*(q if n < 0 else q[::-1]))


def door_wall(mesh, lod):''')
open(p,'w',encoding='utf8',newline='\n').write(s)
