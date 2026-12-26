# Third repair round: only what the second independent review left open

P project C:/Users/ahmad/StudioProjects/tourathi, Q = C:/Users/ahmad/AppData/Local/Temp/claude/s/178361782638/scratchpad/qa, S scratchpad = Q/.. . Read Q/FIX.md and Q/FIX2.md first; all their rules hold (what you own, evidence, 110,000 triangles, about 5 MB, one heavy command at a time, look at your own pictures). Differences:
- Your list of work is `open` with "where": "computer" in `Q/review2/<id>.json`. First every critical and major fault, then the minor ones a visitor would notice. Skip a minor fault only when it needs a source you do not have or would risk something that is good now; say why.
- Do not redo what the reviewer praises, and make no changes beyond the list. This is the last round: leave every monument building and correct.
- Before you change something, look at the photo and the model yourself. Reviewer wrong: no change, write what you saw.
- Colours: compare only stone in the same light (all sunny or all shaded). A difference between a sunny and a shaded wall is not a wrong stone colour. The main session solves the light of every photo again at the end.
- finish.py has just been corrected (no more bright patches beside pillars that stand against a wall). Do not touch shared files: solids, church, basilica, finish, shaders, catalog.json, simulation files. Changed texts for monuments without tools/ar/content/<id>.py go to `Q/patch3/<id>.json` (only changed fields).
- Simple version (second level) above 35% of the triangles of the full one: bring it below, if that costs nothing a visitor sees from afar.
- The laptop also works for two reviewers. No Gradle, no Flutter.

Per monument write `Q/fixed3/<id>.json`: {"id", "problems": [{"what","severity","done": true|false,"how or why not"}], "views": {...}, "needsShared": [..], "open": [..]}.
Final message under 200 words: table id | done of total | triangles, MB | what stays open; then shared requests.
