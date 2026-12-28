package com.tourathi.tourathi.ar

import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

class AutoWalkPolicyTest {
    @Test fun everyConditionRequiredBeforeDrawing() {
        assertTrue(AutoWalkPolicy.canShow(true, true, true, true, true, true))
        for (i in 0..5) {
            val v = BooleanArray(6) { it != i }
            assertFalse("condition $i failed", AutoWalkPolicy.canShow(v[0], v[1], v[2], v[3], v[4], v[5]))
        }
    }
}
