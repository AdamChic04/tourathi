p='build_petra_qasr_al_bint.py'; s=open(p,encoding='utf8').read()
a=s.index("        inside = [q for q in line if x0 < q[0] < x1]"); b=s.index("        for z, along, out in ((z1, 1, 1), (z0, -1, -1)):   # its stucco")
s=s[:a]+'''        end = lambda x: float(np.interp(x, [q[0] for q in line], [q[1] for q in line]))
        mine = [h for h in HOLES if x0 + .5 < h < x1 - .5]
        cuts = [x0, *((g + h) / 2 for g, h in zip(mine, mine[1:])), x1]
        for h, a, b in zip(mine, cuts, cuts[1:]):
            arch = [(h - .45 * math.cos(t), 15.2 + .45 * math.sin(t)) for t in np.linspace(0, math.pi, (9, 5)[lod])]
            stone([(a, 14.9), (h - .45, 14.9), *arch, (h + .45, 14.9), (b, 14.9), (b, end(b)), *[q for q in line if a + .01 < q[0] < b - .01][::-1], (a, end(a))], -DOOR_WALL, 0)
'''+s[b:]
open(p,'w',encoding='utf8',newline='\n').write(s)
