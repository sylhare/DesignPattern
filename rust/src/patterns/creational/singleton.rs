use std::collections::HashMap;
use std::sync::{OnceLock, RwLock};

pub struct AppConfig {
    settings: RwLock<HashMap<String, String>>,
}

static INSTANCE: OnceLock<AppConfig> = OnceLock::new();

impl AppConfig {
    pub fn instance() -> &'static AppConfig {
        INSTANCE.get_or_init(|| AppConfig {
            settings: RwLock::new(HashMap::new()),
        })
    }

    pub fn get(&self, key: &str) -> Option<String> {
        let lock = self.settings.read().unwrap();
        lock.get(key).cloned()
    }

    pub fn set(&self, key: impl Into<String>, value: impl Into<String>) {
        let mut lock = self.settings.write().unwrap();
        lock.insert(key.into(), value.into());
    }

    pub fn clear(&self) {
        let mut lock = self.settings.write().unwrap();
        lock.clear();
    }
}
