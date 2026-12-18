package com.designpattern.patterns.idiomatic

import io.kotest.matchers.collections.shouldContainExactly
import io.kotest.matchers.shouldBe
import io.kotest.matchers.string.shouldContain
import org.junit.jupiter.api.Test

class IdiomaticTest {

    @Test
    fun `class delegation forwards calls and logs audits`() {
        val baseService = InMemoryDocumentService()
        val audited = AuditedDocumentService(baseService)

        audited.write("doc1", "Hello World")
        audited.read("doc1") shouldBe "Hello World"

        audited.auditLog.shouldContainExactly("WRITE doc1", "READ doc1")
    }

    @Test
    fun `property delegation observable tracks mutations`() {
        val user = UserAccount("alice")
        user.username = "bob"
        user.username = "charlie"

        user.changeLog.shouldContainExactly(
            "username changed from 'alice' to 'bob'",
            "username changed from 'bob' to 'charlie'"
        )
    }

    @Test
    fun `property delegation vetoable validates state changes`() {
        val user = UserAccount("alice")
        user.balance = 100.0
        user.balance shouldBe 100.0

        // Negative balance should be vetoed
        user.balance = -50.0
        user.balance shouldBe 100.0
    }

    @Test
    fun `custom property delegate clamps values within bounds`() {
        val user = UserAccount("alice", initialScore = 50)
        user.score shouldBe 50

        user.score = 150
        user.score shouldBe 100

        user.score = -20
        user.score shouldBe 0
    }

    @Test
    fun `lazy property delegate evaluates on first access`() {
        val user = UserAccount("alice")
        user.profileReport shouldBe "UserReport: username=alice"
    }

    @Test
    fun `type-safe html dsl builds nested document structure`() {
        val page = html {
            head {
                title {
                    +"Design Patterns"
                }
            }
            body {
                h1 {
                    +"Idiomatic Kotlin"
                }
                p {
                    +"DSL Builders provide expressive declarative syntax."
                }
                div {
                    a("https://kotlinlang.org") {
                        +"Kotlin Language"
                    }
                }
            }
        }

        val rendered = page.toString()
        rendered shouldContain "<html>"
        rendered shouldContain "<head>"
        rendered shouldContain "<title>"
        rendered shouldContain "Design Patterns"
        rendered shouldContain "<h1>"
        rendered shouldContain "Idiomatic Kotlin"
        rendered shouldContain "<a href=\"https://kotlinlang.org\">"
        rendered shouldContain "</html>"
    }
}
