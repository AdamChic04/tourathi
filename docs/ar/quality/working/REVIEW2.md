# Second independent review (after repair round 2)

Same rules, folders and scoring as Q/REVIEW.md and docs/ar/quality/STANDARD.md. You are still independent: you changed nothing, so judge what you see. Your own first review is in Q/review/<id>.json, the repair notes in Q/fixed2/<id>.json. Some repairers disagree with you with evidence: check who is right and say so plainly, also when it was you.

## Changed for all monuments since your first review
- All 40 generated models rebuilt; new photo lights solved. Fresh measurements and pictures: Q/match2/m.json and Q/match2/m/<id>.jpg (photo | standing parts laid over it).
- monument.frag: rough rows differ in height; finer, lighter joints; calmer plaster; soft rain streaks on natural stone; less contrast between finely cut blocks; dim rooms brighter in the complete building.
- finish.py: no dark strips where one corner was in shade. church.apse(): round-headed windows, their sides no longer inside out, top on broken round walls, tile rows on cone roofs. solids.scroll(): real carved spirals (one duplicate had hidden them). solid(): top on broken walls, extra cut where the broken edge crosses an arch. basilica.py: plaster no surer than the stone behind it.
- Texts, positions and captions merged into assets/ar/catalog.json.

## For each monument
1. Go through every fault you listed as open. Done / not done / you were wrong, each with your own picture or number.
2. Look for NEW faults caused by the repairs: at least one view from the visitor's place, one from the side, one of the place that was changed, one with only measured parts (preview.py --min .9). Holes, black triangles, floating parts, wrong evidence.
3. Fit and colour as before: your eye decides, the numbers support.
4. Read changed texts, English and Arabic.
5. Score again with the same yardstick. A higher score needs a reason you saw; a lower one is allowed.

Write `Q/review2/<id>.json` with the same fields as before plus "faults": [{"what", "state": "done|not done|reviewer was wrong", "evidence"}]. In "open" mark each fault with "where": "computer" (can still be solved here) or "site" (needs a phone, a visit or a source nobody has). The verdict is "approve" only under the rules of STANDARD.md (no open critical or major fault, total at least 70.3 of 74), otherwise "repair first" when a major fault with where = computer remains, or "improved, not approved: <what cannot be done from a computer>".
Never round up to reach the threshold, and do not lower a score to look strict.
Heavy commands: one at a time per reviewer, four reviewers share this computer. The project is READ ONLY for you. Save each file at once.
Final report under 250 words: table id | total/74 before -> now | verdict | worst open fault with where, then shared problems.
