use std::collections::{HashMap, HashSet};
use std::sync::{Arc, Mutex};

// ============================================================================
// Pattern 4: State Pattern (Order Lifecycle States)
// ============================================================================

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum OrderStatus {
    Draft,
    Paid,
    Shipped,
    Cancelled,
}

// ============================================================================
// Aggregate & Pattern 1: Builder Pattern
// ============================================================================

#[derive(Debug, Clone, PartialEq)]
pub struct OrderItem {
    pub id: String,
    pub name: String,
    pub price: f64,
    pub quantity: u32,
}

#[derive(Debug, Clone)]
pub struct Order {
    pub id: String,
    pub customer_email: String,
    pub items: Vec<OrderItem>,
    pub total_price: f64,
    state: OrderStatus,
}

impl Order {
    pub fn subtotal(&self) -> f64 {
        let raw: f64 = self.items.iter().map(|i| i.price * (i.quantity as f64)).sum();
        (raw * 100.0).round() / 100.0
    }

    pub fn status(&self) -> OrderStatus {
        self.state
    }

    pub fn set_state(&mut self, state: OrderStatus) {
        self.state = state;
    }

    pub fn pay(&mut self) -> Result<(), String> {
        match self.state {
            OrderStatus::Draft => {
                self.state = OrderStatus::Paid;
                Ok(())
            }
            OrderStatus::Paid => Err("Order is already paid".to_string()),
            OrderStatus::Shipped => {
                Err("Cannot pay an order that has already been shipped".to_string())
            }
            OrderStatus::Cancelled => Err("Cannot pay a cancelled order".to_string()),
        }
    }

    pub fn ship(&mut self) -> Result<(), String> {
        match self.state {
            OrderStatus::Paid => {
                self.state = OrderStatus::Shipped;
                Ok(())
            }
            OrderStatus::Draft => Err("Cannot ship an order in DRAFT state".to_string()),
            OrderStatus::Shipped => Err("Order is already shipped".to_string()),
            OrderStatus::Cancelled => Err("Cannot ship a cancelled order".to_string()),
        }
    }

    pub fn cancel(&mut self) -> Result<(), String> {
        match self.state {
            OrderStatus::Draft | OrderStatus::Paid => {
                self.state = OrderStatus::Cancelled;
                Ok(())
            }
            OrderStatus::Shipped => {
                Err("Cannot cancel an order that has already been shipped".to_string())
            }
            OrderStatus::Cancelled => Err("Order is already cancelled".to_string()),
        }
    }
}

pub struct OrderBuilder {
    id: String,
    customer_email: String,
    items: Vec<OrderItem>,
}

impl Default for OrderBuilder {
    fn default() -> Self {
        Self::new()
    }
}

impl OrderBuilder {
    pub fn new() -> Self {
        Self {
            id: String::new(),
            customer_email: String::new(),
            items: Vec::new(),
        }
    }

    pub fn with_id(mut self, id: impl Into<String>) -> Self {
        self.id = id.into();
        self
    }

    pub fn with_customer_email(mut self, email: impl Into<String>) -> Self {
        self.customer_email = email.into();
        self
    }

    pub fn add_item(
        mut self,
        id: impl Into<String>,
        name: impl Into<String>,
        price: f64,
        quantity: u32,
    ) -> Result<Self, String> {
        let id_str = id.into();
        let name_str = name.into();

        if id_str.trim().is_empty() {
            return Err("Item ID cannot be empty".to_string());
        }
        if name_str.trim().is_empty() {
            return Err("Item name cannot be empty".to_string());
        }
        if price < 0.0 {
            return Err("Item price cannot be negative".to_string());
        }
        if quantity == 0 {
            return Err("Item quantity must be greater than zero".to_string());
        }

        self.items.push(OrderItem {
            id: id_str,
            name: name_str,
            price,
            quantity,
        });
        Ok(self)
    }

    pub fn build(self) -> Result<Order, String> {
        if self.id.trim().is_empty() {
            return Err("Order ID cannot be empty".to_string());
        }
        if !self.customer_email.contains('@') {
            return Err(format!("Invalid customer email: {}", self.customer_email));
        }
        if self.items.is_empty() {
            return Err("Order must contain at least one item".to_string());
        }

        Ok(Order {
            id: self.id,
            customer_email: self.customer_email,
            items: self.items,
            total_price: 0.0,
            state: OrderStatus::Draft,
        })
    }
}

