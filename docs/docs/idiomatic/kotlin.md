---
id: kotlin
title: Kotlin Idiomatic Patterns
sidebar_label: Kotlin
description: "Language-level patterns in Kotlin: Class and Property Delegation and Type-Safe DSL Builders."
---

# Kotlin Idiomatic Patterns

Kotlin is designed to eliminate common Java boilerplate while enforcing expressive, type-safe constructs.
Two of Kotlin's defining language features are native **Delegation** (for both classes and properties) and **Type-Safe
DSL Builders** (enabled by function literals with receiver and `@DslMarker`).


## 1. Class & Property Delegation

### Intent & Problem
In traditional OOP languages,
implementing the Decorator or Proxy patterns requires forwarding every method call on an interface to the underlying
wrapped object. In large interfaces, this produces repetitive delegation code. Managing state observers,
lazy initialization, and field validation also clutters class bodies with repetitive getter/setter logic.

Kotlin introduces the `by` keyword to support first-class **Class Delegation** and **Property Delegation**.

### Class Delegation Implementation

> Source: [`examples/kotlin/src/main/kotlin/com/designpattern/patterns/idiomatic/Delegation.kt`][1]

```kotlin
interface DocumentService {
    fun read(id: String): String
    fun write(id: String, content: String)
}

// `by delegate` forwards all non-overridden interface methods automatically
class AuditedDocumentService(
    private val delegate: DocumentService
) : DocumentService by delegate {
    val auditLog = mutableListOf<String>()

    override fun write(id: String, content: String) {
        auditLog.add("WRITE $id")
        delegate.write(id, content)
    }
    // ... override read() if needed; all other methods forward automatically
}
```

### Property Delegation Implementation

```kotlin
class ClampedInt(private val min: Int, private val max: Int, initial: Int) : ReadWriteProperty<Any?, Int> {
    private var value = initial.coerceIn(min, max)
    override fun getValue(thisRef: Any?, property: KProperty<*>) = value
    override fun setValue(thisRef: Any?, property: KProperty<*>, newValue: Int) {
        value = newValue.coerceIn(min, max)
    }
}

class UserAccount(initialUsername: String, initialScore: Int = 0) {
    val changeLog = mutableListOf<String>()
    var username: String by Delegates.observable(initialUsername) { prop, old, new ->
        changeLog.add("${prop.name}: '$old' -> '$new'")
    }
    var balance: Double by Delegates.vetoable(0.0) { _, _, new -> new >= 0.0 }
    val profileReport: String by lazy { "UserReport: username=$username" }
    var score: Int by ClampedInt(min = 0, max = 100, initial = initialScore)
}
```

### Comparison to GoF Patterns
- **GoF Decorator / Proxy Pattern**: In Java, decorating an interface with 15 methods requires 15 forwarding methods. In Kotlin, `class MyDecorator(inner: Service) : Service by inner` delegates all 15 methods in a single line, allowing developers to override only the targeted operations.
- **GoF Observer Pattern**: `Delegates.observable` eliminates the need to maintain observer registration lists, notify loops, and event payload classes for simple property monitoring.

### When to Use & When NOT to Use

#### When to Use
- Implementing Decorator, Proxy, or Adapter patterns without writing repetitive forwarding boilerplate.
- Enforcing cross-cutting property semantics (e.g. lazy evaluation, change notifications, bounds clamping, vetoable mutations).

#### When NOT to Use
- Trivial classes where no decoration or delegation exists and simple private fields suffice.


## 2. Type-Safe DSL Builders

### Intent & Problem
Constructing complex, hierarchical structures (e.g., HTML, SQL queries, UI hierarchies,
build scripts) with classic Builder classes requires verbose method chaining (`builder.startTag("div").addChild(...)`)
that fails to visually mirror the nested hierarchy and lacks compile-time scope isolation.

Kotlin's **Type-Safe Builders** combine **function literals with receiver** (`T.() -> Unit`) and the `@DslMarker`
annotation to provide declarative syntax with compile-time nesting safety.

### Implementation

> Source: [`examples/kotlin/src/main/kotlin/com/designpattern/patterns/idiomatic/DslBuilder.kt`][2]

```kotlin
@DslMarker
annotation class HtmlDsl

interface Element { fun render(builder: StringBuilder, indent: String) }

@HtmlDsl
abstract class Tag(val name: String) : Element {
    val children = mutableListOf<Element>()
    val attributes = mutableMapOf<String, String>()

    protected fun <T : Element> initTag(tag: T, init: T.() -> Unit): T {
        tag.init()
        children.add(tag)
        return tag
    }

    operator fun String.unaryPlus() { children.add(TextElement(this)) }
    // ... render() serializes tag, attributes, and nested children
}

abstract class BodyContainer(name: String) : Tag(name) {
    fun h1(init: H1.() -> Unit) = initTag(H1(), init)
    fun p(init: P.() -> Unit) = initTag(P(), init)
    fun div(init: Div.() -> Unit) = initTag(Div(), init)
}

class Body : BodyContainer("body")
class Html : Tag("html") { fun body(init: Body.() -> Unit) = initTag(Body(), init) }

fun html(init: Html.() -> Unit): Html = Html().apply(init)
```

### Declarative Usage

```kotlin
val page = html {
    body {
        h1 { +"Idiomatic Kotlin" }
        p { +"Type-safe DSLs provide clear hierarchical syntax." }
        div {
            a("https://kotlinlang.org") { +"Kotlin Lang" }
        }
    }
}
```

### Why Kotlin Provides This Idiom
Lambdas with receiver give code blocks direct access to member functions of a target object without explicit prefixes
(`it.` or `this.`). The `@DslMarker` annotation prevents cross-scope method leaks (e.g.
calling an outer tag's helper inside an inner tag without an explicit label).

### Comparison to GoF Patterns
- **GoF Builder Pattern**: Classic Builder builds a single flat product. A Kotlin Type-Safe DSL dynamically builds nested, tree-structured composite objects with native language syntax that looks like a declarative markup language while remaining strictly type-checked by the compiler.

### When to Use & When NOT to Use

#### When to Use
- Declarative configuration trees, nested HTML/XML builders, UI layouts, and test assertion DSLs.
- Multi-level hierarchical object graphs where nesting visually conveys ownership and parent-child relationships.

#### When NOT to Use
- Flat object construction where standard Kotlin data classes with default and named arguments are simpler and carry zero syntactic overhead.


## Further Reading & References

- **Kotlin Documentation**: [Delegation][3] and [Delegated Properties][4].
- **Kotlin Documentation**: [Type-Safe Builders][5].

[1]: https://github.com/sylhare/DesignPattern/blob/master/examples/kotlin/src/main/kotlin/com/designpattern/patterns/idiomatic/Delegation.kt
[2]: https://github.com/sylhare/DesignPattern/blob/master/examples/kotlin/src/main/kotlin/com/designpattern/patterns/idiomatic/DslBuilder.kt
[3]: https://kotlinlang.org/docs/delegation.html
[4]: https://kotlinlang.org/docs/delegated-properties.html
[5]: https://kotlinlang.org/docs/type-safe-builders.html
