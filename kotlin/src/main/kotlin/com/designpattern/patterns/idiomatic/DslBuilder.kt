package com.designpattern.patterns.idiomatic

@DslMarker
annotation class HtmlDsl

interface Element {
    fun render(builder: StringBuilder, indent: String)
}

class TextElement(val text: String) : Element {
    override fun render(builder: StringBuilder, indent: String) {
        builder.append(indent).append(text).append("\n")
    }
}

@HtmlDsl
abstract class Tag(val name: String) : Element {
    val children = mutableListOf<Element>()
    val attributes = mutableMapOf<String, String>()

    protected fun <T : Element> initTag(tag: T, init: T.() -> Unit): T {
        tag.init()
        children.add(tag)
        return tag
    }

    operator fun String.unaryPlus() {
        children.add(TextElement(this))
    }

    override fun render(builder: StringBuilder, indent: String) {
        builder.append(indent).append("<").append(name)
        for ((attr, value) in attributes) {
            builder.append(" ").append(attr).append("=\"").append(value).append("\"")
        }
        if (children.isEmpty()) {
            builder.append(" />\n")
        } else {
            builder.append(">\n")
            for (child in children) {
                child.render(builder, "$indent  ")
            }
            builder.append(indent).append("</").append(name).append(">\n")
        }
    }

    override fun toString(): String {
        val builder = StringBuilder()
        render(builder, "")
        return builder.toString().trimEnd()
    }
}

class Head : Tag("head") {
    fun title(init: Title.() -> Unit) = initTag(Title(), init)
}

class Title : Tag("title")

abstract class BodyContainer(name: String) : Tag(name) {
    fun h1(init: H1.() -> Unit) = initTag(H1(), init)
    fun p(init: P.() -> Unit) = initTag(P(), init)
    fun div(init: Div.() -> Unit) = initTag(Div(), init)
    fun a(href: String, init: A.() -> Unit) {
        val a = initTag(A(), init)
        a.attributes["href"] = href
    }
}

class Body : BodyContainer("body")
class Div : BodyContainer("div")

class H1 : Tag("h1")
class P : Tag("p")
class A : Tag("a")

class Html : Tag("html") {
    fun head(init: Head.() -> Unit) = initTag(Head(), init)
    fun body(init: Body.() -> Unit) = initTag(Body(), init)
}

fun html(init: Html.() -> Unit): Html {
    val root = Html()
    root.init()
    return root
}
