pub mod commands;
pub mod events;
pub mod facade;
pub mod models;
pub mod pricing;

pub use commands::{CancelOrderCommand, OrderCommand, SubmitOrderCommand};
pub use events::{
    EmailNotifierObserver, InventoryReservationObserver, OrderEvent, OrderEventPublisher,
    OrderEventType, OrderObserver, SentEmail,
};
pub use facade::{FulfillmentOptions, OrderFulfillmentFacade};
pub use models::{Order, OrderBuilder, OrderItem, OrderStatus};
pub use pricing::{
    DiscountDecorator, PremiumPricing, PricingStrategy, StandardPricing, TaxDecorator,
};

#[cfg(test)]
mod tests {
    use std::sync::Arc;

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
        assert!(facade
            .inventory_observer()
            .is_order_reserved("ord-facade-rs"));
        assert_eq!(
            facade.inventory_observer().get_reserved_quantity("sku-1"),
            1
        );
        assert_eq!(
            facade.inventory_observer().get_reserved_quantity("sku-2"),
            2
        );
        assert_eq!(
            facade
                .email_observer()
                .get_emails_for("rs@example.com")
                .len(),
            1
        );

        // Method 2: cancel_order
        assert!(facade.cancel_order("ord-facade-rs").is_ok());
        let cancelled_order = facade.get_order("ord-facade-rs").unwrap();
        assert_eq!(cancelled_order.status(), OrderStatus::Cancelled);
        assert!(!facade
            .inventory_observer()
            .is_order_reserved("ord-facade-rs"));
        assert_eq!(
            facade
                .email_observer()
                .get_emails_for("rs@example.com")
                .len(),
            2
        );
    }
}
