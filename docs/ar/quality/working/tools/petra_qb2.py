p='build_petra_qasr_al_bint.py'; s=open(p,encoding='utf8').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(a,s.count(a)); s=s.replace(a,b)
r("""EAST_SECTIONS = ((-14.4, -8.6), (-22.4, -17.1))     # where the frieze and cornice still stand
EAST_TOP, WEST_TOP, BACK_TOP = 12.35, 11.8, 9.0     # what still stands of the walls elsewhere
""","""EAST_SECTIONS = ((-14.4, -9.3), (-22.4, -17.1))     # where the frieze and cornice still stand
EAST_TOP, WEST_TOP, BACK_TOP = 12.35, 11.8, 9.0     # what still stands of the walls elsewhere
EAST_BLOCK = (-9.3, -5.7, 14.90)                    # this piece of the east wall stands higher, up to the frieze
WEST_LINE = ((0, 11.8), (-12.2, 11.8), (-13.0, 11.4), (-20.7, 10.7), (-23.6, 9.1), (BACK, 9.0))     # top of the west wall: z and height
# What stands of the wall with the door, read off the photo of the simulation through its solved camera (+-0.1 m): x and height.
# The front half of the wall is broken away round the relieving arch; the arch itself stands in the back half.
SPLIT = -1.25
FRONT_BREAK = (((-DOOR_EDGE, 11.2), (-3.76, 11.3), (-3.91, 12.1), (-4.16, 13.15), (-4.54, 14.9)), ((DOOR_EDGE, 11.35), (3.23, 11.33), (3.93, 11.94), (3.96, 13.26), (4.1, 14.07), (4.3, 14.9)))
RAGGED = (((-12.96, 16.1), (-12.04, 17.4), (-10.84, 17.15), (-9.67, 17.35), (-8.51, 17.55), (-7.89, 17.1), (-6.59, 16.5), (-5.84, 16.4), (-4.72, 15.45)),
          ((5.0, 16.0), (5.14, 16.3), (6.28, 16.6), (7.23, 16.25), (8.12, 16.35), (8.27, 17.0), (9.45, 16.9), (10.04, 16.25), (10.95, 16.05), (12.1, 15.45)))
RING_TOP = ((-4.72, 15.4), (-3.63, 14.95), (-2.2, 14.75), (0, 14.7), (1.95, 14.8), (4.9, 14.95))
HOLES = tuple(-11.78 + 1.36 * i for i in range(5)) + (-4.98, -3.6, -2.2, -.8, .6, 2.0, 3.4, 4.8) + tuple(6.62 + 1.31 * i for i in range(4)) + (11.85,)     # beam holes; those over the arch are lost
SANCTUARY_TOP = 12.25                               # left side wall of the middle bay, seen through the arch
SLABS = ((9.45, 12.85, -2.2), (10.4, 13.9, -2.4), (10.6, 13.9, -2.55), (12.6, 13.9, -2.78), (12.33, 13.95, -3.05), (-.47, 5.0, -3.85), (3.6, 5.55, -3.65), (4.55, 5.66, -3.42))    # marble still on the stairs: x from, to, height
""")
r("DOOR_HALF, JAMB_TOP = 2.45, 11.3\nARCH_R, ARCH_Y = 2.65, 11.2                 # relieving arch over the door\n","DOOR_HALF, JAMB_TOP = 2.45, 11.3\nARCH_R, ARCH_Y = 2.91, 11.42                # relieving arch over the door, fitted to 14 points of its edge (+-2 pixels, 0.05 m)\n")
s=s.replace('DOOR_EDGE','2.45')
# west and east walls
r("""        for u0, u1, y0, y1 in cells:
            face.box(mesh, u0, u1, y0, y1, -thick, 0, STONE, MEASURED)
        parts = spans((a, b), EAST_SECTIONS) if face is EAST else [(a, b, INFERRED)]
        for u0, u1, level in parts:
            face.box(mesh, u0, u1, stands, CAPITAL_TOP + .02, -thick, 0, STONE if level == MEASURED else WALLING, level)
""","""        if face is WEST:
            line = [(-.1, 11.8), *WEST_LINE[1:]]
            prism(mesh, [(-.1, PODIUM), (BACK, PODIUM), *line[::-1]], (0, 0, 0), (0, 0, 1), (1, 0, 0), INNER_X, HALF, STONE, MEASURED)
            prism(mesh, [*line, (BACK, CAPITAL_TOP + .02), (-.1, CAPITAL_TOP + .02)], (0, 0, 0), (0, 0, 1), (1, 0, 0), INNER_X, HALF, WALLING, INFERRED)
        else:
            for u0, u1, y0, y1 in cells:
                face.box(mesh, u0, u1, y0, y1, -thick, 0, STONE, MEASURED)
            for u0, u1, level in spans((a, b), (*EAST_SECTIONS, EAST_BLOCK[:2])):
                face.box(mesh, u0, u1, stands, CAPITAL_TOP + .02, -thick, 0, STONE if level == MEASURED else WALLING, level)
""")
r("EAST.box(mesh, a, b, CORNICE, ATTIC, -.9, .02, STUCCO, level)","EAST.box(mesh, a, b, CORNICE, ATTIC, -.9, .02, STUCCO, level)\n    EAST.box(mesh, EAST_BLOCK[0], EAST_BLOCK[1], CAPITAL_TOP, EAST_BLOCK[2], -.88, -.02, STONE, MEASURED)")
r("((-13.6, -9.6), (-22.0, -18.0))","((-13.6, -9.35), (-22.0, -18.0))")
a=s.index("    turn = np.linspace(0, math.pi, (17, 9)[lod])\n    for s in (-1, 1):"); b=s.index("        a, b = sorted((s * (DOOR_HALF - .02), s * (DOOR_HALF + .55)))")
s=s[:a]+'''    turn = np.linspace(0, math.pi, (25, 13)[lod])
    stone = lambda shape, d0, d1: prism(mesh, shape, (0, 0, DOOR_Z), (1, 0, 0), (0, 0, 1), d0, d1, STONE, MEASURED)
    stone([(ARCH_R * math.cos(t), ARCH_Y + ARCH_R * math.sin(t)) for t in turn] + [(-ARCH_R, 11.2), (-4.9, 11.2), *RING_TOP, (4.9, 11.2), (ARCH_R, 11.2)], -DOOR_WALL, SPLIT)
    for s, edge, line in zip((-1, 1), FRONT_BREAK, RAGGED):
        stone([(s * DOOR_HALF, 0), (s * INNER_X, 0), (s * INNER_X, 14.9), *edge[::-1]], SPLIT, 0)
        for shape in ([(s * DOOR_HALF, 0), (s * INNER_X, 0), (s * INNER_X, 11.2), (s * DOOR_HALF, 11.2)], [(s * 4.9, 11.2), (s * INNER_X, 11.2), (s * INNER_X, 14.9), (s * 4.9, 14.9)]):
            stone(shape, -DOOR_WALL, SPLIT)
        # Above it the holes for the ceiling beams, each under its own small arch, and the broken top of the wall.
        x0, x1 = (-INNER_X, -4.75) if s < 0 else (5.0, INNER_X)
        inside = [q for q in line if x0 < q[0] < x1]
        outline = [(x0, 14.9)]
        for h in HOLES:
            if x0 + .5 < h < x1 - .5:
                outline += [(h - .45, 14.9), (h - .45, 15.2)] + [(h - .45 * math.cos(t), 15.2 + .45 * math.sin(t)) for t in np.linspace(0, math.pi, (9, 5)[lod])[1:-1]] + [(h + .45, 15.2), (h + .45, 14.9)]
        end = lambda x: float(np.interp(x, [q[0] for q in line], [q[1] for q in line]))
        stone(outline + [(x1, 14.9), (x1, end(x1)), *inside[::-1], (x0, end(x0))], -DOOR_WALL, 0)
        for z, along, out in ((z1, 1, 1), (z0, -1, -1)):   # its stucco, on both sides
            side = Face((0, 0, z), (along, 0, 0), (0, 0, out))
            pane(mesh, side, *sorted((s * along * DOOR_HALF, s * along * INNER_X)), 0, CEILING - .02, SKIN, WALLING, INFERRED)
'''+s[b:]
r("    mesh.box((-4.8, 14.3, z0), (4.8, CEILING - .02, z1), WALLING, INFERRED)\n    mesh.box((-INNER_X, CEILING - .03, z0), (INNER_X, CEILING + .6, z1), WALLING, INFERRED) ","    mesh.box((-INNER_X, CEILING - .03, z0 - SKIN), (INNER_X, CEILING + .6, z1 + SKIN), WALLING, INFERRED) ")
r("(-ARCH_R - .1, DOOR_H + .5, z1 - .45), (ARCH_R + .1, ARCH_Y + ARCH_R + .1, z1 - .05)","(-4.7, DOOR_H + .5, z1 - .45), (4.7, CEILING, z1 - .05)")
r("""    for i in range(16):
        x = -INNER_X + 2 * INNER_X * (i + .5) / 16
""","""    for x in HOLES:
""",2)
r("    mesh.box((-NICHE_X[1], 0, INNER_BACK - .02)","    prism(mesh, [(CELLA_BACK - .02, 0), (CELLA_BACK - .02, SANCTUARY_TOP), (INNER_BACK, SANCTUARY_TOP), (INNER_BACK, 0)], (0, 0, 0), (0, 0, 1), (1, 0, 0), -OPENING[0] + .02, -NICHE_X[0] - .02, STONE, MEASURED)\n    mesh.box((-NICHE_X[1], 0, INNER_BACK - .02)")
r("""    for s in (-1, 1):
        a, b = sorted((s * STAIR_X, s * PODIUM_X))
""","""    h, run = (PODIUM - .05 - GROUND) / steps, (z1 - z0) / steps
    for a, b, y in SLABS:
        i = round((y - GROUND) / h) - 1
        front = z1 - .04 - run * i + .055
        mesh.box((a, GROUND + h * i + .06, front - run), (b, GROUND + h * (i + 1) + .055, front), MARBLE, MEASURED)
    for s in (-1, 1):
        a, b = sorted((s * STAIR_X, s * PODIUM_X))
""")
open(p,'w',encoding='utf8',newline='\n').write(s)
