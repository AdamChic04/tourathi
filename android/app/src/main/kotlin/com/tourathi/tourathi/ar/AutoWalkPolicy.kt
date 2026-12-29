package com.tourathi.tourathi.ar

/** Consumer AR must never show an unverified or stale world pose. */
internal object AutoWalkPolicy {
    fun canShow(tracking: Boolean, hasPose: Boolean, confirmed: Boolean,
                anchorsHealthy: Boolean, noDoubt: Boolean, hasReference: Boolean): Boolean =
        tracking && hasPose && confirmed && anchorsHealthy && noDoubt && hasReference
}
