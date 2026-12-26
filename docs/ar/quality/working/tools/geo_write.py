import json, os
Q = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MJ = 'Q/tools/mesh_check.json'
OUT = {}
def m(id, score, why, *problems):
    OUT[id] = {'score': {'geometry': score}, 'why': why, 'problems': [dict(zip(('severity', 'what', 'evidence', 'fix', 'source'), p)) for p in problems]}
def pic(i, k=1): return f'Q/shots/geometry{"" if k == 1 else k}_{i}.png'
C, M, S = 'critical', 'major', 'minor'

m('petra-great-temple', 7, 'The porch gable stops in mid-air behind the columns and nothing closes the 42 m long side walls; columns themselves are good.',
 (M, 'The porch roof and gable end in mid-air behind the porch: the building looks like a loose porch from any oblique view.', 'superstructure() stops at z0 = PORCH_BACK-.8 (about -6.2) with one flat triangle; antae() runs on 42 m behind with nothing between; seen from the side in Q/shots.', 'build_great_temple.py superstructure(): carry entablature, gable and roof back to z = -(TEMPLE_LENGTH-STYLOBATE_EDGE), or add a cella front wall with a door opening at PORCH_BACK and a rear wall, all HYPOTHETICAL.', 'build_great_temple.py'),
 (M, 'The entablature does not reach the side antae: 3.5 m of air between its end and the wall it should rest on.', 'Entablature half width COLUMN_X[-1]+.85 = 9.41, ANTA_X centre 12.96, inner face about 12.16.', 'superstructure(): x1 = ANTA_X + .8 (then widen the gable w and lower its slope), or say in the text that the join is unknown.', 'measured in script'),
 (M, 'Capitals are crude for the size: two rings of 8 leaves and four round balls for volutes, and the underside is open.', 'column(): lathe starts at r*1.09 with no ring to the shaft; the volutes are lathes of radius .18.', 'column(): prepend (top, r) to the capital profile; use a shared Corinthian capital with third leaf ring, spiral volutes and helices (see shared).', 'build_great_temple.py column()'),
 (M, 'The roof is two bare flat sheets with no tiles, thickness or eave.', 'superstructure(): one quad per slope in SANDSTONE.', 'Use a pan-and-cover tile helper (see shared) and close the eave with a .15 m high edge.', 'build_great_temple.py'),
 (S, 'Hidden duplicate faces waste triangles.', f'692 m2 of coplanar same-place faces under 1 mm apart ({MJ}); no visible flicker found.', 'antae()/moulding(): leave out bottom and top faces of stacked boxes.', MJ))
m('petra-treasury', 4, 'A one-sided photo relief with torn edges and no simple level, so it only holds up from straight in front.',
 (C, 'The model is a single sheet with a stepped, torn outline and no sides, so any step sideways shows ragged edges and nothing behind.', 'Q/shots/visual_petra-treasury.png oblique views: side and top edges are stair-stepped, base is cut off jagged.', 'build_treasury.py: clip the relief to the drawn outline polygon, add a side wall skirt .5-1 m deep in rock colour at every open edge, and end the base in a straight line at ground level. Better: rebuild as modelled geometry like the other temples.', 'build_treasury.py'),
 (M, 'Columns, cornices and pediment lines are wavy and melted when seen obliquely.', 'Same picture, oblique view.', 'Replace the measured relief by modelled columns, entablatures, tholos and urn using solids.py; use the photo only as colour.', 'build_treasury.py'),
 (M, 'There is no simple level, so a slow phone cannot switch down.', 'model.glb holds only the detailed mesh (mesh_check: lod0 only).', 'Write a second mesh with about a quarter of the triangles (sample the relief grid at double step, keep the outline).', MJ),
 (S, 'Black patch behind the urn at the top.', 'Q/shots/visual_petra-treasury.png.', 'Fill the untextured triangles with the average rock colour or remove them from the sheet.', 'picture'))
m('jerash-nymphaeum', 9, 'Rich and convincing from the front, but the porch above the columns is open from below and the aedicula gables are loose slabs.',
 (M, 'From the visitor\'s place you look up into open entablature and gable pieces of the porch.', 'Back faces at y 9.1-9.2, z about 9.8 (Q/tools/geo_inverted.log) and Q/shots/geometry_jerash-nymphaeum.png.', 'build_jerash_nymphaeum.py porch block: add a ceiling quad at y = top from z0 to z1 between the column pairs and close the prism ends of the gable.', 'build_jerash_nymphaeum.py ~380-405'),
 (M, 'The small gables over the niches are made of separate slabs that do not meet at the peak or corners.', 'Close view of the upper storey.', 'Build each raking cornice as one prism with a mitred peak: shape points (reach, eave),(0,peak),(0,peak+t),(reach,eave+t) for both sides sharing the same x=0 edge, and butt it on the horizontal cornice.', 'picture'),
 (S, 'Statues are crude lumps at close range.', 'Close view.', 'Raise the lathe/ellipsoid sides to 24 and add drapery folds of .02 m, or drop the statues and leave empty niches.', 'picture'),
 (S, '1471 triangles lie under the ground and 160 are degenerate; 161 long slivers.', MJ, 'Start the back wall and basin at PAVE-.05 and skip niche fans of radius 0.', MJ))
m('amman-temple-of-hercules', 8, 'Good overall mass, but the step between porch and cella roof has a dark hole and 40% of the triangles can never be seen.',
 (M, 'Dark hole and notch where the wide porch roof steps down to the narrow cella roof.', pic('amman-temple-of-hercules') + ' three-quarter views; roof() uses two widths at CELLA_Z0-.5 with no wall between.', 'build_amman_hercules.py roof(): add a closing gable wall at z = CELLA_Z0-.5: polygon between line(reach) and line(narrow) and down to TOP, STONE, HYPOTHETICAL.', 'build_amman_hercules.py roof()'),
 (M, 'The rear gable is a plain triangle without any moulding.', 'cella(): one prism at z1.', 'Repeat the three raking cornice bands of pediment() at z1 with grow .10/.50/.68 on half = CELLA_X.', 'build_amman_hercules.py cella()'),
 (M, 'Capitals too simple for 10 m columns and open underneath.', 'solids.round_capital: two rings of 8 leaves, ball volutes, first ring at 1.1 r.', 'Shared capital fix.', 'solids.py round_capital'),
 (S, '5540 m2 of hidden duplicate faces and 40% triangles seen from nowhere.', MJ, 'The courses on the cella walls are 18 full boxes per side: replace by face quads with joint strips.', MJ))
