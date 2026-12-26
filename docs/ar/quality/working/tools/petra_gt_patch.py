import re
p='build_great_temple.py'; s=open(p,encoding='utf8').read()
a=s.index('# Published by the Brown University excavations.'); b=s.index("RED = (158, 62, 44)")
s=s[:a]+'''# Published by the Brown University excavations. Plan: M. S. Joukowsky, SHAJ 10 (2009), figs. 10 and 12 (scale bars), pp. 296-303.
COLUMN_X = (-8.56, -3.53, 3.53, 8.56)   # Nadine, Pia, Martha, Artie: 5.03 / 7.06 / 5.03 m
COLUMN_RADIUS = 0.75                    # diameter 1.5 m
COLUMN_HEIGHT = 15.0                    # "approximately", from the fallen drums
STUMP = 2.33                            # re-erected drums: 907.956 +- 0.10 on average, stylobate 905.626
RED_PLASTER = 3.76                      # flat coloured plaster above the Attic base
ANTA_X = 12.96                          # 4.40 m beyond the east column; west by symmetry
TEMPLE_LENGTH = 42.5
STYLOBATE_WIDTH = 28.0
FORECOURT_DROP = 1.61                   # 905.626 - 904.016 m
PRONAOS_FLOOR = -.28                    # 905.346
INNER_FLOOR = -.10                      # corridors and orchestra 905.526
UPPER_FLOOR = 4.86                      # platforms behind the seats 910.486
TOTAL_HEIGHT = 19.0                     # hypothetical minimum, with entablature and pediment
# Read off fig. 12, about +-0.15 m.
STYLOBATE_EDGE, STYLOBATE_BACK, GAP = 1.07, -1.15, 2.5       # two stretches of floor blocks with the steps between them
PRONAOS_X, PRONAOS_Z = 3.60, -8.80      # the two columns of the first temple
INNER_X, INNER_FRONT = 8.75, -7.74      # inner antae, 6.5 m behind the back edge of the stylobate
SIDE_X, SIDE_Z = 8.80, [-12.22 - 3.51 * k for k in range(7)]
REAR_Z, REAR_X = -37.4, (-4.905, -1.635, 1.635, 4.905)       # 3.27 m apart
WALL = .62                              # half the thickness of the outer walls
BACK = STYLOBATE_EDGE - TEMPLE_LENGTH
DOORS = (-4.3, -14.0, -24.7, -35.3)     # middle of the doors in the side walls, 2.10 m wide
REAR_DOORS = (-11.0, 0.0, 11.0)
ORCHESTRA_Z, ORCHESTRA_R = -15.9, 3.215
ANTA_STANDS = {-1: 2.12, 1: 3.52}       # Pierre (east) 907.746, Patricia (west) 909.146
# Heights that still stand. Published: west corridor 909.016 and 6 m in the south-west, east corridor 910.066; low where nothing is given.
WEST_STANDS = ((BACK, 6.0), (-33.0, 6.0), (-32.9, 3.39), (-12.0, 3.39), (-11.9, 1.0), (-6.0, 1.0), (-5.9, 0.0), (1.1, 0.0))
EAST_STANDS = ((BACK, 4.44), (-30.0, 4.44), (-29.9, 1.0), (-6.0, 1.0), (-5.9, 0.0), (1.1, 0.0))

# Not published; proportions chosen to fit the measured parts.
BASE_HEIGHT = 0.75
BASE_RADIUS = 1.02
CAPITAL_HEIGHT = 1.75
SIDE_RADIUS = 0.60                      # 1.10 to 1.20 m thick
DOOR_HEIGHT = 3.6

'''+s[b:]
s=s.replace('''GROUND = (196, 158, 126)
ROUGHNESS = {RED: .55, WHITE: .60, PLASTER: .72, LIMESTONE: .78, GOLD: .50, SANDSTONE: .92, GROUND: .97}
''','''GROUND = (196, 158, 126)
# Wall painting of the west corridor, by the published Munsell numbers 10R 3/6, 10YR 7/8, 5G 6/1 and 2.5YR 5/4. The blue cornices have no number.
WALL_RED, YELLOW, GREY_GREEN, STRIPE, BLUE = (117, 52, 42), (219, 167, 71), (142, 154, 146), (160, 112, 92), (58, 98, 150)
PURPLE, PALE = (120, 82, 80), (214, 198, 176)       # sandstone paving slabs
TILE, TIMBER = (152, 110, 86), (108, 80, 56)
ROUGHNESS = {RED: .55, WHITE: .60, PLASTER: .72, LIMESTONE: .78, GOLD: .50, SANDSTONE: .92, GROUND: .97, WALL_RED: .6, YELLOW: .6, GREY_GREEN: .6,
             STRIPE: .6, BLUE: .55, PURPLE: .85, PALE: .85, TILE: .9, TIMBER: .85}
''')
a=s.index('def leaf_ring('); b=s.index('def subdivide(')
new=r'''def capital(mesh, x, z, y0, y1, r, lod):
    """The published capital: a lower drum with bushy acanthus in two rows, an upper drum with fluted stems, vines, fruit
    and four large scrolls at the corners. The arrangement of the vines and the fruit is simplified."""
    from solids import abacus, leaf, scroll, tube
    h, sides = y1 - y0, (32, 14)[lod]
    mesh.lathe(x, z, [(y0, r * 1.06), (y0 + .05 * h, r * 1.10), (y0 + .07 * h, r * .96), (y0 + .5 * h, r * 1.0), (y0 + .51 * h, r * 1.05), (y0 + .55 * h, r * 1.02),
                      (y0 + .75 * h, r * 1.10), (y0 + .87 * h, r * 1.30)], LIMESTONE, INFERRED, sides)
    ray = lambda a: (np.array([math.cos(a), 0, math.sin(a)]), np.array([-math.sin(a), 0, math.cos(a)]))
    for tier, (low, tall, lean, wide) in enumerate(((.07, .30, .30, .80), (.24, .32, .42, .80))):
        for j in range(8):
            out, side = ray(2 * math.pi * (j + tier / 2) / 8)
            leaf(mesh, np.array([x, y0 + low * h, z]) + out * r * .97, out, side, r * wide, tall * h, lean * r, (8, 2)[lod], LIMESTONE, INFERRED, .28)
    for q in range(4):
        out, side = ray(math.pi / 4 + q * math.pi / 2)
        k = .105 * h
        scroll(mesh, np.array([x, y0 + .87 * h - k, z]) + out * r * 1.66, side, k, r * .30, lod, LIMESTONE, INFERRED)
        if lod:
            continue
        leaf(mesh, np.array([x, y0 + .52 * h, z]) + out * r * 1.02, out, side, r * .42, .33 * h, r * .58, 6, LIMESTONE, INFERRED, .2)
        front, along = ray(q * math.pi / 2)
        for s in (-1, 1):                       # fluted stems, and a vine that runs from each of them to the fruit in the middle
            foot = np.array([x, y0 + .52 * h, z]) + front * r * 1.0 + along * s * r * .42
            tube(mesh, [foot, foot + front * r * .10 + [0, .12 * h, 0], foot + front * r * .20 + along * s * r * .10 + [0, .22 * h, 0]], [.05, .045, .07], 6, LIMESTONE, INFERRED)
            tube(mesh, [foot + front * r * .12 + [0, .12 * h, 0] + along * -s * r * t + front * r * .10 * t + np.array([0, .10 * h * math.sin(4.2 * t), 0]) for t in np.linspace(0, .40, 6)],
                 .022, 5, LIMESTONE, INFERRED)
        c = np.array([x, y0 + .70 * h, z]) + front * r * 1.14                                   # pomegranate or pine cone
        mesh.lathe(c[0], c[2], [(c[1] - .13, .02), (c[1] - .10, .09), (c[1], .135), (c[1] + .09, .10), (c[1] + .12, .045), (c[1] + .17, .07), (c[1] + .175, .01)],
                   LIMESTONE, INFERRED, 10, *((8, .12) if q % 2 else (0, 0)))
    abacus(mesh, x, z, r * 1.55, y0 + .87 * h, y1, 0, lod, LIMESTONE, INFERRED)


def column(mesh, x, z, lod, stands, floor=0.0, r0=COLUMN_RADIUS, low=RED, split=BASE_HEIGHT + RED_PLASTER, known=COLUMN_HEIGHT, near=True):
    """stands: height above 0 of the bare drums that are there today. known: height up to which the column is more than a guess."""
    fine = lod == 0 and near
    sides, smooth = 144 if fine else 72 if lod == 0 else 48, 48 if fine else 24
    k = r0 / COLUMN_RADIUS
    base, cap = BASE_HEIGHT * k, CAPITAL_HEIGHT * k
    top = COLUMN_HEIGHT - cap
    mesh.lathe(x, z, [(floor, r0 - .012), (stands, r0 - .012)], SANDSTONE, MEASURED, smooth)
    mesh.add([(x, stands, z)] + [(x + (r0 - .012) * math.cos(a), stands, z + (r0 - .012) * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 17)],
             [(0, 1, 0)] * 18, [(0, i + 1, i) for i in range(1, 17)], SANDSTONE, MEASURED)
    # White limestone Attic base: attested type, estimated profile.
    b = BASE_RADIUS * k
    mesh.lathe(x, z, [(floor + y * k, q * k if q < .85 and q > .7 else b * q) for y, q in ((0.0, 1), (0.05, 1.02), (0.14, 1.035), (0.23, 1.02), (0.28, 1), (0.30, .93), (0.38, .87),
                      (0.46, .89), (0.48, .93), (0.55, .945), (0.63, .92), (0.66, .80), (BASE_HEIGHT, COLUMN_RADIUS))], LIMESTONE, INFERRED, smooth)

    def radius(y):
        return r0 * (1 - 0.13 * max(0, (y - floor - base) / (top - floor - base)) ** 1.6)     # taper is not published

    # Flat coloured plaster below, ridged white plaster above it. The diameter is that of the drums, so the plaster is a little wider.
    mesh.lathe(x, z, [(y, radius(y) + .01) for y in np.linspace(floor + base, split, 3)], low, INFERRED, smooth)
    mesh.lathe(x, z, [(split, radius(split) * 1.012 + .01), (split + .06, radius(split) * 1.012 + .01)], WHITE, INFERRED, smooth)
    for y0, y1, e in ((split + .06, min(known, top), INFERRED), (min(known, top), top, HYPOTHETICAL)):
        if y1 - y0 > .01:
            mesh.lathe(x, z, [(y, radius(y) + .01) for y in np.linspace(y0, y1, 7 if fine else 4)], WHITE, e, sides, flutes=24, depth=0.055)
    capital(mesh, x, z, top, COLUMN_HEIGHT, radius(top), 0 if fine else 1)


def blocks(mesh, x0, x1, y0, y1, z0, z1, color, evidence):
    mesh.box((min(x0, x1), y0, min(z0, z1)), (max(x0, x1), y1, max(z0, z1)), color, evidence)


def outer_walls(mesh, lod):
    """Side and rear walls: bare stone as high as it stands, with a skin of plaster in front that shows the finished wall."""
    from build_mafraq_umm_al_jimal_west_church import around, solid
    from build_mafraq_umm_al_jimal_barracks import Face
    low = min(PRONAOS_FLOOR, 0)
    ways = [around(z, 2.10, low, DOOR_HEIGHT, evidence=HYPOTHETICAL) for z in DOORS]
    for s, stands in ((1, WEST_STANDS), (-1, EAST_STANDS)):
        x = s * (ANTA_X + WALL)
        outside, inside = Face((x, 0, 0), (0, 0, 1), (s, 0, 0)), Face((x - s * 2 * WALL, 0, 0), (0, 0, 1), (-s, 0, 0))
        solid(mesh, outside, BACK, -.6, low, COLUMN_HEIGHT, 2 * WALL, SANDSTONE, ways, stands, HYPOTHETICAL, lod=lod)
        for face in (outside, inside):
            face.o = face.o + face.n * .02
            solid(mesh, face, BACK, -.6, low, COLUMN_HEIGHT, .02, PLASTER, ways, 6.0, HYPOTHETICAL, lod=lod, inside=False, cap=False, sure=INFERRED)
        painting(mesh, inside, [w for w in ways], BACK + 1.3, -1.0, INNER_FLOOR, lod)
        # End of the wall in the line of the columns. Only its place is known, from marks on the floor blocks.
        from solids import square_pier
        square_pier(mesh, s * ANTA_X, .92, 2 * WALL + .06, 1.6, 0, COLUMN_HEIGHT, lod, PLASTER, LIMESTONE, HYPOTHETICAL)
        blocks(mesh, s * ANTA_X - WALL - .045, s * ANTA_X + WALL + .045, .69, 4.4, -.70, .935, PLASTER, INFERRED)
    back = Face((0, 0, BACK), (1, 0, 0), (0, 0, -1))
    ways = [around(x, 2.10, low, DOOR_HEIGHT, evidence=HYPOTHETICAL) for x in REAR_DOORS]
    e = ANTA_X + WALL
    solid(mesh, back, -e, e, low, COLUMN_HEIGHT, 2 * WALL, SANDSTONE, ways, ((-e, 4.44), (-2, 4.44), (0, 6.0), (e, 6.0)), HYPOTHETICAL, lod=lod)
    for z, n in ((BACK - .02, -1), (BACK + 2 * WALL + .02, 1)):
        face = Face((0, 0, z), (1, 0, 0), (0, 0, n))
        solid(mesh, face, -e, e, low, COLUMN_HEIGHT, .02, PLASTER, ways, 6.0, HYPOTHETICAL, lod=lod, inside=False, cap=False, sure=INFERRED)


def painting(mesh, face, ways, u0, u1, y, lod):
    """Red and yellow panels in dark frames under a blue cornice. The colours were found on the corridor walls; the design is not clear, so its order is a guess."""
    d, top = .012, y + 3.6
    free = [u0] + [q for w in sorted(ways, key=lambda w: w['a']) for q in (w['a'] - .25, w['b'] + .25)] + [u1]
    for a, b in zip(free[::2], free[1::2]):
        if b - a < 1:
            continue
        sheet = lambda p, q, low, high, color, deep: face.quad(mesh, ((p, low, deep), (q, low, deep), (q, high, deep), (p, high, deep)), color, HYPOTHETICAL)
        sheet(a, b, y, y + .55, GREY_GREEN, d)
        sheet(a, b, y + .55, y + .63, STRIPE, d)
        n = max(1, round((b - a) / 1.7))
        for i in range(n):
            p, q = a + (b - a) * i / n, a + (b - a) * (i + 1) / n
            m = p + (q - p) * .68
            for g, h, color in ((p + .06, m - .06, WALL_RED), (m + .06, q - .06, YELLOW)):
                sheet(g, h, y + .75, top - .35, STRIPE, d)
                sheet(g + .05, h - .05, y + .80, top - .40, color, 2 * d)
        face.box(mesh, a, b, top - .22, top - .10, 0, .05, BLUE, HYPOTHETICAL)
        face.box(mesh, a, b, top - .10, top, 0, .11, WHITE, HYPOTHETICAL)


def inner_temple(mesh, lod):
    """The first temple inside the later one: two front columns between square wall ends, eight supports on each side, six at the back."""
    from solids import square_pier
    for x in (-PRONAOS_X, PRONAOS_X):
        column(mesh, x, PRONAOS_Z, lod, 2.6, PRONAOS_FLOOR)
    for s in (-1, 1):
        x = s * INNER_X
        blocks(mesh, x - .93, x + .93, PRONAOS_FLOOR, ANTA_STANDS[s], INNER_FRONT - .05, INNER_FRONT - 2.0, SANDSTONE, MEASURED)
        square_pier(mesh, x, INNER_FRONT, 1.92, 2.05, PRONAOS_FLOOR, COLUMN_HEIGHT, lod, PLASTER, LIMESTONE, INFERRED)
        blocks(mesh, s * (SIDE_X - .6), s * (SIDE_X + .6), PRONAOS_FLOOR, 1.0, INNER_FRONT - 2.0, SIDE_Z[0], SANDSTONE, MEASURED)
        blocks(mesh, s * (SIDE_X - .59), s * (SIDE_X + .59), 1.0, COLUMN_HEIGHT, INNER_FRONT - 2.0, SIDE_Z[0], PLASTER, HYPOTHETICAL)
        for i, z in enumerate(SIDE_Z):
            column(mesh, s * SIDE_X, z, lod, .75, INNER_FLOOR, SIDE_RADIUS, (RED, YELLOW)[i % 2], 5.0, 8.45, near=False)
        # Later walls between these columns carried the seats and the platforms behind them.
        blocks(mesh, s * (SIDE_X - .42), s * (SIDE_X + .42), INNER_FLOOR, 1.0, SIDE_Z[0], REAR_Z, SANDSTONE, MEASURED)
        blocks(mesh, s * (SIDE_X - .42), s * (SIDE_X + .42), 1.0, UPPER_FLOOR, SIDE_Z[0], REAR_Z, SANDSTONE, INFERRED)
        heart(mesh, s * SIDE_X, REAR_Z, s, lod, 4.75 if s > 0 else 6.86)
    for x in REAR_X:
        column(mesh, x, REAR_Z, lod, 8.45 if x > 0 else 4.75, INNER_FLOOR, SIDE_RADIUS, YELLOW if abs(x) < 3 else RED, 5.0, 8.45, near=False)
    blocks(mesh, -SIDE_X, SIDE_X, INNER_FLOOR, 1.0, REAR_Z - .4, REAR_Z + .4, SANDSTONE, MEASURED)
    blocks(mesh, -SIDE_X, SIDE_X, 1.0, UPPER_FLOOR, REAR_Z - .4, REAR_Z + .4, SANDSTONE, INFERRED)
    beam = (COLUMN_HEIGHT, COLUMN_HEIGHT + .7)
    blocks(mesh, -SIDE_X - .6, SIDE_X + .6, *beam, PRONAOS_Z - .6, PRONAOS_Z + .6, PLASTER, HYPOTHETICAL)
    blocks(mesh, -SIDE_X - .6, SIDE_X + .6, *beam, REAR_Z - .6, REAR_Z + .6, PLASTER, HYPOTHETICAL)
    for s in (-1, 1):
        blocks(mesh, s * (SIDE_X - .6), s * (SIDE_X + .6), *beam, PRONAOS_Z - .6, REAR_Z + .6, PLASTER, HYPOTHETICAL)


def heart(mesh, x, z, s, lod, stands):
    """Corner support: a square pier with two half-columns, heart-shaped on the plan."""
    r, top = SIDE_RADIUS, COLUMN_HEIGHT - 1.4
    for y0, y1, e, grow, color in ((INNER_FLOOR, stands, MEASURED, 0, SANDSTONE), (stands, 8.45, INFERRED, 0, WHITE), (8.45, top, HYPOTHETICAL, 0, WHITE),
                                   (INNER_FLOOR, stands, INFERRED, .015, WHITE)):
        g = r + grow
        blocks(mesh, x - g, x + g, y0, y1, z - g, z + g, color, e)
        for cx, cz in ((x - s * r, z), (x, z + r)):
            mesh.lathe(cx, cz, [(y0, g), (y1, g)], color, e, (24, 12)[lod])
    x0, x1 = x + s * (r + .15), x - s * (2 * r + .15)
    blocks(mesh, x0, x1, top, COLUMN_HEIGHT, z - r - .15, z + 2 * r + .15, LIMESTONE, HYPOTHETICAL)


def seats(mesh, lod):
    """The small theatre of the 1st century AD. Four rows and the walk below them are there today; the upper rows were lost."""
    n, zc = (24, 12)[lod], ORCHESTRA_Z
    tops = [1.48] + [1.87 + .3633 * k for k in range(4)] + [2.96 + .38 * k for k in range(1, 6)]
    radii = [ORCHESTRA_R] + [ORCHESTRA_R + 1.5 + .58 * k for k in range(9)] + [ORCHESTRA_R + 1.5 + .58 * 9]
    wide = SIDE_X - .42
    at = lambda r, a: (r * math.sin(a), zc - r * math.cos(a))
    for i, y in enumerate(tops):
        e, below = MEASURED if i < 5 else HYPOTHETICAL, tops[i - 1] if i else INNER_FLOOR
        r0, r1 = radii[i], radii[i + 1]
        lim = lambda r: math.asin(min(1, wide / r))
        for j in range(n):
            t0, t1 = -1 + 2 * j / n, -1 + 2 * (j + 1) / n
            if i == 0:                              # walk of white and purple slabs
                pass
            # Beyond the side walls a row only exists behind the middle.
            (a, b), (c, d) = (at(r0, t0 * lim(r0)), at(r0, t1 * lim(r0))), (at(r1, t1 * lim(r1)), at(r1, t0 * lim(r1)))
            mesh.quad((a[0], below, a[1]), (b[0], below, b[1]), (b[0], y, b[1]), (a[0], y, a[1]), SANDSTONE, e)
            mesh.quad((a[0], y, a[1]), (b[0], y, b[1]), (c[0], y, c[1]), (d[0], y, d[1]), (PALE, PURPLE)[j % 2] if i == 0 else SANDSTONE, e)
        for s in (-1, 1):                           # ends of the rows
            if r0 < wide:
                p, q = s * r0, s * min(r1, wide)
                k = [(p, INNER_FLOOR, zc), (q, INNER_FLOOR, zc), (q, y, zc), (p, y, zc)]
                mesh.quad(*(k if s > 0 else k[::-1]), SANDSTONE, e)
        if i and not lod:                           # three stairs: a half step in front of every row
            for a in (-.72, 0, .72):
                (x, z), out, side = at(r0 - .13, a), np.array([math.sin(a), 0, -math.cos(a)]), np.array([math.cos(a), 0, math.sin(a)])
                c = np.array([x, 0, z])
                p = [c - side * .35 - out * .15, c + side * .35 - out * .15, c + side * .35 + out * .15, c - side * .35 + out * .15]
                h = [np.array([0, below + .004, 0]), np.array([0, (below + y) / 2, 0])]
                mesh.quad(p[0] + h[0], p[1] + h[0], p[1] + h[1], p[0] + h[1], SANDSTONE, e)
                mesh.quad(p[0] + h[1], p[1] + h[1], p[2] + h[1], p[3] + h[1], SANDSTONE, e)
                mesh.quad(p[1] + h[0], p[2] + h[0], p[2] + h[1], p[1] + h[1], SANDSTONE, e)
                mesh.quad(p[3] + h[0], p[0] + h[0], p[0] + h[1], p[3] + h[1], SANDSTONE, e)
    y, r = UPPER_FLOOR, radii[-1]                   # platform behind the seats
    lim = math.asin(wide / r)
    for j in range(n):
        a, b = at(r, (-1 + 2 * j / n) * lim), at(r, (-1 + 2 * (j + 1) / n) * lim)
        mesh.quad((a[0], y, a[1]), (b[0], y, b[1]), (b[0], y, REAR_Z), (a[0], y, REAR_Z), SANDSTONE, INFERRED)
    # Floor of the orchestra: long slabs of white, red and purple sandstone, running north to south.
    count = 13
    for i in range(count):
        x0, x1 = (-1 + 2 * i / count) * ORCHESTRA_R, (-1 + 2 * (i + 1) / count) * ORCHESTRA_R
        z0, z1 = (zc - math.sqrt(max(0, ORCHESTRA_R ** 2 - x * x)) for x in (x0, x1))
        y = INNER_FLOOR + .01
        mesh.quad((x0, y, zc + 2.6), (x1, y, zc + 2.6), (x1, y, z1), (x0, y, z0), (PALE, WALL_STONE, PALE, PURPLE)[i % 4], MEASURED)


def superstructure(mesh, lod):
    """The architrave was never found. Everything here is a labelled hypothesis."""
    h, e = COLUMN_HEIGHT, ANTA_X + WALL + .05
    front, back = .85, BACK - .05
    bands = [(h, h + .22, 0, PLASTER), (h + .22, h + .46, .05, PLASTER), (h + .46, h + .56, .12, WHITE),
             (h + .56, h + 1.08, .04, RED), (h + 1.08, h + 1.20, .16, WHITE), (h + 1.20, h + 1.50, .46, LIMESTONE)]
    for x0, x1, z0, z1 in ((-e, e, -.85, front), (-e, e, back, back + 1.3), (-e, -e + 1.3, back + 1.3, -.85), (e - 1.3, e, back + 1.3, -.85)):
        for y0, y1, grow, color in bands:
            g = [grow if abs(q) in (e, front, abs(back)) else 0 for q in (x0, x1, z0, z1)]
            blocks(mesh, x0 - g[0], x1 + g[1], y0, y1, z0 - g[2], z1 + g[3], color, HYPOTHETICAL)
    count = (64, 26)[lod]
    for i in range(count):
        x = -e + (i + .5) * 2 * e / count
        blocks(mesh, x - .11, x + .11, h + 1.02, h + 1.20, front + .1, front + .34, WHITE, HYPOTHETICAL)
    count = (21, 11)[lod]
    for i in range(count):
        x = -e + (i + .5) * 2 * e / count
        mesh.lathe(x, front + .02, [(h + .67, .02), (h + .70, .13), (h + .82, .17), (h + .94, .13), (h + .97, .02)], GOLD, HYPOTHETICAL, 10)
    # Gable and roof. A flat wooden ceiling hides the roof from below.
    y0, y1, w = h + 1.50, TOTAL_HEIGHT, e + .46
    a, b, inset = front + .46, back - .46, front - .02
    mesh.triangle((-w + 1.6, y0, inset), (w - 1.6, y0, inset), (0, y1 - .36, inset), PLASTER, HYPOTHETICAL)
    mesh.triangle((w, y0, b), (-w, y0, b), (0, y1, b), PLASTER, HYPOTHETICAL)
    from church import _tilted                                                                                # noqa: F401  (tile rows)
    for s in (-1, 1):
        c, d = (0, y1 - .36, a), (s * (w - 1.6), y0, a)
        ci, di = (0, y1 - .36, inset), (s * (w - 1.6), y0, inset)
        A, B = (s * w, y0, a), (0, y1, a)
        quads = [((d, A, B, c), LIMESTONE), ((c, ci, di, d), WHITE)]
        rows = (40, 1)[lod]
        for i in range(rows):                       # rows of tiles, each a little higher than the next one down
            t0, t1 = i / rows, (i + 1) / rows
            lift = .035 if not lod else 0
            p = lambda t, up, z: (s * w * (1 - t), y0 + (y1 - y0) * t + up, z)
            quads.append(((p(t0, lift, a), p(t0, lift, b), p(t1, 0, b), p(t1, 0, a)), TILE))
            if lift:
                quads.append(((p(t0, 0, a), p(t0, 0, b), p(t0, lift, b), p(t0, lift, a)), TILE))
        for k, color in quads:
            mesh.quad(*(k if s > 0 else k[::-1]), color, HYPOTHETICAL)
    y = h + .75
    mesh.quad((-e + 1.3, y, back + 1.3), (e - 1.3, y, back + 1.3), (e - 1.3, y, -.85), (-e + 1.3, y, -.85), TIMBER, HYPOTHETICAL)
    for i in range(0 if lod else 26):
        z = -1.9 - 1.55 * i
        blocks(mesh, -e + 1.3, e - 1.3, y - .28, y, z - .14, z + .14, TIMBER, HYPOTHETICAL)


def floors(mesh):
    """Paving of the porch and the corridors. Limestone slabs were found in the north of the west corridor."""
    y, e = PRONAOS_FLOOR + .01, ANTA_X - WALL
    mesh.quad((-e, y, STYLOBATE_BACK), (e, y, STYLOBATE_BACK), (e, y, SIDE_Z[0]), (-e, y, SIDE_Z[0]), PALE, INFERRED)
    for s in (-1, 1):
        a, b = sorted((s * (SIDE_X + .42), s * e))
        y = INNER_FLOOR + .01
        mesh.quad((a, y, SIDE_Z[0]), (b, y, SIDE_Z[0]), (b, y, BACK + 1.24), (a, y, BACK + 1.24), PALE, INFERRED)
    a = SIDE_X - .42
    mesh.quad((-a, y, REAR_Z - .4), (a, y, REAR_Z - .4), (a, y, BACK + 1.24), (-a, y, BACK + 1.24), PALE, INFERRED)
    for s in (-1, 1):
        a, b = sorted((s * ORCHESTRA_R, s * (SIDE_X - .42)))
        mesh.quad((a, y, SIDE_Z[0]), (b, y, SIDE_Z[0]), (b, y, ORCHESTRA_Z), (a, y, ORCHESTRA_Z), PALE, INFERRED)
    mesh.quad((-ORCHESTRA_R, y, SIDE_Z[0]), (ORCHESTRA_R, y, SIDE_Z[0]), (ORCHESTRA_R, y, ORCHESTRA_Z + 2.6), (-ORCHESTRA_R, y, ORCHESTRA_Z + 2.6), PALE, INFERRED)
    count = 10                                      # steps between the two stretches of floor blocks; their number is worked out
    for i in range(count):
        y0, z = -FORECOURT_DROP * (i + 1) / count, STYLOBATE_EDGE - .9 + .32 * (i + 1)
        mesh.box((-GAP, -FORECOURT_DROP, z - .32), (GAP, y0 + FORECOURT_DROP / count, z), LIMESTONE, HYPOTHETICAL)
    mesh.box((-GAP, PRONAOS_FLOOR, STYLOBATE_BACK), (GAP, 0, STYLOBATE_EDGE - .9), LIMESTONE, HYPOTHETICAL)


def ground(mesh):
    """Shown only in the 3D viewer: at the site the real platform is there."""
    w = STYLOBATE_WIDTH / 2
    for s in (-1, 1):
        blocks(mesh, s * GAP, s * w, -FORECOURT_DROP, 0, STYLOBATE_BACK, STYLOBATE_EDGE, SANDSTONE, PLATFORM)
    mesh.box((-w, -FORECOURT_DROP, BACK), (w, PRONAOS_FLOOR, STYLOBATE_BACK), SANDSTONE, PLATFORM)
    back = BACK
    mesh.quad((-26, -FORECOURT_DROP, 24), (26, -FORECOURT_DROP, 24), (26, -FORECOURT_DROP, back - 5),
              (-26, -FORECOURT_DROP, back - 5), GROUND, CONTEXT)


'''.replace('WALL_STONE','RED_STONE').replace('''    from church import _tilted                                                                                # noqa: F401  (tile rows)
''','').replace('''            if i == 0:                              # walk of white and purple slabs
                pass
''','')
s=s[:a]+new+s[b:]
s=s.replace("PURPLE, PALE = (120, 82, 80), (214, 198, 176)       # sandstone paving slabs","PURPLE, PALE, RED_STONE = (120, 82, 80), (214, 198, 176), (164, 100, 80)       # sandstone paving slabs").replace("PURPLE: .85, PALE: .85,","PURPLE: .85, PALE: .85, RED_STONE: .85,")
a=s.index('def build(lod):'); b=s.index('def shade(')
s=s[:a]+'''def build(lod):
    mesh = Mesh()
    for x in COLUMN_X:
        column(mesh, x, 0.0, lod, STUMP)
    outer_walls(mesh, lod)
    inner_temple(mesh, lod)
    seats(mesh, lod)
    floors(mesh)
    superstructure(mesh, lod)
    ground(mesh)
    return shade(mesh, (1.6, 3.2)[lod], ROUGHNESS)


'''+s[b:]
s=s.replace("solid[:, 1].min() >= -1e-6","solid[:, 1].min() >= -FORECOURT_DROP - 1e-6")
s=s.replace('''        near = shaft[np.abs(shaft[:, 0] - x) < 1.0]
        low = near[near[:, 1] < BASE_HEIGHT + 1e-4]
''','''        low = shaft[(np.abs(shaft[:, 0] - x) < 1.0) & (np.abs(shaft[:, 2]) < 1.0)]
        assert abs(low[:, 1].max() - STUMP) < 1e-4, 'only the stumps stand'
''').replace("assert abs(width - 1.5) < 0.01","assert abs(width - 1.5) < 0.03")
s=s.replace('Build the evidence-tagged reconstruction of the Great Temple porch, Petra.','Build the evidence-tagged reconstruction of the Great Temple, Petra.')
open(p,'w',encoding='utf8',newline='\n').write(s)
