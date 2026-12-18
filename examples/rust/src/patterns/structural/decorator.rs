pub trait MessageSender {
    fn send(&self, message: &str) -> String;
}

pub struct BaseMessageSender;

impl MessageSender for BaseMessageSender {
    fn send(&self, message: &str) -> String {
        message.to_string()
    }
}

pub struct TimestampDecorator<T: MessageSender> {
    inner: T,
}

impl<T: MessageSender> TimestampDecorator<T> {
    pub fn new(inner: T) -> Self {
        Self { inner }
    }
}

impl<T: MessageSender> MessageSender for TimestampDecorator<T> {
    fn send(&self, message: &str) -> String {
        let timestamp = "2026-01-01T00:00:00Z";
        format!("[{}] {}", timestamp, self.inner.send(message))
    }
}

pub struct EncryptionDecorator<T: MessageSender> {
    inner: T,
}

impl<T: MessageSender> EncryptionDecorator<T> {
    pub fn new(inner: T) -> Self {
        Self { inner }
    }
}

impl<T: MessageSender> MessageSender for EncryptionDecorator<T> {
    fn send(&self, message: &str) -> String {
        let raw = self.inner.send(message);
        format!("ENCRYPTED:[{}]", raw)
    }
}