m('petra-qasr-al-bint', 8, 'The front is well detailed, but the rear walk roof is inside out and renders black and the main roof is open at the back.',
 (M, 'The roof of the walk behind the temple is inside out and draws dark.', 'Q/tools/geo_inverted.log: 105 m2 seen only from behind; prism at line 321 uses along=(0,0,1), out=(1,0,0). Stair cheeks at line 301 have the same fault.', 'Fix solids.prism handedness (see shared); no change needed here after that.', 'build_petra_qasr_al_bint.py 301, 321'),
 (M, 'You can look into the roof from behind: the rear end has no gable.', 'gable(): the only tympanum prism is at z=0; roof prisms run to BACK+.9 with nothing under them.', 'gable(): add prism([(-HALF+.9,ATTIC-.25),(HALF-.9,ATTIC-.25),(0,line(0))]) at z = BACK+.9, depth .4, STUCCO, HYPOTHETICAL.', 'build_petra_qasr_al_bint.py gable()'),
 (M, 'The roof shows ribs only running across the slope at 1.1 m, not tiles.', 'gable(): count = 22 cross ribs.', 'Use the pan-and-cover helper with .45 m spacing and closed eave ends.', 'picture'),
 (S, '3399 m2 hidden coplanar faces.', MJ, 'Drop faces between stacked mouldings.', MJ))
m('mafraq-umm-al-jimal-barracks', 9, 'Shape is complete and clean but every wall is smooth: no stone courses on a basalt block building.',
 (M, 'Outer walls and towers have no stone joints at all; the building reads as smooth plaster.', pic('mafraq-umm-al-jimal-barracks') + ' visitor and near view; the script has its own wall() that draws no joints.', 'In wall() of this script add the joints() helper used by solid(), rows .42 m, on the outer faces within reach of the visitor (or draw them only where plaster has fallen, if the plaster is meant).', 'build_mafraq_umm_al_jimal_barracks.py'),
 (M, 'Windows are bare square holes and the string course a flat dark strip.', 'Close view.', 'Give windows a stone frame .12 wide projecting .03 and an iron grille (2 uprights, 3 bars of .02 m); string course box .06 deep instead of a colour strip.', 'picture'),
 (S, 'The defence boxes are plain blocks.', 'Three-quarter view.', 'Set them on two or three brackets .25 wide and leave the floor open between brackets.', 'picture'),
 (S, 'Only 17% of the triangles can be seen from the visitor area.', '.834 unseen, ' + MJ, 'Build inner rooms with lod=1 geometry in the detailed level.', MJ))
m('mafraq-umm-al-jimal-west-church', 7, 'The shipped file is older than its script and the wall ends are turned inside out, giving dark strips at the corners.',
 (M, 'Dark vertical strips at wall ends and corners.', '33 m2 of end faces reversed, 5469 pixels in the visitor view (Q/tools/geo_inverted.log).', 'solid(): in `if ends:` use `q if side > 0 else q[::-1]` (shared).', 'build_mafraq_umm_al_jimal_west_church.py solid()'),
 (M, 'The shipped model is out of date: joint lines stop .35 m from every opening.', 'Q/tools/geo_stale.log: rebuilding gives 588 more triangles than assets/ar/.../model.glb.', 'Run the script again and ship the result.', 'geo_stale.log'),
 (M, 'Towers and the aisle top are open boxes seen from above, and the roof of the east apse is missing.', pic('mafraq-umm-al-jimal-west-church') + ' rear three-quarter view.', 'Add flat() roofs at 1 m below each parapet and a half cone (church.apse roof=TILES) over the apse, HYPOTHETICAL.', 'picture'),
 (M, 'The door is a flat black slab and the windows are blank squares.', 'solid(leaf=True) draws one DARK quad.', 'Use qaa.leaves for doors; shared grille helper for windows.', 'solid()'),
 (S, '47% of the triangles are seen from nowhere.', MJ, 'Leave out inner sheets of closed rooms.', MJ))
m('irbid-gadara-octagonal-church', 9, 'Good plan and columns, but the wall tops poke through the roof all the way round and the shipped file is old.',
 (M, 'A broken white line runs round the roof where the wall top pokes through.', pic('irbid-gadara-octagonal-church') + ', confirmed in ' + pic('gadara', 2) + '.', 'Lower WALL_TOP in the outer solid() (line 75) by .10 m and the drum top DRUM (line 61) by .10, or raise the roof_face points by .10.', 'build_irbid_gadara_octagonal_church.py 61, 75'),
 (M, 'The shipped model is out of date.', '160 triangles fewer than the script gives (geo_stale.log).', 'Rebuild and ship.', 'geo_stale.log'),
 (M, 'The floor pieces face down, so they get wrong shadow and shading.', '84 m2 seen only from behind; quads at lines 164-166 have normal -Y.', 'Reverse the corner order of these quads.', 'build_irbid_gadara_octagonal_church.py 164-166'),
 (S, 'Drum and outer windows are bare holes.', 'Close view.', 'Shared window grille helper.', 'picture'),
 (S, 'Sky is visible under the doors.', 'Close view.', 'Add a threshold box .1 high through the whole wall depth at each door.', 'picture'))
m('madaba-mount-nebo-basilica', 10, 'Convincing building with tiled roofs; light gaps show where hall and aisle roofs meet and the shipped file is old.',
 (M, 'Light lines and gaps where the nave wall meets the aisle roof and by the side room at the east end.', pic('nebo', 2) + ' and three-quarter views.', 'Run shed_roof .15 m into the nave wall (wall point z minus .15) and stop the side room walls .10 below the roof line.', 'build_madaba_mount_nebo_basilica.py'),
 (S, 'The shipped model is out of date.', '88 triangles missing (geo_stale.log).', 'Rebuild and ship.', 'geo_stale.log'),
 (S, 'Apse shows flat facets from outside.', 'church.apse n = 20.', 'n = (40, 16)[lod].', 'church.py apse()'),
 (S, 'No joints on the walls of the narthex passage.', 'Close view.', 'Pass courses=.45 to these solid() calls.', 'picture'))
m('madaba-machaerus-royal-courtyard', 9, 'The colonnade is good but every outer corner of the court is an open slit into a hollow wall.',
 (M, 'All four outer corners are open: a dark slit into the hollow walls.', pic('mach', 2) + '; 47 m2 seen only from behind; solid() at line 126 has no ends.', 'Line 126: ends=True (after the shared fix), and run u0/u1 out by the wall thickness so that the walls meet.', 'build_madaba_machaerus_royal_courtyard.py 126'),
 (M, 'Only two of the four roof slopes have tile ribs.', pic('madaba-machaerus-royal-courtyard'), 'Give roof_face ribs=True on all four slopes and extend ribs into the hips.', 'church.py roof_face()'),
 (M, 'Outer walls are blank and the doors have no leaves.', 'Three-quarter views.', 'courses=.5 on the outer faces; qaa.leaves in each door hole.', 'picture'),
 (S, 'The throne apse is a crude box outside.', 'Rear view.', 'Close it with a half-round shell of 24 sides and a half cone roof, or finish the box with a cornice .15 m deep.', 'picture'))
