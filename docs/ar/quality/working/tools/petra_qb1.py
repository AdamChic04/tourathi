import re
p='build_petra_qasr_al_bint.py'; s=open(p,encoding='utf8').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(a,s.count(a)); s=s.replace(a,b)
def fn(name,new):
    global s
    a=s.index(f'def {name}('); m=re.search(r'\n\n\n',s[a:]); s=s[:a]+new.strip('\n')+s[a+m.start():]
r("from solids import prism, round_capital, slab, square_pier\n","from church import roof_face\nfrom nabataean import BUST\nfrom relief import carve\nfrom solids import prism, round_capital, slab, square_pier\n")
r("SHAFT_R = .74                               # eroded cores measure 1.3 m across; the stucco is lost\n",
"""CORE_R = .65                                # the worn stumps measure 1.3 m across
SHAFT_R = .74                               # with its stucco, an estimate; one publication gives drums of 2.00 m, which the stumps do not show
SKIN = .025                                 # stucco in front of the stone that stands
# Inner hall and sanctuary, from the plan on the information board, +-0.2 m (its columns give 44.5 pixels a metre).
CELLA_BACK, CHAMBER_BACK, INNER_BACK = -19.07, -24.78, -26.1
OPENING, ROOM, NICHE_X, NICHE_Z = (4.53, 10.84), (3.87, 10.93), (2.53, 2.10), (-22.84, -26.33)
ROOM_COLUMNS, ROOM_COLUMN_R, ROOM_Z = (6.43, 9.02), .42, -19.6
DAIS = 1.40                                 # published height of the middle platform
WINDOW = (-22.3, -21.0, 7.45, 9.60)         # in the east wall: z and height, read off a photograph with the known corners, +-0.3 m
""")
r("DOOR_H = 10.2\n","DOOR_H = 10.2\nUPPER_FLOOR, ROOM_TOP = 6.1, 11.0           # floor and top of the upper side rooms; only their two storeys are published\n")
r("PAVING = (204, 170, 140)\n","PAVING = (204, 170, 140)\nWHITE = (232, 226, 212)                     # local white stone of the floor and the foot of the inner walls\n")
r("PAVING: .95}","PAVING: .95, WHITE: .6}")
r("FRONT = Face(",'''def pane(mesh, face, u0, u1, y0, y1, d, color, evidence, hole=None):
    """Thin skin on a wall, seen from outside, with one square opening if wanted."""
    flip = np.cross(face.a, [0, 1, 0]) @ face.n < 0
    cells = [(u0, u1, y0, y1)]
    if hole and u0 < hole[0] and hole[1] < u1 and y0 < hole[3] and hole[2] < y1:
        a, b, c, e = hole[0], hole[1], max(y0, hole[2]), min(y1, hole[3])
        cells = [(u0, a, y0, y1), (b, u1, y0, y1)] + [q for q in ((a, b, y0, c), (a, b, e, y1)) if q[3] - q[2] > .01]
    for a, b, c, e in cells:
        q = [face.o + face.a * u + np.array([0, y, 0]) + face.n * d for u, y in ((a, c), (b, c), (b, e), (a, e))]
        mesh.quad(*(q[::-1] if flip else q), color, evidence)


FRONT = Face(''')
r("REAR = Face((0, 0, BACK), (-1, 0, 0), (0, 0, -1))\n","""REAR = Face((0, 0, BACK), (-1, 0, 0), (0, 0, -1))
EAST_IN = Face((-INNER_X, 0, 0), (0, 0, -1), (1, 0, 0))  # insides: u is -z
WEST_IN = Face((INNER_X, 0, 0), (0, 0, 1), (-1, 0, 0))   # u is z
""")
fn('column','''
def column(mesh, x, stump, lod):
    """Column on a high plinth; the steps of the porch run between the plinths. The stone core stands, its stucco is lost."""
    turn = (28, 14)[lod]
    slab(mesh, (x, COLUMN_Z), .97, .97, PODIUM, -.58, 0, STONE, MEASURED)
    mesh.lathe(x, COLUMN_Z, [(-.58, CORE_R * 1.25), (-.1, CORE_R * 1.25), (.1, CORE_R), (stump - .01, CORE_R), (stump, 0)], STONE, MEASURED, turn)
    slab(mesh, (x, COLUMN_Z), 1.0, 1.0, PODIUM, -.55, 0, STUCCO, INFERRED)
    mesh.lathe(x, COLUMN_Z, [(-.55 + .85 * t, SHAFT_R * s) for t, s in ((0, 1.32), (.1, 1.36), (.28, 1.36), (.38, 1.28), (.44, 1.16), (.58, 1.12),
               (.66, 1.2), (.82, 1.2), (.92, 1.08), (1, 1))], STUCCO, INFERRED, turn)
    size = lambda y: SHAFT_R - .09 * (y / CAPITAL_Y) ** 1.5
    mesh.lathe(x, COLUMN_Z, [(y, size(y)) for y in np.linspace(.3, CAPITAL_Y, (8, 4)[lod])], STUCCO, INFERRED, turn)
    round_capital(mesh, x, COLUMN_Z, CAPITAL_Y, CAPITAL_TOP, size(CAPITAL_Y), lod, CARVED, INFERRED)
''')
r("level = MEASURED if i < 3 and s < 0 else INFERRED","level = MEASURED if i < 3 and s < 0 else INFERRED      # these three still carry their stucco")
r("""        else:                                               # round frame; the bust it held was cut away
            face.boss(mesh, u, y, .30, .035, .07, 8, STUCCO, level)""","""        else:                                               # round frame; the bust it held was cut away, whom it showed is unknown
            face.boss(mesh, u, y, .30, .035, .07, 8, STUCCO, level)
            if lod == 0:
                carve(mesh, SimpleNamespace(o=face.o + face.n * .03, a=face.a, n=face.n), u - .24, y - .29, .48, BUST, .07, CARVED, HYPOTHETICAL)""")