// ============================================================================
// Pattern 2: Strategy Pattern (Pricing Strategies)
// ============================================================================

pub trait PricingStrategy: Send + Sync {
    fn calculate(&self, order: &Order) -> f64;
}

impl PricingStrategy for Box<dyn PricingStrategy> {
    fn calculate(&self, order: &Order) -> f64 {
        (**self).calculate(order)
    }
}

pub struct StandardPricing;

impl PricingStrategy for StandardPricing {
    fn calculate(&self, order: &Order) -> f64 {
        order.subtotal()
    }
}

pub struct PremiumPricing {
    pub discount_percentage: f64,
}

impl PremiumPricing {
    pub fn new(discount_percentage: f64) -> Result<Self, String> {
        if !(0.0..=1.0).contains(&discount_percentage) {
            return Err("Discount percentage must be between 0 and 1".to_string());
        }
        Ok(Self {
            discount_percentage,
        })
    }
}

impl PricingStrategy for PremiumPricing {
    fn calculate(&self, order: &Order) -> f64 {
        let raw = order.subtotal() * (1.0 - self.discount_percentage);
        (raw * 100.0).round() / 100.0
    }
}

// ============================================================================
// Pattern 3: Decorator Pattern (Tax and Discount Decorators)
// ============================================================================

pub struct TaxDecorator<S: PricingStrategy> {
    wrapped: S,
    pub tax_rate: f64,
}

impl<S: PricingStrategy> TaxDecorator<S> {
    pub fn new(wrapped: S, tax_rate: f64) -> Result<Self, String> {
        if tax_rate < 0.0 {
            return Err("Tax rate cannot be negative".to_string());
        }
        Ok(Self { wrapped, tax_rate })
    }
}

impl<S: PricingStrategy> PricingStrategy for TaxDecorator<S> {
    fn calculate(&self, order: &Order) -> f64 {
        let base = self.wrapped.calculate(order);
        let with_tax = base * (1.0 + self.tax_rate);
        (with_tax * 100.0).round() / 100.0
    }
}

pub struct DiscountDecorator<S: PricingStrategy> {
    wrapped: S,
    pub discount_percentage: f64,
}

impl<S: PricingStrategy> DiscountDecorator<S> {
    pub fn new(wrapped: S, discount_percentage: f64) -> Result<Self, String> {
        if !(0.0..=1.0).contains(&discount_percentage) {
            return Err("Discount percentage must be between 0 and 1".to_string());
        }
        Ok(Self {
            wrapped,
            discount_percentage,
        })
    }
}

impl<S: PricingStrategy> PricingStrategy for DiscountDecorator<S> {
    fn calculate(&self, order: &Order) -> f64 {
        let base = self.wrapped.calculate(order);
        let discounted = base * (1.0 - self.discount_percentage);
        (discounted * 100.0).round() / 100.0
    }
}

// ============================================================================
// Pattern 6: Observer Pattern (Events and Listeners)
// ============================================================================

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
                    body: format!("Your order for ${:.2} has been confirmed.", event.order.total_price),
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

// ============================================================================
// Pattern 5: Command Pattern (Execute & Undo)
// ============================================================================

pub trait OrderCommand {
    fn execute(&mut self) -> Result<(), String>;
    fn undo(&mut self) -> Result<(), String>;
}

pub struct SubmitOrderCommand<'a> {
    pub order: &'a mut Order,
    pub pricing: Box<dyn PricingStrategy>,
    pub publisher: &'a OrderEventPublisher,
    previous_state: Option<OrderStatus>,
    executed: bool,
}

impl<'a> SubmitOrderCommand<'a> {
    pub fn new(
        order: &'a mut Order,
        pricing: Box<dyn PricingStrategy>,
        publisher: &'a OrderEventPublisher,
    ) -> Self {
        Self {
            order,
            pricing,
            publisher,
            previous_state: None,
            executed: false,
        }
    }
}

impl<'a> OrderCommand for SubmitOrderCommand<'a> {
    fn execute(&mut self) -> Result<(), String> {
        self.previous_state = Some(self.order.status());
        let final_price = self.pricing.calculate(self.order);
        self.order.total_price = final_price;
        self.order.pay()?;
        self.publisher.notify(&OrderEvent {
            event_type: OrderEventType::OrderPlaced,
            order: self.order.clone(),
        });
        self.executed = true;
        Ok(())
    }