m('amman-qasr-al-abd', 10, 'Facade and corner towers are well worked, but the corner gables end cut off in the middle of the roof.',
 (M, 'The small gable roofs over the corners stop part way back with a vertical cut end.', pic('abd', 2) + ' and three-quarter view.', 'Carry each corner gable to the tower rear wall and close it with a tympanum in STONE.', 'build_amman_qasr_al_abd.py'),
 (M, 'The lions have stair-stepped outlines.', 'Close view: steps follow the relief grid.', 'relief.carve: halve the grid step (line 106: .09 to .045) and move edge vertices onto the outline.', 'relief.py carve()'),
 (S, '346 very long thin triangles.', MJ, 'Cut long frieze panels at every 2 m (panel step=.5).', MJ),
 (S, 'The main roof is a flat patchwork.', 'View from above.', 'One floor() per bay with a parapet edge .2 high.', 'picture'))
m('irbid-pella-civic-complex-church', 10, 'Well proportioned with tiled roofs, but old in the app, and the simple level is visibly another colour.',
 (M, 'The shipped model is out of date.', '316 triangles missing (geo_stale.log).', 'Rebuild and ship.', 'geo_stale.log'),
 (M, 'The simple level changes colour by 12-25% of the picture; the switch depends on frame time, so it can happen close up.', MJ + ' lod comparison; ArScene.measurePace.', 'Keep all coloured parts (floor, bands, tiles ribs at double spacing) in lod 1.', MJ),
 (S, 'The apse roof has no tiles and the apse window reveals show dark.', 'Rear three-quarter view.', 'Ribs along the cone lines (12) in church.apse; reverse the reveal quads.', 'church.py apse()'),
 (S, 'Long blank end wall of the nave.', 'West view.', 'Small blind arches or a string course at the height of the side roofs, HYPOTHETICAL (windows and joints exist).', 'picture'))
m('mafraq-dayr-al-kahf-fort', 10, 'Complete and clean fort; the gate is plain and the shipped file lacks 424 triangles.',
 (M, 'The shipped model is out of date.', '424 triangles missing (geo_stale.log).', 'Rebuild and ship.', 'geo_stale.log'),
 (M, 'The main gate is plain: no frame, pivots, bands or lintel relief.', pic('mafraq-dayr-al-kahf-fort'), 'Frame .3 wide projecting .05, lintel box .5 high, two leaves with qaa.leaves.', 'picture'),
 (S, 'Inner walls have no joints.', 'Court view.', 'Pass courses=.38 to rooms() in ranges() as the outer walls have.', 'fort.py rooms()'),
 (S, 'Door leaves hang .04 m above the ground.', 'Close view.', 'Leaf bottom at y = .005 or add a sill .04 high.', 'picture'))
m('aqaba-mamluk-castle', 6, 'Both gate turrets and all corner towers are inside out, so the main front carries a ripple pattern where the visitor looks.',
 (C, 'The two gate turrets and the corner towers are inside out and show dark ripples on the main front.', '868 m2 and 226,161 pixels seen from behind (geo_inverted.log); ' + pic('aqaba', 2) + '; paths at lines 86-89 and 135-137 run the wrong way for fort.skin.', 'Reverse the path in all skin() calls of these blocks (path[::-1]; the inner ones without [::-1]) and the arrow-slit quads stay as they are; add the assertion from shared to skin().', 'build_aqaba_mamluk_castle.py 86-90, 135-139'),
 (M, 'The red stone bands disappear in the simple level.', '16-18% of the picture changes; `bands(...) if not lod else None`.', 'Draw bands() in both levels, in lod 1 with one box per wall.', 'build_aqaba_mamluk_castle.py 60 and walls()'),
 (M, 'Turrets have no stone joints beside walls that have them.', 'Close view.', 'skin(): add a joint ring box .02 high every BAND with colour JOINTS[STONE].', 'fort.py skin()'),
 (M, 'The box over the gate is a plain block that covers an arched window.', 'Visitor view; BOX block.', 'Move it below the window or leave the window out; add three slits .1 x .6 and an open floor between the brackets.', 'build_aqaba_mamluk_castle.py BOX'),
 (S, 'Arrow slits are flat black quads.', 'Close view; quads .012 in front of the wall.', 'Sink them .3 m with side faces (box in DARK behind a hole).', 'build_aqaba_mamluk_castle.py'),
 (S, '82% of the triangles cannot be seen from the visitor area.', MJ, 'Build the far curtain walls with lod=1 geometry.', MJ))
m('aqaba-wadi-ramm-temple-of-allat', 6, 'The shrine side walls are open, hollow sheets right in front of the visitor and the roof edge flickers.',
 (C, 'The side walls of the shrine end as two thin sheets with nothing between, right beside the entrance.', pic('allat', 2) + '; 10.5 m2 / 5595 pixels seen from behind; lines 81-84 call solid() without ends.', 'Lines 83 and 84: ends=True after the shared solid() fix.', 'build_aqaba_wadi_ramm_temple_of_allat.py 81-84'),
 (M, 'Jagged flicker on the shrine roof edge.', 'Wall caps and roof slab both at SHRINE_TOP = 3.5 (0 mm apart, different colour); confirmed in the picture.', 'cap=False on the shrine walls, or put the roof bottom at SHRINE_TOP+.01.', 'build_aqaba_wadi_ramm_temple_of_allat.py'),
 (M, 'The simple level changes colour by 4-14%.', MJ, 'Keep column drums and floor colours in lod 1.', MJ),
 (S, 'Columns and capitals are plain.', 'Close view.', 'Shared capital; 32 sides in lod 0.', 'solids.py'))
m('amman-roman-theatre-stage', 8, 'The stage wall is rich, but both side wings are hollow shells with torn edges and gaps.',
 (M, 'Side wings are open shells: ragged edge at the side door and a white gap at the foot.', pic('theatre', 2) + ', around x = -20; solid() at lines 186 and 192 without ends.', 'ends=True on lines 186 and 192, start them at y = -.05 and let the wing run .1 into the stage wall.', 'build_amman_roman_theatre_stage.py 186, 192'),
 (M, 'The stage doors have no leaves and show sky.', 'Visitor view.', 'qaa.leaves in the three doors, HYPOTHETICAL.', 'picture'),
 (M, 'Niche heads and the round stage front are faceted.', 'Close view.', 'Use the shared segment rule (at most 3 mm sagitta): 24 or more per half circle.', 'solids.niche'),
 (S, 'Upper capitals use the simple form although the visitor looks at them.', 'Close view.', 'Pass lod=0 for capitals of the first two storeys.', 'picture'),
 (S, 'Other-colour faces 0 mm apart at the wing doors.', '51 m2 (' + MJ + '), mostly out of sight.', 'Offset door frames by .01 m.', MJ))
