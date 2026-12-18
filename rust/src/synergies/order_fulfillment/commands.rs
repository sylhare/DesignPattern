use super::events::{OrderEvent, OrderEventPublisher, OrderEventType};
use super::models::{Order, OrderStatus};
use super::pricing::PricingStrategy;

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
        self.order
            .set_state(self.previous_state.unwrap_or(OrderStatus::Draft));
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
