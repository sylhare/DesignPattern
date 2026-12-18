pub mod behavioral;
pub mod concurrency;
pub mod creational;
pub mod idiomatic;
pub mod structural;

pub use behavioral::*;
pub use concurrency::*;
pub use creational::*;
pub use idiomatic::*;
pub use structural::*;

#[cfg(test)]
mod tests {
    use super::*;
    use std::sync::{
        atomic::{AtomicUsize, Ordering},
        mpsc, Arc,
    };
    use std::thread;
    use std::time::Duration;

    #[test]
    fn test_creational_factory() {
        let email = NotificationFactory::create(NotificationType::Email);
        let sms = NotificationFactory::create(NotificationType::Sms);
        let push = NotificationFactory::create(NotificationType::Push);

        assert_eq!(email.send("Hello"), "[Email] Sent: Hello");
        assert_eq!(sms.send("Hello"), "[SMS] Sent: Hello");
        assert_eq!(push.send("Hello"), "[Push] Sent: Hello");
    }

    #[test]
    fn test_creational_builder() {
        let req = HttpRequestBuilder::new()
            .url("https://api.example.com/items")
            .method("post")
            .header("Content-Type", "application/json")
            .body("{\"id\":1}")
            .timeout_ms(2500)
            .build()
            .expect("should build successfully");

        assert_eq!(req.url, "https://api.example.com/items");
        assert_eq!(req.method, "POST");
        assert_eq!(req.headers.get("Content-Type").unwrap(), "application/json");
        assert_eq!(req.body, Some("{\"id\":1}".to_string()));
        assert_eq!(req.timeout_ms, 2500);

        let err = HttpRequestBuilder::new().build();
        assert!(err.is_err());
    }

    #[test]
    fn test_creational_singleton() {
        let config1 = AppConfig::instance();
        let config2 = AppConfig::instance();

        config1.set("app_mode", "production");
        assert_eq!(config2.get("app_mode"), Some("production".to_string()));

        config2.clear();
        assert_eq!(config1.get("app_mode"), None);
    }

    #[test]
    fn test_structural_adapter() {
        let legacy = LegacyStripeService;
        let adapter = StripePaymentAdapter::new(legacy);
        let result = adapter.pay(29.99);
        assert_eq!(result, "Charged 2999 cents via LegacyStripeService");
    }

    #[test]
    fn test_structural_decorator() {
        let base = BaseMessageSender;
        let timestamped = TimestampDecorator::new(base);
        let encrypted = EncryptionDecorator::new(timestamped);

        assert_eq!(
            encrypted.send("secret_data"),
            "ENCRYPTED:[[2026-01-01T00:00:00Z] secret_data]"
        );
    }

    #[test]
    fn test_structural_facade() {
        let facade = MediaConverterFacade::new();
        let out = facade.convert("intro.avi", "mp4");
        assert_eq!(
            out,
            "encoded_media[mp4](decoded_frames_from_intro.avi,audio_stream_from_intro.avi)"
        );
    }

    #[test]
    fn test_structural_proxy_deref() {
        let service = ExpensiveService::new("RemoteDatabase");
        let proxy = LoggingProxy::new(service);

        // Access via Deref coercion
        assert_eq!(proxy.execute(), "Executed by RemoteDatabase");
        assert_eq!(proxy.access_count(), 1);

        assert_eq!(proxy.name, "RemoteDatabase");
        assert_eq!(proxy.access_count(), 2);
    }

    #[test]
    fn test_behavioral_strategy() {
        let standard = Box::new(StandardShippingStrategy);
        let express = Box::new(ExpressShippingStrategy);
        let overnight = Box::new(OvernightShippingStrategy);

        let mut calc = ShippingCostCalculator::new(standard);
        assert_eq!(calc.calculate_cost(10.0), 15.0);

        calc.set_strategy(express);
        assert_eq!(calc.calculate_cost(10.0), 30.0);

        calc.set_strategy(overnight);
        assert_eq!(calc.calculate_cost(10.0), 75.0);
    }

    struct MockObserver {
        received_count: AtomicUsize,
    }

    impl Observer for MockObserver {
        fn update(&self, _message: &str) {
            self.received_count.fetch_add(1, Ordering::SeqCst);
        }
    }

    #[test]
    fn test_behavioral_observer() {
        let observable = Observable::new();
        let obs1 = Arc::new(MockObserver {
            received_count: AtomicUsize::new(0),
        });
        let obs2 = Arc::new(MockObserver {
            received_count: AtomicUsize::new(0),
        });

        observable.subscribe(Arc::clone(&obs1) as Arc<dyn Observer>);
        observable.subscribe(Arc::clone(&obs2) as Arc<dyn Observer>);
        assert_eq!(observable.count(), 2);

        observable.notify("ping");
        assert_eq!(obs1.received_count.load(Ordering::SeqCst), 1);
        assert_eq!(obs2.received_count.load(Ordering::SeqCst), 1);
    }

    #[test]
    fn test_behavioral_command() {
        let mut doc = TextDocument::new();
        let mut history = CommandHistory::new();

        let cmd1 = Box::new(AppendTextCommand::new("Hello"));
        let cmd2 = Box::new(AppendTextCommand::new(" World"));

        history.execute(cmd1, &mut doc);
        assert_eq!(doc.text(), "Hello");

        history.execute(cmd2, &mut doc);
        assert_eq!(doc.text(), "Hello World");
        assert_eq!(history.len(), 2);

        assert!(history.undo(&mut doc));
        assert_eq!(doc.text(), "Hello");

        assert!(history.undo(&mut doc));
        assert_eq!(doc.text(), "");

        assert!(!history.undo(&mut doc));
    }

    #[test]
    fn test_behavioral_state() {
        let mut light = TrafficLight::new();
        assert_eq!(light.name(), "RED");

        assert_eq!(light.change(), "GREEN");
        assert_eq!(light.name(), "GREEN");

        assert_eq!(light.change(), "YELLOW");
        assert_eq!(light.name(), "YELLOW");

        assert_eq!(light.change(), "RED");
        assert_eq!(light.name(), "RED");
    }

    #[test]
    fn test_concurrency_worker_pool() {
        let pool = WorkerPool::new(4);
        let counter = Arc::new(AtomicUsize::new(0));
        let (tx, rx) = mpsc::channel();

        for i in 0..8 {
            let counter = Arc::clone(&counter);
            let tx = tx.clone();
            pool.execute(move || {
                counter.fetch_add(1, Ordering::SeqCst);
                thread::sleep(Duration::from_millis(10));
                let _ = tx.send(i);
            });
        }

        drop(tx);

        let mut received = Vec::new();
        while let Ok(val) = rx.recv() {
            received.push(val);
        }

        assert_eq!(received.len(), 8);
        assert_eq!(counter.load(Ordering::SeqCst), 8);
    }
}