m('tafilah-khirbet-edh-dharih-temple', 8, 'Rich front, but from the side the gable stands alone above an open room and sky shows through the windows.',
 (M, 'The gable stands alone above the roofless first room with a plain back, and looks like a stage set from the side.', pic('tafilah-khirbet-edh-dharih-temple') + ' three-quarter views; 31 m2 seen from behind.', 'Add a low gable roof from the gable to the inner room (HYPOTHETICAL) if the historian agrees, or finish the back with joints .55 and a coping .1 m wide.', 'build_tafilah_khirbet_edh_dharih_temple.py'),
 (M, 'Front windows open onto sky because the first room has no roof; without a hint this looks like a mistake.', 'Visitor view; the script says the first room was open.', 'Put a dark wooden shutter or grille in the windows, HYPOTHETICAL.', 'build_tafilah_khirbet_edh_dharih_temple.py'),
 (M, 'The door is an empty hole.', 'Visitor view.', 'qaa.leaves.', 'picture'),
 (S, 'Reliefs are coarse and stepped at the outline.', 'Close view.', 'Halve the step of carve() in nabataean.py (.06 to .03) and snap edge points to the outline.', 'relief.py carve()'))
m('tafilah-khirbet-et-tannur-temple', 8, 'The altar front is recognisable, but the court corners are open and the attic is a loose 1 m screen.',
 (M, 'All corners of the court are open slits into hollow walls.', pic('tannur', 2) + '; lines 94-97 without ends.', 'ends=True on lines 94-97 (after the shared fix).', 'build_tafilah_khirbet_et_tannur_temple.py 94-97'),
 (M, 'The attic is a thin wall standing alone above the front with nothing behind it.', 'Line 67: solid from BEAM_TOP to WALL_TOP only on the front.', 'Return it 1.5 m along both sides or finish it with a coping .1 m wider and lower it to the roof slab.', 'build_tafilah_khirbet_et_tannur_temple.py 67'),
 (M, 'Reliefs are flat and sparse and the bust is crude.', 'Close view.', 'Line 59 BUST: step .05 to .025; deeper relief (.12) on the panels.', 'picture'),
 (S, 'The shipped model is out of date.', '52 triangles missing (geo_stale.log).', 'Rebuild and ship.', 'geo_stale.log'),
 (S, 'No door leaf.', 'Visitor view.', 'qaa.leaves.', 'picture'))
m('ajloun-castle', 9, 'Big and complete, but two brown spikes hang under the gate and the gate passage has no door.',
 (M, 'Two brown spikes hang below the gate corner in front of the visitor.', 'Triangles at x = -5.53 and -4.53, y .98 to -1.8, z about -3.3 (Q/tools check); visible in ' + pic('ajloun-castle') + ' visitor view.', 'GATE_LEFT[0]: replace (0,-1.8),(.3,-1.0) by (0,-.4); if the lower corner is real, also extend the front edge (i == 2) with a Footed line to the same height so that the corner closes.', 'build_ajloun_castle.py 72, 155'),
 (M, 'The gate has no door or portcullis and shows a hole at the far end of the floor.', 'Visitor view.', 'qaa.leaves at 1 m depth in gate(), and a floor() through the passage to the way in.', 'build_ajloun_castle.py gate()'),
 (M, 'Walls hang above the ground at the ditch and ramp, and the ground is a few flat facets.', 'Three-quarter views; rock() has 19 points.', 'Lower wall base by 1 m where it meets rock(), and refine rock() to a 2 m grid with .2 m noise.', 'build_ajloun_castle.py rock()'),
 (S, 'The gallery over the gate is a plain box.', 'Close view.', 'Two slits .12 x .7 and open floor between brackets.', 'build_ajloun_castle.py gate()'),
 (S, '301 triangles under the ground.', MJ, 'Covered by the first fix and base = -.4.', MJ))
m('mafraq-qasr-burqu', 8, 'The tower stands well, but the enclosing walls have dark reversed ends and bury 2140 triangles.',
 (M, 'Dark ends and corners on the enclosing walls.', '36 m2 / 88,234 pixels seen from behind (geo_inverted.log); solid(..., ends=True) in the WALLS loop.', 'Shared solid() ends fix.', 'build_mafraq_qasr_burqu.py build()'),
 (M, 'One corner of the tower hangs over the falling ground.', 'Three-quarter view; base -.3 on edges 1 and 2.', 'tower(): base = -.9 on all edges.', 'build_mafraq_qasr_burqu.py tower()'),
 (M, 'From the visitor\'s place the tower shows no door or window.', 'Visitor view; the only hole is on edge 3.', 'Move the eye point so that edge 3 is visible, or tell the visitor where the door is.', 'gallery/catalog view'),
 (S, 'Walls reach 1.8 m under the ground.', '2140 buried triangles (' + MJ + ').', 'Base -.6 instead of -1.8 (and -1.6 for the round room) with courses starting at 0.', 'build_mafraq_qasr_burqu.py'))
m('karak-castle-reception-hall', 10, 'The room and its doors are good; jamb stones float a little and the wall base is plain.',
 (M, 'Jamb stones stand free of the wall with visible gaps.', pic('karak-castle-reception-hall') + ' close view.', 'Set them .01 into the wall (depth from -.01 instead of a positive offset).', 'picture'),
 (S, 'The lower wall is bare plaster without any skirting or joint.', 'Close view.', 'A stone course .4 high with joints, or a painted dado band, HYPOTHETICAL.', 'picture'),
 (S, 'Outside it is a closed box.', 'Three-quarter views (viewer only).', 'Add a rough rock or rubble outer face, or hide it in the viewer.', 'picture'))
m('maan-shobak-reception-hall', 8, 'Good arches, but a slit to the sky runs up the side passage and the doors do not fill the arches.',
 (M, 'A narrow slit lets sky into the right side passage.', pic('shobak', 2) + '; view line from (3,1.65,1) passes x = 3.11-3.16 for z = -4.4 to -6.6, just outside HALL half width 3.1, y 0-2.', 'triple() low arches reach 3.05-3.15 (SIDES) while HALL is 3.1: end SIDES at 3.0, or start the hall side walls at x = 3.0 with a jamb box from z0 to z1.', 'build_maan_shobak_reception_hall.py 19, 44-50'),
 (M, 'Door leaves are cut off straight below the arch, with sky above them.', 'Visitor view; qaa.leaves stops at head(h, h[a]).', 'qaa.leaves: top edge follows head(h, u) in 8 steps, or add a fixed arched panel above.', 'qaa.py leaves()'),
 (S, 'Thin one-sided wall edges stick up at the back.', 'Rear three-quarter view; inside=False walls lines 63-68.', 'Close their tops with a .4 wide cap.', 'build_maan_shobak_reception_hall.py'),
 (S, 'Light line between the two leaves.', 'Close view.', 'Meet the leaves at m with a .06 cover strip.', 'qaa.py leaves()'))
m('maan-jabal-haroun-church', 9, 'Sound building with small faults: beams poke through the roof and 90% of the triangles are out of the visitor\'s sight.',
 (M, 'Roof beam ends show as small marks on the nave roof.', pic('maan-jabal-haroun-church') + ' three-quarter view.', 'nave_roof/gable_roof beams: lower by .08 or stop .15 short of the eave.', 'church.py gable_roof()'),
 (M, 'The inside of the gable is in stone colour on a plastered wall and lies in the same plane.', 'church.gable_end draws one triangle in the wall colour.', 'gable_end(lining=PLASTER) .005 in front (shared).', 'church.py gable_end()'),
 (S, 'Bare interior.', 'Inside view.', 'Benches, screen and lamp hooks from basilica.screen/table.', 'picture'),
 (S, 'Most of the mesh is never seen from the visitor area (.895).', MJ, 'Drop the inner sheets of rooms the visitor cannot see.', MJ))
