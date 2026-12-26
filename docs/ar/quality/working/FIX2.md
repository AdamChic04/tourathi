# Second repair round, after the independent review

Read Q/FIX.md first: what you own, what you must not touch, evidence rules, triangle and file budget all still hold (P project, S scratchpad, Q = S/qa). Only these things differ:
- Your list of work is `Q/review/<id>.json`: `open`, `notConfirmed`, `fit`, `colour`. Repair every critical and major fault, and every minor one that can be done from evidence at hand in reasonable time. A fault that needs a tape, a phone, a visit or a source nobody can open stays open: say so.
- Check a finding before you act on it: look at the photo and the model yourself. If the reviewer is wrong, do not change the model; write what you saw. Never bend a published measurement to please one photo, and never relabel evidence just to get a better score.
- When a carved form cannot be made convincingly, show the worn block that is really there rather than a toy.
- Content for monuments without tools/ar/content/<id>.py goes to `Q/patch2/<id>.json` (only fields that change). Never run catalogue.py without --check.
- Shared code stays with the main session. Name what you need with exact function and value. New: palette `"masonry": {..., "narrow": true}` draws joints also on curved walls built from narrow pieces; use it only for walls, never for column shafts.
- When hidden guesses leave a hollow (open top or end of a standing wall or stump), close it with a MEASURED face where the real thing is solid.
- Fit and colour: `python -X utf8 tools/ar/simulation_match.py Q/match/fix_<id>.json --poses S/sm/poses --pictures Q/match/fix <id>` (never --light) and `Q/tools/fit_view.py Q/match/fix <id>`. Stone colour: `stones[].better` is a suggestion, not a command; go at most two thirds of the way.
- If a standing part moves by more than 3 cm, check `python -X utf8 tools/ar/check_parts.py <id>` and that marks still lie on it.
- Run at most one heavy command at a time. Render before and after, and look at the pictures.

Write `Q/fixed2/<id>.json` when a monument is done: {"id", "problems": [{"what","severity","done": true|false,"how or why not"}], "views": {"past": "ex,ey,ez>tx,ty,tz", "detail": "..."}, "needsShared": [..], "open": [..]}.
Final message under 200 words: table id | done of total | what stays open, then shared requests.
