package com.designpattern

import io.kotest.matchers.shouldBe
import org.junit.jupiter.api.Test

class SmokeTest {
    @Test
    fun smokeTest() {
        greeting() shouldBe "Design Patterns in Kotlin"
    }
}