r("from pathlib import Path\n","from pathlib import Path\nfrom types import SimpleNamespace\n")
# gable and roof
a=s.index("        line = lambda x: ATTIC - .25"); b=s.index("def walls(")
s=s[:a]+'''    wide, front, back = HALF - .9, -1.12, BACK + .55
    eave, ridge = ATTIC - .1, ATTIC - .1 + ROOF * wide
    for s in (-1, 1):
        edge = [(s * wide, eave, front), (s * wide, eave, back), (0, ridge, back), (0, ridge, front)]
        roof_face(mesh, edge if s > 0 else [edge[1], edge[0], edge[3], edge[2]], lod, HYPOTHETICAL, TILE, WOOD)
    mesh.box((-.14, ridge - .05, back), (.14, ridge + .12, front), TILE, HYPOTHETICAL)
    prism(mesh, [(-wide, CORNICE), (wide, CORNICE), (wide, eave - .1), (0, ridge - .1), (-wide, eave - .1)], (0, 0, 0), (1, 0, 0), (0, 0, 1), back + .02, back + .4, STUCCO, HYPOTHETICAL)


'''+s[b:]
r("def gable(mesh):","def gable(mesh, lod):"); r("    gable(mesh)\n","    gable(mesh, lod)\n    sanctuary(mesh, lod)\n")
fn('walls','''
def walls(mesh, lod):
    """The stone that stands, and in front of it the stucco that covered it."""
    thick = HALF - INNER_X
    for face, inner, sign, stands in ((EAST, EAST_IN, 1, EAST_TOP), (WEST, WEST_IN, -1, WEST_TOP)):
        a, b = sorted((sign * BACK, -sign * .1))
        hole = WINDOW if face is EAST else None
        # Stone core. The window goes right through the east wall.
        cells = [(a, b, PODIUM, stands)]
        if hole:
            cells = [(a, hole[0], PODIUM, stands), (hole[1], b, PODIUM, stands), (hole[0], hole[1], PODIUM, hole[2]), (hole[0], hole[1], hole[3], stands)]
        for u0, u1, y0, y1 in cells:
            face.box(mesh, u0, u1, y0, y1, -thick, 0, STONE, MEASURED)
        parts = spans((a, b), EAST_SECTIONS) if face is EAST else [(a, b, INFERRED)]
        for u0, u1, level in parts:
            face.box(mesh, u0, u1, stands, CAPITAL_TOP + .02, -thick, 0, STONE if level == MEASURED else WALLING, level)
        pane(mesh, face, a, b, PODIUM, CAPITAL_TOP, SKIN, WALLING, INFERRED, hole)
        flip = (lambda h: (-h[1], -h[0], h[2], h[3])) if hole else None
        pane(mesh, inner, *sorted((-a, -b)), 0, CEILING, SKIN, WALLING, INFERRED, flip(hole) if hole else None)
        c, d = sorted((sign * (BACK + 1.7), -sign * (PIER_D + .05)))
        for y, h, grow in STRINGS[1:]:
            face.box(mesh, c, d, y, y + h, 0, grow, CARVED, MEASURED if face is EAST else INFERRED)
        # Slot of a wooden beam that was built into the wall against earthquakes; the stucco hid it.
        pane(mesh, face, c, d, STRINGS[0][0], STRINGS[0][0] + .10, .012, WOOD, MEASURED, hole)
        face.box(mesh, c, d, CAPITAL_Y - .12, CAPITAL_Y + .04, 0, .08, CARVED, MEASURED if face is EAST else INFERRED)
        count = 11
        for i in range(count):                              # sunk panels along the foot of the wall
            u0, u1 = c + (d - c) * (i + .16) / count, c + (d - c) * (i + .84) / count
            for p, q, y0, y1 in ((u0 - .18, u0, .9, 2.55), (u1, u1 + .18, .9, 2.55), (u0, u1, 2.35, 2.55), (u0, u1, .9, 1.1)):
                face.bar(mesh, p, q, y0, y1, 0, .07, CARVED, (MEASURED if face is EAST and i < 7 else INFERRED))
        # Corner pier at the back.
        e, f = sorted((sign * (BACK - .02), sign * (BACK + 1.6)))
        face.box(mesh, e, f, PODIUM, stands, 0, .06, STONE, MEASURED if face is EAST else INFERRED)
        pane(mesh, face, e, f, PODIUM, CAPITAL_TOP, .06 + SKIN, STUCCO, INFERRED)
        face.box(mesh, e, f, stands, CAPITAL_TOP, 0, .06, STUCCO, INFERRED)
        face.box(mesh, e, f, CAPITAL_Y, CAPITAL_TOP - .1, .05, .20, CARVED, INFERRED)
    REAR.box(mesh, -INNER_X, INNER_X, PODIUM, BACK_TOP, -1.2, 0, STONE, MEASURED)
    REAR.box(mesh, -INNER_X, INNER_X, BACK_TOP, CAPITAL_TOP + .02, -1.2, 0, WALLING, INFERRED)
    pane(mesh, REAR, -HALF, HALF, PODIUM, CAPITAL_TOP, SKIN, WALLING, INFERRED)
    for y, h, grow in STRINGS[1:3]:                         # both ledges go on round the back
        REAR.box(mesh, -HALF, HALF, y, y + h, 0, grow, CARVED, MEASURED)
    pane(mesh, REAR, -HALF, HALF, STRINGS[0][0], STRINGS[0][0] + .10, .012, WOOD, MEASURED)
    for s in (-1, 1):
        u0, u1 = sorted((s * (HALF - 1.6), s * HALF))
        REAR.box(mesh, u0, u1, PODIUM, CAPITAL_TOP, 0, .06, STUCCO, INFERRED)
        REAR.box(mesh, u0, u1, CAPITAL_Y, CAPITAL_TOP - .1, .05, .20, CARVED, INFERRED)


def sanctuary(mesh, lod):
    """Hall and three-part sanctuary: a raised middle bay between side rooms on two floors. The plan is known, the heights are not."""
    face = Face((0, 0, CELLA_BACK), (1, 0, 0), (0, 0, 1))
    wall = lambda x0, x1, y0, y1, z0, z1, color=WALLING, level=INFERRED: mesh.box((min(x0, x1), y0, z0), (max(x0, x1), y1, z1), color, level)
    hall = DOOR_Z - DOOR_WALL
    mesh.quad((-INNER_X, .0, hall), (INNER_X, 0, hall), (INNER_X, 0, INNER_BACK), (-INNER_X, 0, INNER_BACK), WHITE, INFERRED)
    mesh.quad((-DOOR_HALF, .004, DOOR_Z), (DOOR_HALF, .004, DOOR_Z), (DOOR_HALF, .004, hall), (-DOOR_HALF, .004, hall), WHITE, INFERRED)
    mesh.box((-INNER_X, CEILING + .45, INNER_BACK), (INNER_X, CEILING + .6, hall), WOOD, HYPOTHETICAL)
    for i in range(16):
        x = -INNER_X + 2 * INNER_X * (i + .5) / 16
        mesh.box((x - .22, CEILING, INNER_BACK), (x + .22, CEILING + .46, hall), WOOD, HYPOTHETICAL)
    # White slabs along the foot of the walls, 0.80 m high.
    for inner in (EAST_IN, WEST_IN):
        inner.box(mesh, *sorted((-hall, -CELLA_BACK) if inner is EAST_IN else (hall, CELLA_BACK)), 0, .8, 0, .05, WHITE, INFERRED)
    back = Face((0, 0, hall), (-1, 0, 0), (0, 0, -1))
    for s in (-1, 1):
        back.box(mesh, *sorted((s * DOOR_HALF, s * INNER_X)), 0, .8, 0, .05, WHITE, INFERRED)
        # Wall between the middle bay and the room, side wall of the room and the front between them.
        wall(s * OPENING[0], s * NICHE_X[0], 0, CEILING, NICHE_Z[0], CELLA_BACK)
        wall(s * ROOM[0], s * NICHE_X[1], 0, CEILING, INNER_BACK, NICHE_Z[0])
        wall(s * OPENING[1], s * INNER_X, 0, CEILING, CHAMBER_BACK, CELLA_BACK)
        wall(s * ROOM[0], s * INNER_X, 0, CEILING, INNER_BACK, CHAMBER_BACK)
        face.box(mesh, *sorted((s * NICHE_X[0], s * OPENING[0])), 0, .8, 0, .05, WHITE, INFERRED)
        face.box(mesh, *sorted((s * OPENING[1], s * INNER_X)), 0, .8, 0, .05, WHITE, INFERRED)
        low, high = sorted((s * OPENING[0], s * OPENING[1]))
        for y0, y1, z0, z1, grow, color in ((UPPER_FLOOR - .75, UPPER_FLOOR, CHAMBER_BACK, CELLA_BACK - .1, 0, WALLING), (UPPER_FLOOR - .14, UPPER_FLOOR, CELLA_BACK - .1, CELLA_BACK + .14, 0, CARVED),
                                            (ROOM_TOP, ROOM_TOP + .6, ROOM_Z - .5, CELLA_BACK - .1, 0, CARVED), (ROOM_TOP + .6, CEILING, ROOM_Z - .4, CELLA_BACK - .15, 0, WALLING)):
            mesh.box((low, y0, z0), (high, y1, z1), color, HYPOTHETICAL)
        for x in ROOM_COLUMNS:
            for foot, top in ((0, UPPER_FLOOR - .75), (UPPER_FLOOR, ROOM_TOP)):
                level = INFERRED if foot == 0 else HYPOTHETICAL
                slab(mesh, (s * x, ROOM_Z), .55, .55, foot, foot + .16, 0, CARVED, level)
                mesh.lathe(s * x, ROOM_Z, [(foot + y, ROOM_COLUMN_R * k) for y, k in ((.16, 1.28), (.28, 1.28), (.36, 1.08), (.44, 1.0))] + [(top - .75, ROOM_COLUMN_R * .86)], STUCCO, level, (18, 9)[lod])
                round_capital(mesh, s * x, ROOM_Z, top - .75, top, ROOM_COLUMN_R * .86, lod, CARVED, HYPOTHETICAL)
        # Steps up to the platform on both sides of its front.
        for i in range(5 if lod == 0 else 1):
            h = DAIS * (i + 1) / 6 if lod == 0 else DAIS / 2
            wall(s * 1.75, s * NICHE_X[0], 0, h, -20.0 - .3, -20.0 + .28 * (4 - i) if lod == 0 else -19.4, WHITE, INFERRED)
    wall(-NICHE_X[0], NICHE_X[0], 0, DAIS, INNER_BACK, -20.0, WHITE, INFERRED)
    mesh.box((-NICHE_X[1], 0, INNER_BACK - .02), (NICHE_X[1], CEILING, INNER_BACK + .1), WALLING, INFERRED)
    for x in (-NICHE_X[1], -.72, .72, NICHE_X[1]):         # flat pilasters round the middle bay
        mesh.box((x - .2, DAIS, INNER_BACK + .1), (x + .2, 8.6, INNER_BACK + .22), CARVED, HYPOTHETICAL)
    mesh.box((-NICHE_X[1], 8.6, INNER_BACK + .1), (NICHE_X[1], 9.2, INNER_BACK + .4), CARVED, HYPOTHETICAL)
''')
r("""        mesh.box((a, 0, z0), (b, CEILING - .02, z1), WALLING, MEASURED)
""","""        mesh.box((a, 0, z0), (b, CEILING - .02, z1), STONE, MEASURED)
""")
r("-DOOR_WALL, 0, WALLING, MEASURED)","-DOOR_WALL, 0, STONE, MEASURED)")
r("        a, b = sorted((s * (DOOR_HALF - .02), s * (DOOR_HALF + .55)))","""        for z, along, out in ((z1, 1, 1), (z0, -1, -1)):   # its stucco, on both sides
            side = Face((0, 0, z), (along, 0, 0), (0, 0, out))
            pane(mesh, side, *sorted((s * along * DOOR_HALF, s * along * INNER_X)), 0, CEILING - .02, SKIN, WALLING, INFERRED)
        a, b = sorted((s * (DOOR_HALF - .02), s * (DOOR_HALF + .55)))""")
