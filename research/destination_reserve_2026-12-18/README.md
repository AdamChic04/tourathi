# TouRathi destination reserve

The app now uses 55 supported destinations. The 268 unresolved records are
stored in `unresolved_destinations.json` with their original fields and review
reasons. They are excluded from discovery, maps and new trip planning.

`previous_catalog_outside_review.json` preserves 13 older catalog entries
outside the 323-record review. These are also inactive.

`before_activation/` contains the three original app asset files and their
SHA-256 hashes. No records have been permanently deleted.

From the project root, run `py -3 scripts/activate_tourathi_supported.py --check`
to check the active and reserved counts. Run
`py -3 scripts/activate_tourathi_supported.py --restore-all` to restore the
previous asset state, including its unresolved records. Restoration changes
the active catalog back to its previous state. Review individual locations
before promoting them into the active catalog and location audit.

The earlier verification report describes the 323-record state before this
activation change. Running the older verification builder with `--apply` can
overwrite the active selection.
