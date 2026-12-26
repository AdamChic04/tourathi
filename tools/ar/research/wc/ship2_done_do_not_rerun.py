from pathlib import Path
P=Path('C:/Users/ahmad/StudioProjects/tourathi')
def ed(p,*prs):
    f=Path(p) if ':' in p else P/p; s=f.read_text(encoding='utf8')
    for a,b in prs: assert s.count(a)==1,(p,a[:80],s.count(a)); s=s.replace(a,b)
    f.write_text(s,encoding='utf8',newline='\n')
ed('docs/ar/README.md',('Six monuments ship','Seven monuments ship'),
 ('Automatic recognition was tried and was not reliable enough |\n','Automatic recognition was tried and was not reliable enough |\n| The West Church, Umm al-Jimal | The missing half of the church, its walls, roofs, half-dome, floor, towers and porch around the row of four arches that still stands | The visitor marks three pillars, the south-east corner and a stone ledge. There were too few free photographs for automatic recognition |\n'),
 ('[Qasr al-Bint](demo/ar-demo-qasr-al-bint.html) and the [Barracks](demo/ar-demo-umm-al-jimal.html)','[Qasr al-Bint](demo/ar-demo-qasr-al-bint.html), the [Barracks](demo/ar-demo-umm-al-jimal.html) and the [West Church](demo/ar-demo-umm-al-jimal-church.html)'),
 ('[Qasr al-Bint](QASR_AL_BINT_PHOTO_CREDITS.md) and the [Barracks](BARRACKS_PHOTO_CREDITS.md)','[Qasr al-Bint](QASR_AL_BINT_PHOTO_CREDITS.md), the [Barracks](BARRACKS_PHOTO_CREDITS.md) and the [West Church](WEST_CHURCH_PHOTO_CREDITS.md)'))
ed('docs/ar/ARCHITECTURE.md',('one of its answers was 5 m off.\n','''one of its answers was 5 m off.

The West Church is marked on wall edges in the same way. Rubble hides the feet of its pillars, so the level mark is the ledge at the top of the middle pillar instead of the ground: `calibration.level` holds the wording for the visitor, and the `y` of the level landmark is the height of that ledge, 1.90 m above the floor. Without `calibration.level` the app asks for the ground, as before.
'''))
ed('docs/ar/AUDIT.md',('best at 30 to 50 m, from the east. |','best at 30 to 50 m, from the east. The West Church: 10 to 35 m, best at 15 to 25 m, from the south. |'),
 ('others, such as the Great Temple and the Barracks, after a scan.','others, such as the Great Temple, the Barracks and the West Church, after a scan.'),
 ('starting with the West Church at Umm al-Jimal or the Octagonal Church at Umm Qais','starting with the Octagonal Church at Umm Qais'))