r("(ARCH_R + .1, ARCH_Y + ARCH_R + .1, z1 - .05), STUCCO, HYPOTHETICAL)     # its edges are inside the wall","(ARCH_R + .1, ARCH_Y + ARCH_R + .1, z1 - .05), STUCCO, HYPOTHETICAL)     # its edges are inside the wall\n    for along, z in ((1, z1), (-1, z0)):\n        pane(mesh, Face((0, 0, z), (along, 0, 0), (0, 0, along)), -DOOR_HALF, DOOR_HALF, DOOR_H + .5, CEILING - .02, SKIN, WALLING, HYPOTHETICAL)")
r("slab(mesh, (x, -PIER_D / 2), PIER_W / 2 + .012, PIER_D / 2 + .012, PODIUM, stands, 0, STUCCO, MEASURED)","slab(mesh, (x, -PIER_D / 2), PIER_W / 2 - .012, PIER_D / 2 - .012, PODIUM, stands, 0, STONE, MEASURED)")
r("""    for i in range(steps):
        mesh.box((-INNER_X + .3, PODIUM, z0 - .02), (INNER_X - .3, PODIUM - PODIUM * (i + 1) / steps - .004 * (i == steps - 1), z1 - (z1 - z0) * i / steps), MARBLE, INFERRED)""",
"""    flight(mesh, INNER_X - .3, PODIUM, -.004, z0, z1, steps, MARBLE, INFERRED)""")
r("def podium(mesh):",'''def flight(mesh, half, low, high, z0, z1, steps, color, evidence, lift=0.0):
    """Stairs without the parts nobody sees: a tread and a riser for every step, and both ends."""
    h, run = (high - low) / steps, (z1 - z0) / steps
    for i in range(steps):
        y0, y1, z = low + h * i + (lift if i else 0), low + h * (i + 1) + lift, z1 - run * i + lift
        mesh.quad((-half, y0, z), (half, y0, z), (half, y1, z), (-half, y1, z), color, evidence)
        mesh.quad((-half, y1, z), (half, y1, z), (half, y1, z - run), (-half, y1, z - run), color, evidence)
        for s in (-1, 1):
            q = [(s * half, low, z - run), (s * half, low, z), (s * half, y1, z), (s * half, y1, z - run)]
            mesh.quad(*(q if s < 0 else q[::-1]), color, evidence)


def podium(mesh):''')
a=s.index("    h = (PODIUM - GROUND) / steps\n"); b=s.index("    for s in (-1, 1):\n        a, b = sorted((s * STAIR_X, s * PODIUM_X))")
s=s[:a]+"""    flight(mesh, STAIR_X, GROUND, PODIUM - .05, z0 - .04, z1 - .04, steps, STONE, MEASURED)
    flight(mesh, STAIR_X, GROUND, PODIUM - .05, z0 - .04, z1 - .04, steps, MARBLE, INFERRED, .04)
"""+s[b:]
# walk roofs
a=s.index("    low, high = top_y + 1.05, STRINGS[1][0]"); b=s.index("def ground(")
s=s[:a]+'''    low, high = top_y + 1.05, STRINGS[1][0]
    out, back, front = SMALL_X + .55, z_back - .55, SMALL_Z[0] + .5
    for s in (-1, 1):                                       # hipped at the back corners
        p = [(s * out, low, front), (s * out, low, back), (s * HALF, high, BACK), (s * HALF, high, front)]
        roof_face(mesh, p if s > 0 else [p[1], p[0], p[3], p[2]], lod, HYPOTHETICAL, TILE, WOOD)
        p = [(s * out, low - .1, front - .02), (s * HALF, low - .1, front - .02), (s * HALF, high - .1, front - .02)]
        mesh.triangle(*(p if s < 0 else p[::-1]), STUCCO, HYPOTHETICAL)
    roof_face(mesh, [(out, low, back), (-out, low, back), (-HALF, high, BACK), (HALF, high, BACK)], lod, HYPOTHETICAL, TILE, WOOD)


'''+s[b:]
r("return shade(mesh, (3.2, 7.0)[lod], ROUGHNESS)","return shade(mesh, (2.8, 7.0)[lod], ROUGHNESS)")
open(p,'w',encoding='utf8',newline='\n').write(s)
q='materials/palette/petra-qasr-al-bint.json'; t=open(q,encoding='utf8').read()
t=t.replace('"class": "paving", "sure": "medium"}\n','"class": "paving", "sure": "medium"},\n  "WHITE": {"old": [232, 226, 212], "new": [226, 220, 205], "class": "limestone", "sure": "medium", "masonry": {"course": 0.8, "length": 1.1, "joint": "tight"}}\n'); open(q,'w',encoding='utf8',newline='\n').write(t)
