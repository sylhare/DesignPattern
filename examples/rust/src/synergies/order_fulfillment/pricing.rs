use super::models::Order;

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