m('ajloun-mar-elias-church', 10, 'Complete with tiled roofs; the chancel side walls are one-sided and turned the wrong way.',
 (M, 'The chancel side walls are single sheets facing away from the visitor.', '4385 pixels seen from behind at x = +-4.05, z about -12 (geo_inverted.log).', 'Reverse these quads or build them as solid(..., .5, ends=True).', 'build_ajloun_mar_elias_church.py'),
 (S, 'Side apse roofs have no tiles.', 'Rear view.', 'Radial ribs in church.apse.', 'church.py apse()'),
 (S, 'Side windows are small empty holes in long walls.', 'Side views; stone joints (.5 m) exist but there is nothing else.', 'Shared grille and a .15 m sill and frame round each window.', 'picture'),
 (S, 'The simple level changes colour by 5-9%.', MJ, 'Keep tile ribs at double spacing and floor colours in lod 1.', MJ))
m('amman-darat-al-funun-church', 9, 'Good small church, but the roof has bare patches round the crossing and brown gaps at the inner doors.',
 (M, 'Bare patches without tiles round the crossing.', pic('darat', 2) + '; roof_face leaves out ribs that start outside the eave length.', 'roof_face(): clip each rib line to the polygon instead of dropping it (shared).', 'church.py roof_face()'),
 (M, 'Brown gap at the corner of the doorways into the sanctuary.', pic('darat', 2), 'Run the lining .02 round the jamb; put it .005 in front of the wall.', 'build_amman_darat_al_funun_church.py'),
 (S, 'Floor stops short at the left door so sky shows.', 'Visitor view.', 'Extend floor() through the door depth plus .3.', 'picture'),
 (S, 'Lining and gable share one plane.', '0 mm apart (' + MJ + ').', 'Offset .005 (shared).', 'basilica.py front()/side()'))
m('madaba-umm-ar-rasas-st-stephen', 10, 'The hall is complete and clean, with plain piers; the nave wall tops show through the roof as light lines.',
 (M, 'Light lines on the nave roof where the wall tops come through.', pic('madaba-umm-ar-rasas-st-stephen') + ', ' + pic('ras', 2), 'Lower the clerestory wall top by .10 (basilica.rows top = NAVE-.10).', 'basilica.py rows()'),
 (S, 'Piers are plain square posts.', 'Inside view.', 'Base .1 wider and .25 high, and an impost moulding .12 high in two steps.', 'picture'),
 (S, 'Two floors lie on each other; lining and gable share a plane.', '293 m2 (' + MJ + '), not seen to flicker.', 'Leave out floor() under carpet().', 'church.py carpet()'))
m('jerash-temple-of-artemis', 10, 'Columns, podium and cella are the best of the temples; the capitals are not yet up to their size.',
 (M, 'Capitals have only two rings of 8 leaves and balls for volutes; leaves stand off the bell and the underside is open.', '1370 leaf pieces 1-3 cm off the bell; ' + pic('artemis', 2) + ' (first view).', 'Shared capital; here lod 0 with 12 steps per leaf because the visitor stands under them.', 'solids.py round_capital()'),
 (S, 'The columns carry no beam: right for today, but the model shows the original state elsewhere.', 'Visitor view.', 'Either add a hypothetical architrave .9 high over the porch or state in the text why it is missing.', 'picture'),
 (S, 'The cella roof is a flat lid.', 'Rear view.', 'Low gable with the tile helper, HYPOTHETICAL.', 'picture'))
m('zarqa-hammam-as-sarah', 11, 'Compact and careful; vault ends leave dark wedges behind the front parapet.',
 (M, 'Dark wedges where the vault roofs meet the front parapet.', pic('hammam', 2), 'Run the vault roofs .15 into the parapet wall.', 'build_zarqa_hammam_as_sarah.py'),
 (S, 'Inner doorways are flat black sheets.', 'Sheet at about (-2.65, 0-1.67, -10.62).', 'Remove the sheet and close the room behind it with a dark box 1 m deep.', 'geo_seen.py'),
 (S, 'Rear corner of the pool court is open.', 'Rear view.', 'ends=True there.', 'picture'),
 (S, '104 triangles without area.', MJ, 'Skip pole triangles in the dome grid.', MJ))
m('amman-qasr-mushatta', 11, 'Strong facade; the stone joints stop a metre before the gate block and the rosettes are layered plates.',
 (M, 'Joints stop about 1 m before the gate block, leaving a plain strip.', pic('mush', 2), 'Extend the joints range to the gate edge (joint start u0 instead of u0+1).', 'build_amman_qasr_mushatta.py'),
 (M, 'Rosettes are flat hexagon plates on top of each other.', 'Close view.', '8 petals per rosette with a .06 deep curved profile (lathe sector or solids.leaf) and 24 sides.', 'build_amman_qasr_mushatta.py'),
 (S, 'Inner doorways are black sheets.', 'Inside view.', 'Open them with a dark room 1 m deep.', 'picture'),
 (S, '334 triangles under ground, 188 without area.', MJ, 'Start walls at -.05; skip zero-width facets.', MJ))
m('zarqa-hallabat-mosque', 10, 'Good porch and arches; yellow flicker blotches lie on the floor at the front edge.',
 (M, 'Yellow blotches flicker on the porch floor near the front edge.', 'Two floors at y .05, z -.4 to -.73, colours 212,196,166 and 214,188,144; ' + pic('hallabat', 2), 'Stop the side sheet() and paving(PORCH) at z = LINE-.75, or raise one by .01 m.', 'build_zarqa_hallabat_mosque.py 134-136'),
 (M, 'Open slot between the roof slab and the cornice on the west and front edge.', 'Three-quarter view; sheet() has no edge faces.', 'sheet(): add four edge quads between y-.03 and y+thick.', 'build_zarqa_hallabat_mosque.py sheet()'),
 (S, 'Pilaster bases overhang the platform.', 'Close view.', 'Platform .1 wider or base depth .1 smaller.', 'picture'),
 (S, '45% of the triangles are seen from nowhere; 108 without area.', MJ, 'Skip hidden undersides.', MJ))
