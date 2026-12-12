pub trait Notification: Send + Sync {
    fn send(&self, message: &str) -> String;
}

pub struct EmailNotification;
impl Notification for EmailNotification {
    fn send(&self, message: &str) -> String {
        format!("[Email] Sent: {}", message)
    }
}

pub struct SmsNotification;
impl Notification for SmsNotification {
    fn send(&self, message: &str) -> String {
        format!("[SMS] Sent: {}", message)
    }
}

pub struct PushNotification;
impl Notification for PushNotification {
    fn send(&self, message: &str) -> String {
        format!("[Push] Sent: {}", message)
    }
}

pub enum NotificationType {
    Email,
    Sms,
    Push,
}

pub struct NotificationFactory;

impl NotificationFactory {
    pub fn create(kind: NotificationType) -> Box<dyn Notification> {
        match kind {
            NotificationType::Email => Box::new(EmailNotification),
            NotificationType::Sms => Box::new(SmsNotification),
            NotificationType::Push => Box::new(PushNotification),
        }
    }
}
