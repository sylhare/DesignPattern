use std::ops::Deref;
use std::sync::atomic::{AtomicUsize, Ordering};

pub struct ExpensiveService {
    pub name: String,
}

impl ExpensiveService {
    pub fn new(name: impl Into<String>) -> Self {
        Self { name: name.into() }
    }

    pub fn execute(&self) -> String {
        format!("Executed by {}", self.name)
    }
}

pub struct LoggingProxy<T> {
    inner: T,
    access_count: AtomicUsize,
}

impl<T> LoggingProxy<T> {
    pub fn new(inner: T) -> Self {
        Self {
            inner,
            access_count: AtomicUsize::new(0),
        }
    }

    pub fn access_count(&self) -> usize {
        self.access_count.load(Ordering::SeqCst)
    }
}

impl<T> Deref for LoggingProxy<T> {
    type Target = T;

    fn deref(&self) -> &Self::Target {
        self.access_count.fetch_add(1, Ordering::SeqCst);
        &self.inner
    }
}