m('mafraq-umm-al-jimal-praetorium', 9, 'Rich inside, but the upper front wall is open at its right end and shows it is hollow.',
 (M, 'You look into the hollow upper front wall at its right end.', '(-4.4, 6.7-9, -.8), 3169 pixels seen from behind (geo_inverted.log).', 'ends=True on this wall() call after the shared fix.', 'build_mafraq_umm_al_jimal_praetorium.py'),
 (M, 'Light lines between the stair steps and a stray thin line from the landing to the window.', pic('praet', 2), 'stairs(): let each step overlap the next by .03 in height and depth.', 'build_mafraq_umm_al_jimal_praetorium.py stairs()'),
 (M, 'White slit along the floor inside a door.', 'Floor line at x 4.71-4.74, z -5.1 to -4.1: the floor strip (4.8, EAST-.7) starts .06 too far east.', 'Start the last floor strip at x = 4.65 instead of 4.8 (or run the cross floor to 4.8).', 'build_mafraq_umm_al_jimal_praetorium.py 143'),
 (S, 'Windows have no grilles and lintels are plain slabs.', 'Visitor view.', 'Shared grille; relieving slot .08 above each lintel.', 'picture'))
m('jerash-temple-of-zeus', 7, 'Between architrave, frieze, cornice and gable there are open black slots that the visitor looks into.',
 (M, 'Black slots between the layers of the entablature and below the gable.', '294 m2 seen from behind; ' + pic('zeus', 2) + '; the sweep layers have different projection and no top.', 'solids.sweep(close=True), or add the point (height, -.3) at the end and (0, -.3) at the start of each layer profile in the beams and CROWNING.', 'build_jerash_temple_of_zeus.py; solids.py sweep()'),
 (M, 'Capitals crude for 14 m columns.', 'Close view.', 'Shared capital.', 'solids.py'),
 (M, 'The gable field is empty and the roof has only cross ribs.', pic('jerash-temple-of-zeus'), 'Raking cornice with dentils, tile helper.', 'picture'),
 (S, 'The simple level changes colour by 9%.', MJ, 'Keep frieze colours in lod 1.', MJ))
m('maan-petra-temple-winged-lions', 7, 'Levels do not match between porch, side walls and hall: part of the hall hangs with an open underside.',
 (M, 'The hall wall hangs with an open underside beside the porch, and porch platform and side walls stop at different heights.', pic('wing', 2), 'Give porch walls, side walls and front platform one base: LOW for everything in front of z = 0, and close the step with solid(south(0), ..., LOW, 0, ...).', 'build_maan_petra_temple_winged_lions.py porch()/hall()'),
 (M, 'Loose block at the gable corner; the raking cornice is not joined to the level cornice.', 'Close view; gable() steps of n = 6 pieces.', 'gable(): one piece per side with a vertical cut at x = wide, ending on the level cornice.', 'build_maan_petra_temple_winged_lions.py gable()'),
 (M, 'Bare roof without tiles.', 'gable(): plain quads in PLAIN.', 'Tile helper.', 'build_maan_petra_temple_winged_lions.py gable()'),
 (M, 'Inner capitals are crude; the real ones carried winged lions.', 'Inside view.', 'Shared capital plus winged corner figures in relief instead of balls.', 'picture'),
 (S, '45% of the triangles are seen from nowhere, 216 are buried.', MJ, 'Drop tops and undersides between layers.', MJ))
m('maan-petra-byzantine-church', 9, 'Careful interior; the aisle roofs run over the east block and beams stick through.',
 (M, 'Aisle roofs and beams run on over the parapet of the east block.', pic('pbyz', 2) + '; side(..., MOUTH+.4) and shed_roof x1+.2.', 'side(): add a parameter roof_x1 and pass MOUTH-.02; last beam at MOUTH-.6.', 'basilica.py side(); build_maan_petra_byzantine_church.py halls()'),
 (M, 'A pale strip of the inner lining is visible outside, above the east block.', 'Rear three-quarter view; the arch wall solid(west(MOUTH)) is PLASTER on both sides up to NAVE.', 'sanctuary(): start the outer STONE sheet .04 further out and run it from EAST_BLOCK-.2 to NAVE+.05.', 'build_maan_petra_byzantine_church.py sanctuary()'),
 (S, 'The inner gable is stone coloured on a plastered wall.', 'gable_end(... STONE).', 'gable_end(lining=PLASTER).', 'church.py gable_end()'),
 (S, '607 m2 of hidden faces in one plane.', MJ, 'Offset linings .005.', MJ))
m('amman-nymphaeum', 5, 'A flat wall runs straight across all three apses, so the half-round heart of the building looks like a shallow box.',
 (C, 'The three great apses look flat: the straight rear wall passes through them 2.08 m behind the front and hides the round back.', '37,800 pixels of the visitor view are the inside of back(), e.g. (0,6,-10.38) and (+-25.7,6,-3.96); ' + pic('annymph', 2) + '.', 'back(): start the middle quad at |x| >= 5.96 (R_MID+PIER) and split the slanting quad so that it leaves out +-4.45 m round c = (near+PIER+far)/2; same for the top strips.', 'build_amman_nymphaeum.py back()'),
 (M, 'A flat shelf crosses the half dome of the middle apse.', 'shell() lid at TOP = 12.2 = spring of the half dome.', 'shell(): replace the fan by a ring from the inner radius (R_MID or R_SIDE) to r.', 'build_amman_nymphaeum.py shell()'),
 (M, 'Niches are plain and one upper niche looks like a round hole.', 'Close view.', 'Niche band .12 wide projecting .04 and a shell or half dome with 12 ribs; give upper niches a sill.', 'solids.py niche()'),
 (S, '496 triangles without area, 70 slivers.', MJ, 'Skip pole triangles in patch().', MJ),
 (S, 'The platform is a plain slab.', 'Visitor view.', 'Paving joints every .9 m and a moulded edge .15 high.', 'picture'))
m('amman-citadel-umayyad-mosque', 10, 'The facade niches are the finest detail of the Amman set; the recess sides beside the doors are turned inside out.',
 (M, 'The sides of the door piers are inside out and look dark.', '62 m2 / 8112 pixels at x = +-.79 and +-10.1, z about -.4; solid(..., ends=True) in north_front().', 'Shared solid() ends fix.', 'build_amman_citadel_umayyad_mosque.py north_front()'),
 (S, '96 triangles have normals against their winding.', MJ + ' againstWinding.', 'Reverse the index order of the mirrored part.', MJ),
 (S, 'Capitals inside are plain blocks.', 'Inside view.', 'Four corner leaves .3 high and an abacus.', 'picture'),
 (S, 'Side walls are flat plaster and the roof is one flat sheet.', 'Three-quarter view.', 'Repeat the raised strips of the front (.05 deep) on the side walls; parapet coping .1 wider.', 'picture'))
m('jerash-church-of-st-theodore', 8, 'Large and complete, but the apse inside is turned inside out and the half dome does not fit its arch.',
 (M, 'The inside wall of the apse faces away from the visitor.', '104 m2 / 12,579 pixels seen from behind; apse() line 139.', 'Line 139: order (x0,y0,z0),(x1,y0,z1),(x1,y1,z1),(x0,y1,z0).', 'build_jerash_church_of_st_theodore.py 139'),
 (M, 'Dark cracks between the half dome and the arch in front.', 'Vault has n = 24 segments, the arch in solid() 16.', 'Use one count: n = (32, 16)[lod] in both (shared: solid(segments=)).', 'build_jerash_church_of_st_theodore.py apse()'),
 (M, 'East end of the court walls hangs as a thin sheet below the side wall.', 'Rear three-quarter view.', 'ends=True and base = COURT on the last court wall.', 'picture'),
 (S, 'Thin slits of light beside the east piers and under the east doors.', pic('theodore', 2), 'Run piers .05 into the wall; threshold box .1 high.', 'picture'),
 (S, '869 m2 of hidden faces in one plane.', MJ, 'Offset or drop.', MJ))