    fn undo(&mut self) -> Result<(), String> {
        if !self.executed {
            return Err("Command has not been executed".to_string());
        }
        self.order.set_state(self.previous_state.unwrap_or(OrderStatus::Draft));
        self.publisher.notify(&OrderEvent {
            event_type: OrderEventType::OrderCancelled,
            order: self.order.clone(),
        });
        self.executed = false;
        Ok(())
    }
}

pub struct CancelOrderCommand<'a> {
    pub order: &'a mut Order,
    pub publisher: &'a OrderEventPublisher,
    previous_state: Option<OrderStatus>,
    executed: bool,
}

impl<'a> CancelOrderCommand<'a> {
    pub fn new(order: &'a mut Order, publisher: &'a OrderEventPublisher) -> Self {
        Self {
            order,
            publisher,
            previous_state: None,
            executed: false,
        }
    }
}

impl<'a> OrderCommand for CancelOrderCommand<'a> {
    fn execute(&mut self) -> Result<(), String> {
        self.previous_state = Some(self.order.status());
        self.order.cancel()?;
        self.publisher.notify(&OrderEvent {
            event_type: OrderEventType::OrderCancelled,
            order: self.order.clone(),
        });
        self.executed = true;
        Ok(())
    }

    fn undo(&mut self) -> Result<(), String> {
        if !self.executed {
            return Err("Command has not been executed".to_string());
        }
        if let Some(prev) = self.previous_state {
            self.order.set_state(prev);
            if prev == OrderStatus::Paid {
                self.publisher.notify(&OrderEvent {
                    event_type: OrderEventType::OrderPlaced,
                    order: self.order.clone(),
                });
            }
        }
        self.executed = false;
        Ok(())
    }
}

// ============================================================================
// Pattern 7: Facade Pattern (End-to-End Orchestration)
// ============================================================================

#[derive(Debug, Clone, Default)]
pub struct FulfillmentOptions {
    pub is_premium: bool,
    pub discount_rate: f64,
    pub tax_rate: f64,
}

pub struct OrderFulfillmentFacade {
    publisher: OrderEventPublisher,
    inventory_observer: Arc<InventoryReservationObserver>,
    email_observer: Arc<EmailNotifierObserver>,
    orders: HashMap<String, Order>,
}

impl Default for OrderFulfillmentFacade {
    fn default() -> Self {
        Self::new()
    }
}

impl OrderFulfillmentFacade {
    pub fn new() -> Self {
        let mut publisher = OrderEventPublisher::new();
        let inventory_observer = Arc::new(InventoryReservationObserver::new());
        let email_observer = Arc::new(EmailNotifierObserver::new());

        publisher.subscribe(inventory_observer.clone());
        publisher.subscribe(email_observer.clone());

        Self {
            publisher,
            inventory_observer,
            email_observer,
            orders: HashMap::new(),
        }
    }

    /// Method 1 of 2: Places and fulfills an order through the synergy engine.
    pub fn place_order(
        &mut self,
        mut order: Order,
        options: Option<FulfillmentOptions>,
    ) -> Result<Order, String> {
        let opts = options.unwrap_or_default();
        let base_pricing: Box<dyn PricingStrategy> = if opts.is_premium {
            Box::new(PremiumPricing::new(0.10)?)
        } else {
            Box::new(StandardPricing)
        };

        let with_discount: Box<dyn PricingStrategy> = if opts.discount_rate > 0.0 {
            Box::new(DiscountDecorator::new(base_pricing, opts.discount_rate)?)
        } else {
            base_pricing
        };

        let final_pricing: Box<dyn PricingStrategy> = if opts.tax_rate > 0.0 {
            Box::new(TaxDecorator::new(with_discount, opts.tax_rate)?)
        } else {
            with_discount
        };

        let mut cmd = SubmitOrderCommand::new(&mut order, final_pricing, &self.publisher);
        cmd.execute()?;

        self.orders.insert(order.id.clone(), order.clone());
        Ok(order)
    }

    /// Method 2 of 2: Cancels an order, rolling back or marking cancelled.
    pub fn cancel_order(&mut self, order_id: &str) -> Result<(), String> {
        let order = self
            .orders
            .get_mut(order_id)
            .ok_or_else(|| format!("Order not found: {}", order_id))?;

        let mut cmd = CancelOrderCommand::new(order, &self.publisher);
        cmd.execute()?;
        Ok(())
    }

