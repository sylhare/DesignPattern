use std::ops::{Deref, DerefMut};

/// An RAII Transaction Guard that automatically records a rollback if dropped without explicit commit.
pub struct TransactionGuard<'a> {
    tx_id: String,
    committed: bool,
    operations: Vec<String>,
    journal: &'a mut Vec<String>,
}

impl<'a> TransactionGuard<'a> {
    pub fn begin(tx_id: impl Into<String>, journal: &'a mut Vec<String>) -> Self {
        let id = tx_id.into();
        journal.push(format!("BEGIN {}", id));
        Self {
            tx_id: id,
            committed: false,
            operations: Vec::new(),
            journal,
        }
    }

    pub fn record(&mut self, op: impl Into<String>) {
        let operation = op.into();
        self.operations.push(operation.clone());
        self.journal
            .push(format!("EXEC {}: {}", self.tx_id, operation));
    }

    pub fn commit(mut self) {
        self.committed = true;
        self.journal.push(format!("COMMIT {}", self.tx_id));
    }

    pub fn is_committed(&self) -> bool {
        self.committed
    }
}

impl<'a> Drop for TransactionGuard<'a> {
    fn drop(&mut self) {
        if !self.committed {
            self.journal.push(format!("ROLLBACK {}", self.tx_id));
        }
    }
}

/// Generic RAII Defer / Scope Guard that runs an arbitrary closure when leaving scope.
pub struct DeferGuard<F: FnOnce()> {
    closure: Option<F>,
}

impl<F: FnOnce()> DeferGuard<F> {
    pub fn new(closure: F) -> Self {
        Self {
            closure: Some(closure),
        }
    }

    pub fn disarm(mut self) {
        self.closure.take();
    }
}

impl<F: FnOnce()> Drop for DeferGuard<F> {
    fn drop(&mut self) {
        if let Some(f) = self.closure.take() {
            f();
        }
    }
}

type ReleaseCallback<'a, T> = Box<dyn FnOnce(&mut T) + 'a>;

/// RAII Resource Guard that wraps data and releases ownership or logs upon drop.
pub struct ResourceGuard<'a, T> {
    resource: T,
    release_log: Option<ReleaseCallback<'a, T>>,
}

impl<'a, T> ResourceGuard<'a, T> {
    pub fn new<F>(resource: T, on_release: F) -> Self
    where
        F: FnOnce(&mut T) + 'a,
    {
        Self {
            resource,
            release_log: Some(Box::new(on_release)),
        }
    }
}

impl<'a, T> Deref for ResourceGuard<'a, T> {
    type Target = T;
    fn deref(&self) -> &Self::Target {
        &self.resource
    }
}

impl<'a, T> DerefMut for ResourceGuard<'a, T> {
    fn deref_mut(&mut self) -> &mut Self::Target {
        &mut self.resource
    }
}

impl<'a, T> Drop for ResourceGuard<'a, T> {
    fn drop(&mut self) {
        if let Some(releaser) = self.release_log.take() {
            releaser(&mut self.resource);
        }
    }
}