m('jerash-cathedral', 10, 'Rich nave and roofs; the side doors open onto bare sky and the floor stops short of the sills.',
 (M, 'Side doors have no leaves and show bare sky, with a white gap at the sill.', pic('jerash-cathedral'), 'qaa.leaves in ways, and floor() extended by the wall thickness at each door.', 'basilica.py side()'),
 (S, 'Long plain walls outside; only fine joints (.8 m rows) break them.', 'Three-quarter views.', 'String course .15 high under the windows and buttress strips .6 wide, HYPOTHETICAL.', 'picture'),
 (S, 'Chancel slabs are plain.', 'Inside view.', 'Frame .06 and a wreath or cross in relief .015 in basilica.screen.', 'basilica.py screen()'),
 (S, 'Windows are empty.', 'Close view.', 'Shared grille.', 'picture'))
m('amman-citadel-byzantine-church', 11, 'Clean and complete small church; from the entrance you look straight into open tile ends.',
 (M, 'The cover tiles at the porch eave are open dark triangles right above the visitor.', pic('bchurch', 2) + '; church._tilted ribs have no end faces.', 'Close rib ends (shared).', 'church.py _tilted()'),
 (S, 'Doors have no leaves.', 'Visitor view.', 'qaa.leaves.', 'picture'),
 (S, 'The rear wall is a blank surface with joints only.', 'Rear view.', 'One or two small windows, HYPOTHETICAL, only if the historian agrees.', 'picture'))
m('mafraq-umm-al-jimal-cathedral', 9, 'Good stone roof over the aisles; the upper nave wall leaves dark notches at both ends.',
 (M, 'Dark notches at both ends of the upper nave wall beside the gables.', pic('ujc', 2), 'Line 100: run the clerestory solid() from FRONT-.05 to CROSS+.05 and lines 191 to CROSS-.05.', 'build_mafraq_umm_al_jimal_cathedral.py 100, 191'),
 (M, 'The front gable has no stone joints above a wall that has them.', 'Visitor view; gable_end takes no courses.', 'gable_end(courses=) (shared).', 'church.py gable_end()'),
 (S, 'Upper windows look onto black backs.', 'Close view.', 'Open them into the nave or add a grille.', 'picture'),
 (S, '170 m2 of inner wall is seen only from behind.', 'geo_inverted.log, about x = +-8; cause not traced and hardly visible (150 pixels).', 'Check with geo_inverted.py after the shared solid() fix.', 'geo_inverted.log'))
m('irbid-abila-area-e-church', 9, 'Large plan is complete, but the visitor stands in front of a blank wall and the transept roofs have bare patches.',
 (M, 'The main view is a blank narthex wall a few metres away.', pic('irbid-abila-area-e-church') + ' visitor view.', 'Move the start point back 6-8 m or into the nave; add a moulded door frame .3 wide and leaves (joints of .6 m already exist).', 'picture'),
 (M, 'Bare patches in the tiles of the transept roofs.', pic('abila', 2), 'roof_face() rib clipping (shared).', 'church.py roof_face()'),
 (S, 'Capitals are plain blocks.', 'Inside view.', 'church.column with cap leaves in lod 0.', 'church.py column()'),
 (S, 'Apse windows are bare square holes; 68 slivers.', 'Rear view; ' + MJ, 'Round heads (rise = half width) and grille.', 'picture'))

