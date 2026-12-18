use std::collections::{HashMap, HashSet};
use std::sync::{Arc, Mutex};

use super::models::Order;

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum OrderEventType {
    OrderPlaced,
    OrderCancelled,
}

#[derive(Debug, Clone)]
pub struct OrderEvent {
    pub event_type: OrderEventType,
    pub order: Order,
}

pub trait OrderObserver: Send + Sync {
    fn on_event(&self, event: &OrderEvent);
}

pub struct OrderEventPublisher {
    observers: Vec<Arc<dyn OrderObserver>>,
}

impl Default for OrderEventPublisher {
    fn default() -> Self {
        Self::new()
    }
}

impl OrderEventPublisher {
    pub fn new() -> Self {
        Self {
            observers: Vec::new(),
        }
    }

    pub fn subscribe(&mut self, observer: Arc<dyn OrderObserver>) {
        self.observers.push(observer);
    }

    pub fn notify(&self, event: &OrderEvent) {
        for obs in &self.observers {
            obs.on_event(event);
        }
    }
}

#[derive(Default)]
pub struct InventoryReservationObserver {
    reservations: Mutex<HashMap<String, u32>>,
    reserved_orders: Mutex<HashSet<String>>,
}

impl InventoryReservationObserver {
    pub fn new() -> Self {
        Self::default()
    }

    pub fn is_order_reserved(&self, order_id: &str) -> bool {
        self.reserved_orders.lock().unwrap().contains(order_id)
    }

    pub fn get_reserved_quantity(&self, item_id: &str) -> u32 {
        *self.reservations.lock().unwrap().get(item_id).unwrap_or(&0)
    }
}

impl OrderObserver for InventoryReservationObserver {
    fn on_event(&self, event: &OrderEvent) {
        match event.event_type {
            OrderEventType::OrderPlaced => {
                let mut orders = self.reserved_orders.lock().unwrap();
                if !orders.contains(&event.order.id) {
                    let mut res = self.reservations.lock().unwrap();
                    for item in &event.order.items {
                        *res.entry(item.id.clone()).or_insert(0) += item.quantity;
                    }
                    orders.insert(event.order.id.clone());
                }
            }
            OrderEventType::OrderCancelled => {
                let mut orders = self.reserved_orders.lock().unwrap();
                if orders.remove(&event.order.id) {
                    let mut res = self.reservations.lock().unwrap();
                    for item in &event.order.items {
                        if let Some(qty) = res.get_mut(&item.id) {
                            *qty = qty.saturating_sub(item.quantity);
                        }
                    }
                }
            }
        }
    }
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct SentEmail {
    pub to: String,
    pub subject: String,
    pub body: String,
}

#[derive(Default)]
pub struct EmailNotifierObserver {
    sent_emails: Mutex<Vec<SentEmail>>,
}

impl EmailNotifierObserver {
    pub fn new() -> Self {
        Self::default()
    }

    pub fn get_emails_for(&self, email: &str) -> Vec<SentEmail> {
        self.sent_emails
            .lock()
            .unwrap()
            .iter()
            .filter(|e| e.to == email)
            .cloned()
            .collect()
    }
}

impl OrderObserver for EmailNotifierObserver {
    fn on_event(&self, event: &OrderEvent) {
        let mut emails = self.sent_emails.lock().unwrap();
        match event.event_type {
            OrderEventType::OrderPlaced => {
                emails.push(SentEmail {
                    to: event.order.customer_email.clone(),
                    subject: format!("Order {} Confirmation", event.order.id),
                    body: format!(
                        "Your order for ${:.2} has been confirmed.",
                        event.order.total_price
                    ),
                });
            }
            OrderEventType::OrderCancelled => {
                emails.push(SentEmail {
                    to: event.order.customer_email.clone(),
                    subject: format!("Order {} Cancellation", event.order.id),
                    body: format!("Your order {} has been cancelled.", event.order.id),
                });
            }
        }
    }
}
