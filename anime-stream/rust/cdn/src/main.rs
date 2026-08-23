//! Edge CDN cache: a tiny in-memory, time-to-live key/value store used by
//! the anime streaming platform's edge nodes to front catalog and asset
//! metadata. Entries expire automatically based on wall-clock time.

use std::collections::HashMap;
use std::time::{Duration, Instant};

struct Entry {
    value: String,
    expires_at: Instant,
}

/// Cache implements a TTL key/value store without external dependencies.
pub struct Cache {
    store: HashMap<String, Entry>,
    default_ttl: Duration,
}

impl Cache {
    pub fn new(default_ttl: Duration) -> Self {
        Cache {
            store: HashMap::new(),
            default_ttl,
        }
    }

    /// Inserts a value with the default TTL.
    pub fn put(&mut self, key: &str, value: &str) {
        self.put_with_ttl(key, value, self.default_ttl);
    }

    /// Inserts a value with a custom TTL.
    pub fn put_with_ttl(&mut self, key: &str, value: &str, ttl: Duration) {
        self.store.insert(
            key.to_string(),
            Entry {
                value: value.to_string(),
                expires_at: Instant::now() + ttl,
            },
        );
    }

    /// Returns the value for a key if present and not expired.
    pub fn get(&mut self, key: &str) -> Option<String> {
        if let Some(entry) = self.store.get(key) {
            if entry.expires_at > Instant::now() {
                return Some(entry.value.clone());
            }
            self.store.remove(key);
        }
        None
    }

    /// Number of live (non-expired) entries.
    pub fn len(&mut self) -> usize {
        self.evict_expired();
        self.store.len()
    }

    pub fn is_empty(&mut self) -> bool {
        self.len() == 0
    }

    fn evict_expired(&mut self) {
        let now = Instant::now();
        self.store.retain(|_, e| e.expires_at > now);
    }
}

fn main() {
    let mut cache = Cache::new(Duration::from_secs(30));
    cache.put("catalog:a1", "{\"title\":\"Hoshikaze Chronicles\"}");
    cache.put_with_ttl("asset:banner", "home.png", Duration::from_secs(10));

    match cache.get("catalog:a1") {
        Some(v) => println!("cache hit: {}", v),
        None => println!("cache miss"),
    }

    println!("live entries: {}", cache.len());
}
