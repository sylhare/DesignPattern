use std::collections::HashMap;
use std::sync::Arc;

use super::commands::{CancelOrderCommand, OrderCommand, SubmitOrderCommand};
use super::events::{EmailNotifierObserver, InventoryReservationObserver, OrderEventPublisher};
use super::models::Order;
use super::pricing::{
    DiscountDecorator, PremiumPricing, PricingStrategy, StandardPricing, TaxDecorator,
};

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
