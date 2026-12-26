# Reconstruction evidence

This page covers the first seven monuments in detail. For the other 34, [MONUMENTS.md](MONUMENTS.md) states what is measured, inferred and hypothetical, and links to the research note with every number and its source.

## Great Temple, Petra (`petra-great-temple`)

Main source: Brown University, Joukowsky Institute, Petra Great Temple excavations ([elevations](https://www.brown.edu/Departments/Joukowsky_Institute/Petra/excavations/elevations.html), [architecture](https://www.brown.edu/Departments/Joukowsky_Institute/Petra/temple/great-temple.html), [2003 report](https://www.brown.edu/Departments/Joukowsky_Institute/Petra/excavations/2003-adaj.html), [conclusions](https://www.brown.edu/Departments/Joukowsky_Institute/Petra/excavations/conclusions-excavations.html)). The pages were read from Internet Archive copies.

### Measured (always shown)

| Element | Value used |
|---|---|
| Porch column spacing | 5.03, 7.06 and 5.03 m |
| Column diameter | 1.5 m |
| Floor (stylobate) level | 905.626 m ± 0.05 |
| Stylobate width | 28 m |
| Coloured plaster (attested by finds, drawn as inferred) | Flat red or yellow up to 3.76 m above the base, white ridged plaster above |
| Bare drums that still stand | Up to 2.33 m above the floor. Everything above them, and all plaster, is inferred |

Before 26 December 2026 the whole shaft was wrongly labelled measured.

### Inferred

| Element | Basis |
|---|---|
| Column height, 15 m | "Approximately 15 m" in the publication |
| Attic bases, Nabataean Corinthian capitals | Types attested by finds; exact profiles simplified |
| Two inner columns | Positions follow the porch; diameter published as 1.5 m |
| Inner wall ends (antae) | The west one stands to 3.52 m, the east one to 2.12 m; both are taller in the model |
| Capitals in two blocks with leaves, vines, fruit and scrolls | The published description |
| Side and rear columns, side walls with doors, small theatre inside | The scaled plan of the excavation; heights are estimates |

### Hypothetical (can be hidden with **More**)

| Element | Why it is uncertain |
|---|---|
| Beam, frieze, cornice and gable | No architrave has been found. The excavators call the roof "a serious problem" |
| Total height, 19 m | Published only as a hypothetical minimum |
| Upper side walls, and the foot of the side walls beside the platform | Height unknown; the foot is only there to close the picture |
| Shade of red, painted details | Red or yellow is attested; the shade and ornament are our choice |

Column taper, base height and capital height are not published and were chosen to fit. The side walls belong to a later Nabataean phase than the first temple, so the view shows the enlarged building of about the 1st century AD.

### Timeline shown in the app

Late 1st century BC, first building; 1st to early 2nd century AD, enlarged with walkways and a small theatre; 106 Roman rule; 363 earthquake; 5th century out of use; 1993 excavation begins. All from the Brown University pages above. They differ on one point: the 2003 report gives the first temple two front columns, later widened to four, while the earlier conclusions page places all four in the first phase. The app names the 2003 report for that statement.

**Position.** 30.328467, 35.442287, about 5 m from the point used before. It is used for availability, never for alignment. The façade faces about 6° east of north.

## The Treasury, Petra (`petra-treasury`)

The Treasury survives almost complete, so **nothing is rebuilt**.

| Element | Status |
|---|---|
| Shape | The surviving façade, from a 3D scan |
| Scale | Estimated, not surveyed; about 3% uncertain. The scan is 38.1 m high; the published height is 39.1 m. The scan is slightly bent, so widths and heights were corrected with a photograph, but not the depth |
| Colour | Hypothetical: light red and blue over a photograph of the real stone. The gold was removed. Archaeologists have evidence that Petra's façade tombs were plastered and painted ([World Archaeology](https://www.world-archaeology.com/features/petra-behind-the-monumental-facades/)), but nothing was found on the Treasury's own colours. The colour cannot be switched off by itself |
| Worn figures | Shown as they are today, from a photograph. The earlier repaired figures were removed |
| Parts and figures | Named after common identifications (Isis-Tyche, Castor and Pollux). The figures are badly worn |
| Date | Probably early 1st century AD, reign of Aretas IV |

## The Nymphaeum, Jerash (`jerash-nymphaeum`)

No measured drawing or 3D scan was available to us, so the surviving stones were measured in 48 visitors' photographs. The software works out where each photo was taken and, from that, where the stones are. Generator: `tools/ar/build_jerash_nymphaeum.py`.

### Measured on the surviving building (always shown)

| Element | Basis |
|---|---|
| Curved wall, wings and wall piers | Position and shape from the photographs. The wall is a little less than a half circle |
| Niches | Seven in the recess, alternately square and round, and one on each wing, on two storeys. The count agrees with the published studies |
| Lower and upper beams, column positions | From the surviving blocks. The right end pier is measured up to the top of its capital at 8.04 m, although its leaves are not drawn, and the right upper beam is inferred. Two columns of the lower recess stand full height; the others are partly or wholly restored in the model |
| Basin wall with seven outlets, granite bowl | From the photographs. Seven outlets agrees with the published description |
| Four tall porch columns | From the photographs |

Drawn over four of the photographs, the model lies on the stones. The recognition points, which come from the same photographs, are a median of 0.09 m from the model's surface and within 0.21 m for 9 in 10. This checks the shape, not the overall size.

**Overall size is an estimate.** Photographs give proportions, not metres. The recess radius was set to 5.5 m because that fits most published figures: 22.1 m outline length on OpenStreetMap, 22 m width, columns about 13 m tall, and a porch 10 m in front. The published figures disagree with each other (width 22 or 23.5 m, height 10 or 12 m), so the size could be about 8% off. One tape measurement between the two inner wall piers settles it: the model has 10.8 m between their facing sides. Then change `SCALE` in the generator and scale the points in `landmarks.json` by the same factor.

### Inferred (from published studies or symmetry)

| Element | Basis |
|---|---|
| Green-veined marble below, painted plaster above | Published. The pattern is our choice |
| Half-dome of light volcanic stone | Published. Its foot survives; the curve is assumed to be part of a sphere |
| Broken gables over the upper columns | Published, and some blocks survive |
| Missing columns and the right wing's upper storey | Mirrored from what stands |
| Triangle pattern in the niche heads | Survives in one upper niche; repeating it is an assumption |
| Water from the niches, basin and lion heads | Published. The heads are simplified. The inlets are drawn in all nine lower niches, although the marble round them is gone |

### Hypothetical (can be hidden with **More**)

| Element | Why it is uncertain |
|---|---|
| Porch beam, arch and gable | The study says it is unclear how the porch was contrived |
| Statues | All lost; subjects unknown |
| Red lines, dark marble borders, gilded ribs | The dome was "possibly coloured or gilded"; no colours are recorded |
| Height of the four smaller porch columns, and the roofs of the porch wings | Only broken shafts of two remain; the outer two are placed by symmetry |

**Date.** AD 190/191, from the inscription naming Commodus. **Position.** 32.280562, 35.892214, checked on satellite pictures of different years, which differ by up to 2 m, so good to about 3 m; the façade faces about 116° (east-south-east).

Main source: [Athamneh 2025](https://disszertacio.ppke.hu/id/eprint/605/1/BTK_DD_2025_athamneh.pdf), citing Kraeling 1938, Segal 1997 and Boyer 2022, which were not seen directly. Also [Universes in Universe](https://universes.art/en/art-destinations/jordan/jerash/nymphaeum), [Visit Jordan](https://jerash.visitjordan.com/en/Site/77) and [Ancient Jordan](https://ancientjordan.com/profile/nymphaeum/).

## Temple of Hercules, Amman Citadel (`amman-temple-of-hercules`)

Generator: `tools/ar/build_amman_hercules.py`. The model was measured from 59 freely licensed visitors' photographs located together, and checked against published sizes. No public 3D scan was found.

### Measured

| Element | Basis |
|---|---|
| Four front columns still upright (two complete, two broken) and three pieces behind them | Position and height from the photographs. Median distance from the photographed stone to the model: 4 cm for the front columns, about 10 cm for those behind |
| Stone beam on the two tall columns | From the photographs, 4 cm |
| Platform outline and remaining walls | From the photographs. One corner is a modern restoration |

**Overall size.** Three sources agree on the scale: Butler's column spacing, the scale bar on Russell's drawing and ACOR's column height of 13.5 m. With it, the platform measures 43.1 × 27 m; the published size is 43 × 27 m. The size should be right to roughly 1 to 3%. To check it on site, measure from the left edge of one tall column to the left edge of the other at the same height: the model has 4.71 m.

**Six columns, not four.** Butler and Russell drew four across the front. Kanellopoulos's later study has six, with the four standing columns in the middle, and the platform width fits that. The model follows Kanellopoulos.

### Inferred

| Element | Basis |
|---|---|
| Two missing columns at the ends, and three rows of porch columns | Kanellopoulos's reconstruction |
| Capitals, bases, frieze and cornice | Butler's measured details and fragments found in 1990 to 1993. The leaves are simplified |
| Greek inscription on the front beam | The edition IGLS XXI 2 no. 18, placed after Russell's drawing. Four letters are visible in a photograph; letters restored by the editors are hypothetical, and the gap is left empty |
| Inner room and its half-columns | Kanellopoulos's drawing and the surviving wall end. Its length and height are estimates |
| Front steps between side walls | The restoration plan and the site's information board. The number of steps is calculated |

### Hypothetical (can be hidden with **More**)

| Element | Why it is uncertain |
|---|---|
| Gable | Its slope follows Russell's 1991 drawing, made for the four-column version |
| Roof and porch ceiling | Nothing survives to show their form |
| Door | Size and design unknown |

**Not agreed.** The site's information board shows columns all the way round, which differs from Kanellopoulos. ACOR says there is no conclusive evidence that the temple belonged to Hercules. The colossal statue is not shown, because only parts of a hand and an elbow are known.

**Date.** AD 161 to 166, from the inscription naming Marcus Aurelius, Lucius Verus and the governor Geminius Marcianus. **Position.** 31.953787, 35.935051, worked out from OpenStreetMap way 245144085; the front faces about 75° (east-north-east). Sunlight in dated photographs by three photographers gives 66 to 79°; a fourth, hazy dawn picture gave 37° and was set aside.

Sources: [ACOR 2015](https://acorjordan.org/2015/04/16/amman-great-roman-temple/), [ACOR Newsletter 5, 1991](https://www.acorjordan.org/wp-content/uploads/2017/10/ACOR-Newsletter-No.-5.pdf) and [Butler 1907](https://archive.org/details/in.gov.ignca.17013), pages 38 to 41. Kanellopoulos's 1994 volume, which has the full plan, was not seen.

## Qasr al-Bint, Petra (`petra-qasr-al-bint`)

Generator: `tools/ar/build_petra_qasr_al_bint.py`. The model was measured from 63 freely licensed visitors' photographs located together, then scaled with the published width of 27.90 m. Two 3D scans exist but were not used: one is for non-commercial use only and the other has all rights reserved.

### Measured

| Element | Basis |
|---|---|
| Side walls, wall with the door, arch over the door, corner piers | From the photographs; median distance from the photographed stone to the model is 4 to 5 cm |
| Four column stumps | Position and height from the photographs; within about 10 to 20 cm of the plan on the site's information board |
| Two stretches of frieze and cornice on the east wall | From the photographs, 8 cm. Rosettes and frames are simplified, and the defaced figures are left out |
| Levels of the stairs and platform | From the photographs: 19 steps of about 16 cm |

**Overall size.** With the published width, the porch depth comes out at 9.5 to 9.6 m (9.58 m on the plan) and the top at about 23 m above the ground (published: 23 m).

**Column thickness.** The stone core measures about 1.3 m across and is labelled measured; the stucco round it is inferred. One publication gives 2 m, which may describe the base.

### Inferred

| Element | Basis |
|---|---|
| Upper columns and capitals | The stumps, the height of the pier capitals and the leafy Nabataean style found at the site. The leaves are simplified |
| Rest of the frieze and cornice, and the low wall above | Continued from the stretches that survive |
| Porch ceiling beams | Row of beam holes over the door |
| Steps between the columns, marble covering of the stairs | The levels, the stone core of the stairs (measured) and a few remaining slabs. The number of steps between the columns is calculated |
| Small columns of the side walks | The plan on the information board and published drawings. Their height is an estimate |

### Hypothetical (can be hidden with **More**)

| Element | Why it is uncertain |
|---|---|
| Gable | It fell long ago; its height is a guess |
| Roof | Published drawings disagree: flat, or sloping behind a low wall |
| Door, its frame and the filling under the arch | Nothing remains in place |
| Roofs of the side walks | Assumed |
| Busts in the frieze | Their subjects are not known |
| Height of the hall and of the three-part sanctuary | Only their plan is published, on the information board |

The walls once had moulded and painted plaster. Only parts are known, so they are shown plain.

**Date.** About 25 BC to AD 25, from the information board. The link to Dushara is probable, not proven by an inscription. A fire, probably in the later 3rd century, destroyed the roof; the AD 363 earthquake probably brought down the columns and gable. **Position.** 30.329616, 35.440180, the middle of the front, checked on satellite pictures and good to about 2 m; the front faces about 18° (north-north-east).

Sources: the [information board](https://commons.wikimedia.org/wiki/File:Petra_Qasr_al-Bint_Temple_Complex_2374.jpg), the [Dead Sea Quake catalogue](https://deadseaquake.info/EarthquakeCatalogOfTheDeadSea/Sites/Archaeo/QasrBint.html), which reproduces Rababeh's 2005 section, [Tashman 2023](https://ojs.bibl.u-szeged.hu/index.php/suc/article/download/46050/44541/60358) and [Dehner, SHAJ 14](https://publication.doa.gov.jo/uploads/publications/218/SHAJ-ICHAJ_14-part_1-CMYK-397-413.pdf). The full excavation reports were not seen.

## The Barracks, Umm al-Jimal (`mafraq-umm-al-jimal-barracks`)

Generator: `tools/ar/build_mafraq_umm_al_jimal_barracks.py`. The plan comes from H. C. Butler's survey (published 1913). Heights and positions were measured in 15 freely licensed visitors' photographs, located together with that plan.

### Measured

| Element | Basis |
|---|---|
| Tower up to its last ledge, its boxes' brackets and pale plaster bands | Photographs, 4 cm. Butler gives 4.40 m square |
| Lower parts of the outer walls, the gate and the box above it | Photographs, 4 to 5 cm. The gate is 0.93 m wide |
| Surviving front of the high west block, its openings and balcony slabs | Photographs |
| Walls of the chapel that stand | Read again from a full-size photograph; its long walls run at a slant of 1.2 m over 13.3 m |
| Plan of the rooms and yard | Butler gives 33.5 × 55.5 m; the photographs give 33.75 × 55 m, which the model uses |

**Heights.** Butler's drawings are about 20 to 30% taller than the building in the photographs, and he estimated the tower at about 15 m. The photographs give 13 to 14 m, and the model follows them.

### Inferred

| Element | Basis |
|---|---|
| Full height of the outer walls | Butler: about 3 m above the roofs behind them |
| Rooms around the yard, doors, windows and slab roofs | Butler's plan and sections; roof level from the ledge on the tower |
| Upper floor beside the tower | Two surviving windows |
| Chapel | Butler's plan and section, now also inside: piers, arches, slab roof. His heights were reduced by about a fifth to fit the photographs |
| Boxes on the tower with crosses and archangels' names | Butler's description, brackets and surviving slabs |
| Walls without plaster | The model shows the basalt masonry. Butler found traces of two kinds of plaster, but their colour is not known, so only the inside of the chapel is plastered |

### Hypothetical (can be hidden with **More**)

| Element | Why it is uncertain |
|---|---|
| Low walls at the edges of the inner roofs | Assumed. No evidence for them was found |
| Top of the tower | It is gone, so its height and form are guesses |

**Date and use.** Built as a fort about AD 412. The tower and chapel are usually placed in a 5th to 6th century rebuilding, but Butler thought the tower was as old as the building. Whether the later use was military or a monastery is not settled; the site's own sign says very likely a monastery. The model shows the 6th century. **Today's gate** probably replaced a larger one. **Position.** 32.324927, 36.367874, the middle of the east wall in OpenStreetMap; the front faces about 113° (east-south-east).

Sources: [Butler 1913](https://ummeljimal.org/doc/Butler%201913a%20Ancient%20Architecture.pdf), pages 166–171; de Vries, [tour guide 1990](https://ummeljimal.org/doc/de%20Vries%201990%20UJ%20Tour%20Guide.pdf) and [project report 1981–1992](https://ummeljimal.org/doc/de%20Vries%201992%20Umm%20el-Jimal%20Project%201981-1992.pdf); the [site information board](https://commons.wikimedia.org/wiki/File:Umm_al-Jamal_95.jpg); [World Heritage documents](https://whc.unesco.org/document/208509).

## The West Church, Umm al-Jimal (`mafraq-umm-al-jimal-west-church`)

Generator: `tools/ar/build_mafraq_umm_al_jimal_west_church.py`. The plan and sections come from H. C. Butler's survey (published 1913). Heights and positions were checked in seven photographs, two of them from 1905, located together with that plan. The model is 35.60 m long, as the Northeast Insulae Project gives; the west front stands 0.71 m further west than before.

### Measured (standing today or photographed in 1905)

| Element | Basis |
|---|---|
| South row of four arches on square pillars, the row of supporting stones and the wall with windows above | 31 points in three photographs; the edges now agree within about 3 pixels |
| East end up to its surviving height | Photographs and Butler's section |
| West front with its moulding, door and large arched window | Butler's photograph of 1905. Much of it has fallen since, and the north-west corner was gone in 2025, so that corner is now inferred. Its details are placed to within about 25 cm |
| Foot of the south tower | Photographs of 1905 and Butler's plan. The south aisle wall and most of the tower are inferred |

### Inferred

| Element | Basis |
|---|---|
| North row of arches and the wall above it | Butler's plan: it mirrors the south row |
| Full height of the side walls, doors and windows | Butler's plan and sections |
| Flat roofs of basalt slabs over the side aisles | Butler, and the supporting stones still in place |
| Slope of the main roof | A piece of the gable standing in 1905 |
| Half-dome of the apse, in concrete with volcanic stone | Butler, and a study of its fallen pieces |
| Raised apse with steps and a bench | Butler, as quoted by the Northeast Insulae Project |
| Carved crosses | Butler shows one, on the last arch before the apse, and that one is measured. The others are inferred |

### Hypothetical (can be hidden with **More**)

| Element | Why it is uncertain |
|---|---|
| Tiles and beams of the main roof | No remains were reported in the sources used |
| Upper parts of the towers | They were already broken off in 1905 |
| Arch, wall and roof of the porch | Butler says there was an arch between the towers, but its shape and height are not known |
| Pattern of the mosaic floor | Butler saw a geometric mosaic in bright colours, but did not record its design |
| Altar and low screen | None was reported. They follow the usual form of churches of the time |

**Date.** Debated. De Vries expected a rather late date, because the church stands outside the town wall and is not very well built. Radiocarbon tests on the half-dome gave Late Roman to early Byzantine dates, and their author says that this contradicts the archaeology. The app states both views and gives no century. **Use.** A tomb and a sarcophagus outside the porch may mean that it was a funerary church; de Vries offers this only as a possibility. **Towers and porch.** They are later than the church, so the model shows its second phase. **Colour.** The walls follow the weathered basalt in the photographs. **Size.** The model measures 34.95 × 16.1 m, read from Butler's plan. The Northeast Insulae Project gives 35.60 × 16.30 m. **Position.** 32.328859, 36.367860, worked out from the building's outline in OpenStreetMap and the plan; it could be off by several metres. It is used only to offer the experience nearby, not to place the model. The marked side faces about 203° (south-south-west).

Sources: [Butler 1913](https://ummeljimal.org/doc/Butler%201913a%20Ancient%20Architecture.pdf), pages 186–189; [de Vries, tour guide 1990](https://ummeljimal.org/doc/de%20Vries%201990%20UJ%20Tour%20Guide.pdf), pages 30–31; [Northeast Insulae Project](https://northeastinsulaeproject.org/a06-umm-al-jimal-west-church/), quoting A. Michel 2001; [Al-Bashaireh 2016](https://doi.org/10.1017/RDC.2016.40), abstract only.

## Credits

| Item | Author | Licence |
|---|---|---|
| Great Temple model | Made for TouRathi from published measurements | Project's own |
| Nymphaeum model | Made for TouRathi, measured in visitors' photographs | Project's own |
| 37 photographs behind Nymphaeum recognition | [Full list](NYMPHAEUM_PHOTO_CREDITS.md) | CC BY, CC BY-SA and others as listed |
| Temple of Hercules model | Made for TouRathi, measured in visitors' photographs | Project's own |
| Photographs behind Temple of Hercules recognition | [Full list](HERCULES_PHOTO_CREDITS.md) | CC BY, CC BY-SA and others as listed |
| Qasr al-Bint model | Made for TouRathi, measured in visitors' photographs | Project's own |
| 63 photographs behind Qasr al-Bint recognition | [Full list](QASR_AL_BINT_PHOTO_CREDITS.md) | CC BY and CC BY-SA as listed |
| Barracks model | Made for TouRathi, measured in visitors' photographs and a published plan | Project's own |
| 15 photographs behind the Barracks model | [Full list](BARRACKS_PHOTO_CREDITS.md) | CC BY and CC BY-SA as listed |
| West Church model | Made for TouRathi, measured in photographs and a published plan | Project's own |
| 5 photographs behind the West Church model | [Full list](WEST_CHURCH_PHOTO_CREDITS.md) | CC BY and CC BY-SA as listed |
| [Treasury scan](https://zenodo.org/records/10241208) | ThomasNicodeme Studio design 3D | CC BY 4.0 |
| Treasury photographs behind the texture | Ankur Panchbudhe | CC BY 2.0 |
| 70 photographs behind recognition | [Full list](TREASURY_PHOTO_CREDITS.md) | CC BY, CC BY-SA, CC0 |
| Treasury reference photograph | twiga-swala | CC BY-SA 2.0 |
| [Petra Great Temple 2392](https://commons.wikimedia.org/wiki/File:Petra_Great_Temple_2392.jpg), used for testing only and not shipped | Dosseman | CC BY-SA 4.0 |

The 34 later models were made for TouRathi from published measurements and visitors' photographs. No drawing or scan from those sources is copied into the app. The photographs shown in the simulations are free ones from Wikimedia Commons; the app names the author and licence under each.

An archaeologist should review all 41 monuments before release. The Department of Antiquities or the Petra authority may also require permission.
