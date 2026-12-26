# Great Temple, Petra: research note

The first evidence table is in `docs/ar/RECONSTRUCTION_EVIDENCE.md`. This note records what changed later.

## Quality phase 2026-12-25

**New main source.** M. S. Joukowsky, "Surprises at the Petra Great Temple: A Retrospective", *Studies in the History and Archaeology of Jordan* 10 (2009), pp. 291-310, [PDF](https://publication.doa.gov.jo/uploads/publications/25/SHAJ_10-291-310.pdf). Fig. 10 (phase IV) and fig. 12 (phase V) are plans with scale bars. Fig. 12 gives 26.1 px per metre; the published spacing of the side columns (3.51 m) comes out at 3.52 m.

| What | Before | Now | Source |
|---|---|---|---|
| Porch | Four free columns, side walls started 5.4 m behind | Four columns between two wall ends in the same line | p. 299: "erected between two massive outer antae"; figs. 10, 12. The wall ends themselves are gone, only marks on the floor blocks are left (Brown, architecture page) |
| Two inner columns | 5.4 m behind the porch columns | 8.80 m, x = +-3.60 m | fig. 12. The published 6.30 to 6.50 m is measured from the back edge of the floor blocks |
| Wall ends 2.12 m (east) and 3.52 m (west) high | Drawn at the outer walls | They are the inner wall ends, x = +-8.75, front at z = -7.74 | elevations page: Pierre 907.746, Patricia 909.146; fig. 12 |
| Front column shafts "measured" to 13.25 m | wrong | Measured to 2.33 m, inferred above. Plaster is inferred | elevations page: re-erected drums 907.956 +- 0.10, floor 905.626 |
| Side and back walls | plain slabs without a back | 42.5 m long, doors 2.10 m wide, standing parts in bare stone | p. 298 and fig. 10; standing heights 909.016 (west), 910.066 (east), 6 m in the south-west |
| Interior | missing | 7 columns and a heart-shaped corner on each side (3.51 m apart), 4 at the back (3.27 m apart), later walls between them, small theatre | pp. 296-303, figs. 7, 12 |
| Theatre | missing | orchestra 6.43 m, wall 1.5 m, walk 1.5 m wide of white and purple slabs, seats about 0.40 x 0.58 m. Four rows measured, five hypothetical up to the platform at 910.486 | elevations page, p. 301 |
| Wall painting | missing | Panels in the published Munsell colours 10R 3/6, 10YR 7/8, 5G 6/1, 2.5YR 5/4 with blue cornices. Colours found in the west and south-west corridors; the order of the panels is hypothetical | architecture page |
| Side columns | missing | lower third in turn red and yellow, white ridged plaster above | p. 297 |
| Gable and roof | only over the porch | over the whole building, all hypothetical | p. 299: at least 19 m high, roof shape unknown |

Inferred: columns up to 15 m, capitals (lower drum with acanthus, upper drum with stems, vines, fruit and corner scrolls: architecture page), walls up to 6 m. Hypothetical: everything above, doors' height, steps, painting pattern, ceiling. The projected 33.2 m for the outermost seats is wider than the 17 m between the columns, so the upper rows are shown only as far as the platform.

**Check with a photograph not used for modelling.** [Great Temple Petra from the south, Jordan1371](https://commons.wikimedia.org/wiki/File:Great_Temple_Petra_from_the_south_Jordan1371.jpg) was solved from the front and inner columns only (median 1.9 px). The four back columns, both corner columns and the east wall then fall 10 to 16 px (0.3 to 0.4 m) beside the real ones, all to the same side, with the right distances between them. The back columns stand about 7 m high there (+-0.4 m).

**Position.** 30.328467, 35.442287 is now the model origin, the middle of the four front columns (Esri World Imagery, about +-1 m).

**Not shown.** Stairs and vaulted rooms under the seats, the later stage, the walkways outside the walls.

## Camera of the simulation solved again, 2026-12-26

The old camera was solved on the four front columns. They stand in one line, so the place of the camera to the side was loose: the front row fitted, but the inner columns and wall ends lay 6 to 9 px and the back column 24 px too far to the right.

Solved again from the front columns, inner columns, inner wall ends, the start and the door of the east wall, the start of the west wall, the third side column in the east and the westernmost back column. Camera 10.29, -5.20, 36.91 m, yaw 0.32593, pitch 0.10346, roll 0.01953, focal length 924.44 px at 1280 px width (26 mm from the photo data; left free it comes out at 917). Sideways errors: front columns up to 1.6 px, inner columns, wall ends and door up to 1.1, side column 1.8, back column 0.9, start of the east wall 4.6 (0.2 m; the stones there are worn). Height of the camera +-0.3 m.

| Part | Was | Now | Source |
|---|---|---|---|
| Two inner columns | 2.6 m, no source | 3.05 m | photo, +-0.15 m |
| First front stump | 2.33 m | 2.48 m | photo; the published 2.33 m is the average of the four, the other three agree within 0.07 m |
| East wall, front to z -12.3 | 1.0 m | 4.9 to 5.38 m | photo, +-0.3 m; the published 4.44 m is one point in the corridor |
| East wall at the door, z -12.9 to -15.1 | stone above the door | open, nothing stands | photo |
| East wall, z -15.1 to -19.8 | 1.0 m | 5.06 to 5.36 m | photo; hidden behind a column further back |
| West wall, front to z -11.9 | 1.0 m | 3.39 m | published level 909.016, now used up to the front; the photo gives 3.2 m |
| Third side column in the east | 0.75 m | 5.03 m | photo, +-0.3 m |
| Later wall beside it, z -18.1 to -21.2 | 1.0 m | 4.1 m | photo |
| Westernmost back column | 7.0 m | 8.45 m | published greatest height; this photo gives 8.6 m, the one from the south about 7 m for the row |

## Second quality round 2026-12-26

| What | Before | Now | Why and source |
|---|---|---|---|
| Gilded knobs on the frieze | drawn as a guess | removed | no source |
| Foot of the outer walls beside the porch platform | ended in the air at floor level | bare stone down to the forecourt, from the front to z -8, then rising in three steps to floor level at z -17.6 | the ground lies about 1.6 m lower at the front; how it rises is not known; hypothetical |
| Scrolls of the capitals | stood off the bell | set closer to the bell, on larger stalks | architecture page of Brown University (capitals with corner scrolls); the exact form is inferred |
| Source of the position | OpenStreetMap way 115512705 | the four column stumps on Esri World Imagery, about 1 m | that outline is the forecourt and ends about 7 m north of the columns. The point itself is unchanged |
| Four links to brown.edu | lead to a server that did not open | copies in the Internet Archive, opened 2026-12-26 | |

**Match.** `simulation_match` reports a shift of 1.28 m for this photograph. It is false: edges of buried parts are paired with rubble. The solved camera puts the stumps within 1 to 2 pixels.
