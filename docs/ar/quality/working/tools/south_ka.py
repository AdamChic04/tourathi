from south_done import *
i='karak-castle-reception-hall'
fixed(i,[
P('Quoins and nine big wedge stones tagged measured','major','history2',True,'quoins and stone lintels removed; the arches have 17 and 21 small wedge stones, INFERRED, on the bare stone under the plaster'),
P('Plaster tagged measured','major','history2',True,'stone core MEASURED up to the standing height, plaster as a separate shell of 14 mm, INFERRED (HYPOTHETICAL above the standing wall). Hiding inferred parts shows the bare stone'),
P('Niche vaults tagged measured','minor','history2',True,'INFERRED'),
P('Second plan is 15% smaller','minor','history2',False,'told in the evidence text; only a measurement of the court width on site (model 5.70 m) can decide: first on the site list'),
P('Probable fountain not mentioned','minor','history2',True,'in the note, and a low rim 1.24 m wide marks a possible place, HYPOTHETICAL (Brown 2016, p. 552)'),
P('Yellow saw-tooth frames','major','visual',True,'removed'),
P('Plaster hides the uneven masonry','major','visual',False,'the lost plaster is what the model brings back; Brown 2013 (p. 317) says the rough masonry was hidden. Bare patches would be an invention. The stones now appear when inferred parts are hidden'),
P('Door boards too large','minor','visual',True,'planks of .19 m with two iron bands, HYPOTHETICAL; no nail heads'),
P('Court is empty','minor','visual',True,'rim, see above'),
P('Jamb stones float','major','geometry',True,'removed'),
P('Lower wall without skirting','minor','geometry',False,'the excavator found no trace of ornament; no source for a skirting or painted band'),
P('Outside is a closed box','minor','geometry',True,'the outer face carries rubble masonry now'),
P('Arabic word for vaulted','minor','experience',True,'معقودتان in summary and part name'),
P('Lower door sides up to .13 m outside','minor','alignment',False,'to be confirmed with a tape, as the review asks'),
P('Position cannot be checked','minor','alignment',False,'phone position on site needed'),
P('Uncertainty at the origin','minor','tracking',False,'Registration.kt: not my file'),
P('Demo canvas too large, loose file','minor','performance',False,'page.html, write_glb: not my files')],
{'past':'0,1.65,2.6>0,2.2,-3','inside':'0,1.7,-6>0.3,1.9,2'},
{'historical':'16: plastered hall after Brown, evidence levels honest','alignment':'12: core lands on the real walls in the solved photo','tracking':'5.5: unchanged','geometry':'12.5: clean shell and core','visual':'6.5: calm plaster, slightly blotchy','performance':'3: 16,808 triangles, 0.8 MB'},
['which of two published plans is right (measure the court width)','thickness and finish of the plaster','one spot of about 1 m2 over the south doorway is reported as seen from behind; not visible in the pictures'],
{'before_px':'doorways 1 to 10 px, far right side 14 to 17 px','after_px':'unchanged camera; edge measurement of the whole picture 2.5 px','after_m':'0.04 m (simulation_match.py)','how measured':'simulation_match.py and fit_view.py. Not the same today: the narrow doors are walled up or half filled, with small windows (north: both, south: left one). The model opens them, as on the plan; the note says so. The southern steps lie under soil: now worked out, not found'},
{'what differed':'photo 73,51,29, model 96,77,52. The photo is taken from the dark hall against the light: the same wall is 220,199,177 in the sun and 52,38,21 in the shade, so it cannot tell the colour of the stone. Within the shade all stones have the same hue','what was changed':'colour kept (measured in several photos). Stones smaller (rows .22, length .30 m) and joints thinner, closer to the rough wall. Bare patches of old plaster are not copied'})
research(i,'''
- **Plaster and stone are separate now.** Brown (2013, p. 317): the rough masonry was originally hidden behind plaster. The model has a measured stone core and a plaster shell of 14 mm in front of it (inferred; its thickness is not published).
- **Removed:** squared stones at the door edges, stone lintels, nine big wedge stones. No source reports them as visible. The arches carry small wedge stones on the bare core (17 and 21, counts are mine).
- **Niche vaults** are inferred, because their heights come from photographs (about 10 percent).
- **Fountain:** Brown (2016, p. 552) calls one likely. A low rim marks a possible place, hypothetical.
- **For the site visit:** measure the width of the court (model 5.70 m). This decides between the two published plans. Then the lower sides of the wide doorway (model 2.10 m; a second photo suggests about 1.98 m).
''')
texts(i,('The rough walls get their pale plaster back, with vaults and wooden doors.','تستعيد الجدران الخشنة جصّها الفاتح، ومعه الأقبية والأبواب الخشبية.'),
('The wooden doors, the low rim in the court and the top half metre of the walls are guesses, so visitors can hide them.','الأبواب الخشبية والحافة المنخفضة في الساحة وأعلى نصف متر من الجدران افتراضية، لذلك يمكن إخفاؤها.'),('Tall niches',.7))
