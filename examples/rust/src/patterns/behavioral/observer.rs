use std::sync::{Arc, Mutex};

pub trait Observer: Send + Sync {
    fn update(&self, event: &str);
}

#[derive(Default)]
pub struct Observable {
    observers: Mutex<Vec<Arc<dyn Observer>>>,
}

impl Observable {
    pub fn new() -> Self {
        Self {
            observers: Mutex::new(Vec::new()),
        }
    }

    pub fn subscribe(&self, observer: Arc<dyn Observer>) {
        let mut observers = self.observers.lock().unwrap();
        observers.push(observer);
    }

    pub fn notify(&self, event: &str) {
        let observers = self.observers.lock().unwrap();
        for observer in observers.iter() {
            observer.update(event);
        }
    }

    pub fn count(&self) -> usize {
        let observers = self.observers.lock().unwrap();
        observers.len()
    }
}