    pub fn get_order(&self, order_id: &str) -> Option<&Order> {
        self.orders.get(order_id)
    }

    pub fn inventory_observer(&self) -> Arc<InventoryReservationObserver> {
        self.inventory_observer.clone()
    }

    pub fn email_observer(&self) -> Arc<EmailNotifierObserver> {
        self.email_observer.clone()
    }

    pub fn publisher(&self) -> &OrderEventPublisher {
        &self.publisher
    }
}

// ============================================================================
// Unit Tests Asserting All 7 Patterns
// ============================================================================

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_pattern_1_builder() {
        let order = OrderBuilder::new()
            .with_id("ord-rust-1")
            .with_customer_email("rustacean@example.com")
            .add_item("item-1", "Ferris Plush", 25.0, 2)
            .unwrap()
            .add_item("item-2", "Rust Book", 40.0, 1)
            .unwrap()
            .build()
            .unwrap();

        assert_eq!(order.id, "ord-rust-1");
        assert_eq!(order.customer_email, "rustacean@example.com");
        assert_eq!(order.items.len(), 2);
        assert_eq!(order.subtotal(), 90.0);
        assert_eq!(order.status(), OrderStatus::Draft);

        // Validations
        assert!(OrderBuilder::new()
            .with_customer_email("rust@example.com")
            .add_item("i1", "Item", 10.0, 1)
            .unwrap()
            .build()
            .is_err());
        assert!(OrderBuilder::new()
            .with_id("ord-1")
            .with_customer_email("invalid-email")
            .add_item("i1", "Item", 10.0, 1)
            .unwrap()
            .build()
            .is_err());
        assert!(OrderBuilder::new()
            .with_id("ord-1")
            .with_customer_email("rust@example.com")
            .build()
            .is_err());
        assert!(OrderBuilder::new().add_item("i1", "Item", -5.0, 1).is_err());
        assert!(OrderBuilder::new().add_item("i1", "Item", 5.0, 0).is_err());
    }

    #[test]
    fn test_pattern_2_strategy() {
        let order = OrderBuilder::new()
            .with_id("ord-strat")
            .with_customer_email("strat@example.com")
            .add_item("p1", "Item", 100.0, 2)
            .unwrap()
            .build()
            .unwrap();

        let standard = StandardPricing;
        assert_eq!(standard.calculate(&order), 200.0);

        let premium = PremiumPricing::new(0.15).unwrap();
        assert_eq!(premium.calculate(&order), 170.0);
    }

    #[test]
    fn test_pattern_3_decorator() {
        let order = OrderBuilder::new()
            .with_id("ord-dec")
            .with_customer_email("dec@example.com")
            .add_item("p1", "Item", 100.0, 1)
            .unwrap()
            .build()
            .unwrap();

        let standard = StandardPricing;
        let with_tax = TaxDecorator::new(standard, 0.20).unwrap();
        assert_eq!(with_tax.calculate(&order), 120.0);

        let discounted = DiscountDecorator::new(StandardPricing, 0.10).unwrap();
        let with_tax_and_discount = TaxDecorator::new(discounted, 0.10).unwrap();
        assert_eq!(with_tax_and_discount.calculate(&order), 99.0);
    }

    #[test]
    fn test_pattern_4_state_transitions() {
        let mut order = OrderBuilder::new()
            .with_id("ord-state")
            .with_customer_email("state@example.com")
            .add_item("p1", "Item", 50.0, 1)
            .unwrap()
            .build()
            .unwrap();

        assert_eq!(order.status(), OrderStatus::Draft);
        assert!(order.pay().is_ok());
        assert_eq!(order.status(), OrderStatus::Paid);
        assert!(order.ship().is_ok());
        assert_eq!(order.status(), OrderStatus::Shipped);

        // Invalid transitions
        assert!(order.pay().is_err());
        assert!(order.ship().is_err());
        assert!(order.cancel().is_err());
    }

    #[test]
    fn test_pattern_5_command_execute_and_undo() {
        let mut order = OrderBuilder::new()
            .with_id("ord-cmd")
            .with_customer_email("cmd@example.com")
            .add_item("sku-1", "Cargo Jacket", 150.0, 1)
            .unwrap()
            .build()
            .unwrap();

        let mut publisher = OrderEventPublisher::new();
        let inventory = Arc::new(InventoryReservationObserver::new());
        publisher.subscribe(inventory.clone());

        let mut submit = SubmitOrderCommand::new(&mut order, Box::new(StandardPricing), &publisher);

        assert_eq!(submit.order.status(), OrderStatus::Draft);
        assert!(!inventory.is_order_reserved("ord-cmd"));

        submit.execute().unwrap();
        assert_eq!(submit.order.status(), OrderStatus::Paid);
        assert_eq!(submit.order.total_price, 150.0);
        assert!(inventory.is_order_reserved("ord-cmd"));

        submit.undo().unwrap();
        assert_eq!(submit.order.status(), OrderStatus::Draft);
        assert!(!inventory.is_order_reserved("ord-cmd"));

        // Cancel command execute and undo
        let mut cancel = CancelOrderCommand::new(submit.order, &publisher);
        cancel.execute().unwrap();
        assert_eq!(cancel.order.status(), OrderStatus::Cancelled);

        cancel.undo().unwrap();
        assert_eq!(cancel.order.status(), OrderStatus::Draft);
    }

    #[test]
    fn test_pattern_6_observer_notifications() {
        let mut publisher = OrderEventPublisher::new();
        let inventory = Arc::new(InventoryReservationObserver::new());
        let emails = Arc::new(EmailNotifierObserver::new());

        publisher.subscribe(inventory.clone());
        publisher.subscribe(emails.clone());

        let mut order = OrderBuilder::new()
            .with_id("ord-obs")
            .with_customer_email("notify@example.com")
            .add_item("item-Z", "Tool", 75.0, 2)
            .unwrap()
            .build()
            .unwrap();
        order.total_price = 150.0;

        publisher.notify(&OrderEvent {
            event_type: OrderEventType::OrderPlaced,
            order: order.clone(),
        });

        assert!(inventory.is_order_reserved("ord-obs"));
        assert_eq!(inventory.get_reserved_quantity("item-Z"), 2);
        let sent = emails.get_emails_for("notify@example.com");
        assert_eq!(sent.len(), 1);
        assert!(sent[0].subject.contains("ord-obs Confirmation"));

        publisher.notify(&OrderEvent {
            event_type: OrderEventType::OrderCancelled,
            order: order.clone(),
        });

        assert!(!inventory.is_order_reserved("ord-obs"));
        assert_eq!(inventory.get_reserved_quantity("item-Z"), 0);
        let sent2 = emails.get_emails_for("notify@example.com");
        assert_eq!(sent2.len(), 2);
        assert!(sent2[1].subject.contains("ord-obs Cancellation"));
    }

    #[test]
    fn test_pattern_7_facade_end_to_end() {
        let mut facade = OrderFulfillmentFacade::new();

        let order = OrderBuilder::new()
            .with_id("ord-facade-rs")
            .with_customer_email("rs@example.com")
            .add_item("sku-1", "Monitor", 300.0, 1)
            .unwrap()
            .add_item("sku-2", "Cable", 20.0, 2)
            .unwrap()
            .build()
            .unwrap();

        // Method 1: place_order
        let fulfilled = facade
            .place_order(
                order,
                Some(FulfillmentOptions {
                    is_premium: true,
                    discount_rate: 0.10,
                    tax_rate: 0.10,
                }),
            )
            .unwrap();

        assert_eq!(fulfilled.status(), OrderStatus::Paid);
        assert_eq!(fulfilled.total_price, 302.94);
        assert!(facade.inventory_observer().is_order_reserved("ord-facade-rs"));
        assert_eq!(facade.inventory_observer().get_reserved_quantity("sku-1"), 1);
        assert_eq!(facade.inventory_observer().get_reserved_quantity("sku-2"), 2);
        assert_eq!(facade.email_observer().get_emails_for("rs@example.com").len(), 1);

        // Method 2: cancel_order
        assert!(facade.cancel_order("ord-facade-rs").is_ok());
        let cancelled_order = facade.get_order("ord-facade-rs").unwrap();
        assert_eq!(cancelled_order.status(), OrderStatus::Cancelled);
        assert!(!facade.inventory_observer().is_order_reserved("ord-facade-rs"));
        assert_eq!(facade.email_observer().get_emails_for("rs@example.com").len(), 2);
    }
}
