package com.designpattern.patterns.idiomatic

import kotlin.properties.Delegates
import kotlin.properties.ReadWriteProperty
import kotlin.reflect.KProperty

// --- Class Delegation (First-class Decorator / Delegation pattern) ---

interface DocumentService {
    fun read(id: String): String
    fun write(id: String, content: String)
}

class InMemoryDocumentService : DocumentService {
    private val storage = mutableMapOf<String, String>()

    override fun read(id: String): String = storage[id] ?: ""

    override fun write(id: String, content: String) {
        storage[id] = content
    }
}

/**
 * Class delegation using the `by` keyword.
 * Decorates write and read operations with access logging without boilerplate forwarding methods.
 */
class AuditedDocumentService(
    private val delegate: DocumentService
) : DocumentService by delegate {
    val auditLog = mutableListOf<String>()

    override fun read(id: String): String {
        auditLog.add("READ $id")
        return delegate.read(id)
    }

    override fun write(id: String, content: String) {
        auditLog.add("WRITE $id")
        delegate.write(id, content)
    }
}

// --- Custom Property Delegate ---

class ClampedInt(private val min: Int, private val max: Int, initialValue: Int) : ReadWriteProperty<Any?, Int> {
    private var currentValue: Int = initialValue.coerceIn(min, max)

    override fun getValue(thisRef: Any?, property: KProperty<*>): Int = currentValue

    override fun setValue(thisRef: Any?, property: KProperty<*>, value: Int) {
        currentValue = value.coerceIn(min, max)
    }
}

// --- Property Delegation using standard delegates and observable ---

class UserAccount(initialUsername: String, initialScore: Int = 0) {
    val changeLog = mutableListOf<String>()

    // Observable property delegate: logs old and new values upon modification
    var username: String by Delegates.observable(initialUsername) { prop, old, new ->
        changeLog.add("${prop.name} changed from '$old' to '$new'")
    }

    // Vetoable property delegate: rejects negative or excessive values
    var balance: Double by Delegates.vetoable(0.0) { _, _, new ->
        new >= 0.0
    }

    // Lazy property delegate
    val profileReport: String by lazy {
        "UserReport: username=$username"
    }

    // Custom clamped property delegate
    var score: Int by ClampedInt(min = 0, max = 100, initialValue = initialScore)
}