ed('docs/ar/TEST_REPORT.md',('99 of 99 pass, 18 of them','100 of 100 pass, 19 of them'),('35 of 35 pass','37 of 37 pass'),('for all six monuments','for all seven monuments'),('the other five monuments','the other six monuments'),
 ('| 60 m | 0.80 to 0.84 m | 0.60 m |\n','''| 60 m | 0.80 to 0.84 m | 0.60 m |

### The West Church against the photographed stone

Seven photographs were located together with the plan published in 1913: five recent ones and the two that Butler took in 1905. Over 59 recognisable points, such as arch crowns, ledges, window sills and corners, the median distance to the model is 11 cm, and nine in ten are within 25 cm. The points come from the same photographs, so this checks the shape, not the overall size. Two outside checks on the size: the model is 1 to 2% smaller than the published length and width (35.60 × 16.30 m), and a recent photograph's own GPS put it 146 m away, where the calculation gave 157 m.

### West Church recognition: tested, not used

Of the 21 possible pairs of photographs, only one pair shared enough detail to be matched. That is far too little to learn the building from, so the app always asks for marking here. A scan on site would change that.

### Simulated marking at the West Church, 0.2° aiming error, 80 runs each

Nine runs in ten were within these limits. The range covers different directions.

| Distance | One spot | Two spots |
|---|---|---|
| 15 m | 0.27 to 0.28 m | 0.15 to 0.18 m |
| 25 m | 0.72 to 0.73 m | 0.36 to 0.40 m |
| 35 m | 1.38 to 1.84 m | 0.75 to 0.78 m |

At 35 m no run earned the "good" rating, so the app asks for a second spot there.
'''),
 ('which is hidden from some places.\n','''which is hidden from some places.

At the West Church, stand on the south side, 15 to 25 m from the arches, and stay off the rubble and out from under the arches. From the left edge of the first free-standing pillar to the left edge of the third, the model has 11.71 m; site staff can check it. Also check that the ledge used for the level mark is easy to find, and that the fallen stones leave a safe place to stand.
'''))
ed('docs/ar/RECONSTRUCTION_EVIDENCE.md',('\n## Credits\n','''
## The West Church, Umm al-Jimal (`mafraq-umm-al-jimal-west-church`)

Generator: `tools/ar/build_mafraq_umm_al_jimal_west_church.py`. The plan and sections come from H. C. Butler's survey (published 1913). Heights and positions were checked in seven photographs, two of them from 1905, located together with that plan.

### Measured (standing today or photographed in 1905)

| Element | Basis |
|---|---|
| South row of four arches on square pillars, the row of supporting stones and the wall with windows above | Photographs, about 11 cm |
| East end up to its surviving height | Photographs and Butler's section |
| West front with its moulding, door and large arched window | Butler's photograph of 1905. Much of it has fallen since. Its details are placed to within about 25 cm |
| Lower parts of the two towers and of the south wall | Photographs of 1905 and Butler's plan |

### Inferred

| Element | Basis |
|---|---|
| North row of arches and the wall above it | Butler's plan: it mirrors the south row |
| Full height of the side walls, doors and windows | Butler's plan and sections |
| Flat roofs of basalt slabs over the side aisles | Butler, and the supporting stones still in place |
| Slope of the main roof | A piece of the gable standing in 1905 |
| Half-dome of the apse, in concrete with volcanic stone | Butler, and a study of its fallen pieces |
| Raised apse with steps and a bench | Butler, as quoted by the Northeast Insulae Project |
| Carved crosses | They exist, but their design is simplified |

### Hypothetical (can be hidden with **More**)

| Element | Why it is uncertain |
|---|---|
| Tiles and beams of the main roof | No remains were reported in the sources used |
| Upper parts of the towers | They were already broken off in 1905 |
| Arch, wall and roof of the porch | Butler says there was an arch between the towers, but its shape and height are not known |
| Pattern of the mosaic floor | Butler saw a geometric mosaic in bright colours, but did not record its design |

**Date.** Debated. De Vries expected a rather late date, because the church stands outside the town wall and is not very well built. Radiocarbon tests on the half-dome gave Late Roman to early Byzantine dates, and their author says that this contradicts the archaeology. The app states both views and gives no century. **Use.** A tomb and a sarcophagus outside the porch may mean that it was a funerary church; de Vries offers this only as a possibility. **Towers and porch.** They are later than the church, so the model shows its second phase. **Colour.** The walls follow the weathered basalt in the photographs. **Size.** The model measures 34.95 × 16.1 m, read from Butler's plan. The Northeast Insulae Project gives 35.60 × 16.30 m. **Position.** 32.328859, 36.367860, worked out from the building's outline in OpenStreetMap and the plan; it could be off by several metres. It is used only to offer the experience nearby, not to place the model. The marked side faces about 203° (south-south-west).

Sources: [Butler 1913](https://ummeljimal.org/doc/Butler%201913a%20Ancient%20Architecture.pdf), pages 186–189; [de Vries, tour guide 1990](https://ummeljimal.org/doc/de%20Vries%201990%20UJ%20Tour%20Guide.pdf), pages 30–31; [Northeast Insulae Project](https://northeastinsulaeproject.org/a06-umm-al-jimal-west-church/), quoting A. Michel 2001; [Al-Bashaireh 2016](https://doi.org/10.1017/RDC.2016.40), abstract only.

## Credits
'''),
 ('| [Treasury scan]','| West Church model | Made for TouRathi, measured in photographs and a published plan | Project\'s own |\n| 5 photographs behind the West Church model | [Full list](WEST_CHURCH_PHOTO_CREDITS.md) | CC BY and CC BY-SA as listed |\n| [Treasury scan]'),
 ('review all six monuments','review all seven monuments'))
ed('tools/ar/build_sites.py',('Qasr al-Bint in Petra and the Barracks of Umm al-Jimal are on the list','Qasr al-Bint in Petra, and the Barracks and the West Church of Umm al-Jimal are on the list'),('Apart from those four','Apart from those five'))
M='C:/Users/ahmad/.claude/projects/C--Users-ahmad-StudioProjects-tourathi/memory/'
ed(M+'tourathi-ar-status.md',('Six monuments are built','Seven monuments are built'),('Qasr al-Bint (Petra) and the Barracks (Umm al-Jimal).','Qasr al-Bint (Petra), the Barracks and the West Church (both Umm al-Jimal).'),('the Barracks uses marking only, because recognition tested badly.','the Barracks and the West Church use marking only, because recognition tested badly or free photos were too few.'))
ed(M+'MEMORY.md',('6 monuments','7 monuments'))