ALL = list(OUT)
def sh(sev, what, ev, fix, src, ids): return dict(severity=sev, what=what, evidence=ev, fix=fix, source=src, ids=ids)
SHARED = [
 sh(M, 'solid(ends=True) draws the wall ends inside out, and walls without ends are hollow and open at every free end.', 'In `if ends:` the quad is `q if side < 0 else q[::-1]`; Q/tools/geo_inverted.log and pictures.', 'Change to `q if side > 0 else q[::-1]`; then set ends=True for every wall end that does not run into another wall.', 'build_mafraq_umm_al_jimal_west_church.py solid()', ['mafraq-umm-al-jimal-west-church','aqaba-wadi-ramm-temple-of-allat','tafilah-khirbet-et-tannur-temple','madaba-machaerus-royal-courtyard','mafraq-umm-al-jimal-praetorium','amman-roman-theatre-stage','amman-citadel-umayyad-mosque','mafraq-qasr-burqu']),
 sh(M, 'fort.skin() turns a tower inside out without warning when the path runs the wrong way.', 'Aqaba: 868 m2.', 'Closed paths: compute the signed area and reverse when needed. Open paths: add outside=(x,z) and assert that the first normal points to it.', 'fort.py skin()', ['aqaba-mamluk-castle']),
 sh(M, 'solids.prism() is inside out when along x up points against out.', 'Qasr al-Bint lines 301 and 321.', '`if np.cross(along,[0,1,0]) @ out < 0:` reverse the side quads (and check front/back faces the same way).', 'solids.py prism()', ['petra-qasr-al-bint']),
 sh(M, 'sound() cannot see inside-out faces, because Mesh.quad takes the normal from the winding.', 'All the reversed faces above passed the existing checks.', 'Add the test of Q/tools/geo_inverted.py (surfaces seen only from behind, limit 1 m2) and Q/tools/mesh_check.py to the build, with a check that model.glb equals a fresh build.', 'church.py sound()/save()', ALL),
 sh(M, 'Six shipped models are older than their scripts.', 'Q/tools/geo_stale.log: missing triangles 160, 316, 88, 424, 588, 52. 34 of 40 match; the treasury was not compared.', 'Rebuild all models after the helper fixes.', 'geo_stale.log', ['irbid-gadara-octagonal-church','irbid-pella-civic-complex-church','madaba-mount-nebo-basilica','mafraq-dayr-al-kahf-fort','mafraq-umm-al-jimal-west-church','tafilah-khirbet-et-tannur-temple']),
 sh(M, 'Capitals: open underneath, only two rings of 8 leaves standing 1-3 cm off the bell, balls instead of volutes.', 'solids.round_capital starts at (y0, r*1.1); pictures of Artemis, Zeus, Hercules.', 'Prepend (y0, r); leaf base radius = bell radius -.01; 8 + 8 leaves plus 8 stalks; volutes as tube() spirals of 1.5 turns, helices half that size; concave abacus with a flower. Same first ring in church.column and build_great_temple.column.', 'solids.py round_capital()/leaf()', ['petra-great-temple','amman-temple-of-hercules','jerash-temple-of-artemis','jerash-temple-of-zeus','maan-petra-temple-winged-lions','jerash-nymphaeum','amman-roman-theatre-stage','aqaba-wadi-ramm-temple-of-allat']),
 sh(M, 'solids.sweep() leaves top, underside and back open, so layers with different projection show black slots.', 'Zeus 294 m2, Jerash nymphaeum porch.', 'sweep(..., close=True): add the points (first height, -.3) and (last height, -.3) to the profile.', 'solids.py sweep()', ['jerash-temple-of-zeus','jerash-nymphaeum','amman-temple-of-hercules','petra-great-temple']),
 sh(M, 'Roof tiles are single thin ribs with open ends, missing at hips and in the simple level.', 'church._tilted, roof_face; open triangles over the visitor at the Citadel church; bare patches at Darat and Abila.', 'Half-round cover tiles r = .08 every .45 m with a closed end disc, cross step .01 every .5 m, ribs clipped to the roof polygon instead of dropped, and ribs at double spacing in lod 1.', 'church.py _tilted(), roof_face()', ['amman-citadel-byzantine-church','amman-darat-al-funun-church','irbid-abila-area-e-church','madaba-machaerus-royal-courtyard','petra-qasr-al-bint','petra-great-temple','maan-petra-temple-winged-lions','irbid-pella-civic-complex-church','ajloun-mar-elias-church']),
 sh(M, 'Doors are flat black slabs or empty; windows have no grille or glass anywhere.', 'Close views of all sites.', 'solid(leaf=True): call qaa.leaves (planks .2 wide, iron bands, ring), leaves following the arch head. New helper grille(face, hole, bars=.02, gap=.14) for windows.', 'solid(); qaa.py leaves()', ['mafraq-umm-al-jimal-west-church','mafraq-umm-al-jimal-barracks','mafraq-umm-al-jimal-praetorium','mafraq-umm-al-jimal-cathedral','irbid-gadara-octagonal-church','irbid-abila-area-e-church','jerash-cathedral','jerash-church-of-st-theodore','amman-citadel-byzantine-church','tafilah-khirbet-edh-dharih-temple','amman-roman-theatre-stage','ajloun-castle']),
 sh(S, 'Arches have a fixed 16 segments whatever their size, and apse domes another number.', 'A 5 m arch has 11 degree steps and 12.5 mm sagitta.', 'n = max(16, ceil(pi/(2*acos(1-.003/r)))) in solid(), church.apse and basilica, and the same n for an arch and the dome behind it.', 'solid(); church.py apse()', ['jerash-church-of-st-theodore','amman-roman-theatre-stage','madaba-mount-nebo-basilica','maan-shobak-reception-hall']),
 sh(M, 'Wall tops come through the roof as light lines.', 'Gadara, Umm ar-Rasas; light gaps at Nebo.', 'Wall top = roof line - .12/cos(slope) in basilica.rows/side, and roof run .15 into higher walls.', 'basilica.py', ['irbid-gadara-octagonal-church','madaba-umm-ar-rasas-st-stephen','madaba-mount-nebo-basilica']),
 sh(S, 'Linings lie exactly on the wall face, and the inside of a gable is in the outside colour without joints.', 'basilica.front/side, church.gable_end: 0 mm.', 'Lining .005 in front; gable_end(lining=, courses=).', 'basilica.py; church.py gable_end()', ['amman-darat-al-funun-church','madaba-umm-ar-rasas-st-stephen','maan-petra-byzantine-church','maan-jabal-haroun-church','mafraq-umm-al-jimal-cathedral']),
 sh(M, 'The app switches to the simple level when the phone is slow, not when the visitor is far away, so missing bands and tiles are seen close up.', 'ArScene.measurePace: over 42 ms for 3 s. Outlines agree within .7%; colours differ up to 18% (Aqaba) and 25% (Pella).', 'Keep every coloured band, floor pattern and some tile ribs in lod 1; save triangles in curves and hidden faces instead.', MJ, ['aqaba-mamluk-castle','irbid-pella-civic-complex-church','aqaba-wadi-ramm-temple-of-allat','ajloun-mar-elias-church','jerash-temple-of-zeus']),
 sh(S, 'Up to half of the triangles can never be seen from anywhere.', 'West church .47, Hallabat .455, Winged Lions .448, Umayyad mosque .436, Praetorium .436, Dharih .41, Hercules .404, Gadara .40, Jabal Haroun .53 (' + MJ + ').', 'Mesh.box(skip=...) for hidden faces, no inner sheets for closed rooms, no floor() under carpet(); spend the saving on capitals and tiles.', MJ, ['mafraq-umm-al-jimal-west-church','zarqa-hallabat-mosque','maan-petra-temple-winged-lions','amman-citadel-umayyad-mosque','mafraq-umm-al-jimal-praetorium','tafilah-khirbet-edh-dharih-temple','amman-temple-of-hercules','irbid-gadara-octagonal-church','maan-jabal-haroun-church']),
]
NOT = ['Real phone and AR view, frame rate and fit on site: not checked.',
 'Pictures of the simple level: not looked at; it was only measured (outline and colour difference).',
 'The treasury came out blank in my own pictures; it was judged from the picture of the visual inspector. It has no simple level, and it was not compared with its script.',
 'Flicker on phones with a 16 bit depth buffer: not checked. In the preview only Allat and Hallabat were seen to flicker.',
 'Not every inner room of every building was looked at. 14 close views were made without hypothetical parts, so missing roofs in geometry2 pictures are not reported as faults.',
 'Loose pieces reported by the checker were followed up only in part: two beams at the Amman citadel church (y 4.2, z -16.6/-14.7), roof beams at the Umm al-Jimal cathedral (y 8.5-8.7) and arch pieces at Abila (y 3.6-4.2, z -17.7) are unconfirmed and not listed as problems.',
 'Seen-from-behind values at Darat al-Funun and the Umm al-Jimal cathedral were not traced to a cause.',
 'The checker needs about 6 minutes for all 41 with 5 processes on this busy machine, not the one minute asked for.']
ids = [e['id'] for e in json.load(open(Q + '/base/assets/ar/catalog.json', encoding='utf8'))['experiences']]
assert list(OUT) == ids or set(OUT) == set(ids), set(OUT) ^ set(ids)
for i, d in OUT.items(): assert 0 <= d['score']['geometry'] <= 15 and 1 <= len(d['problems']) <= 6 and all(len(p) == 5 for p in d['problems']), i
for s in SHARED: assert set(s['ids']) <= set(ids), set(s['ids']) - set(ids)
import re
for t in set(re.findall(r'Q/shots/[\w.-]+png', json.dumps(OUT))): assert os.path.exists(t.replace('Q/', Q + '/', 1)), t
json.dump(dict(role='geometry', monuments={i: OUT[i] for i in ids}, shared=SHARED, notChecked=NOT), open(Q + '/find/geometry.json', 'w', encoding='utf8'), indent=1, ensure_ascii=False)
print(len(OUT), sum(len(d['problems']) for d in OUT.values()), len(SHARED), sorted(d['score']['geometry'] for d in OUT.values()))
