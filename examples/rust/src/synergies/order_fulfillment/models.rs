#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum OrderStatus {
    Draft,
    Paid,
    Shipped,
    Cancelled,
}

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
        let raw: f64 = self
            .items
            .iter()
            .map(|i| i.price * (i.quantity as f64))
            .sum();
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
