pub trait ShippingStrategy: Send + Sync {
    fn calculate(&self, weight_kg: f64) -> f64;
}

pub struct StandardShippingStrategy;

impl ShippingStrategy for StandardShippingStrategy {
    fn calculate(&self, weight_kg: f64) -> f64 {
        (weight_kg * 1.5).max(5.0)
    }
}

pub struct ExpressShippingStrategy;

impl ShippingStrategy for ExpressShippingStrategy {
    fn calculate(&self, weight_kg: f64) -> f64 {
        (weight_kg * 3.0).max(10.0)
    }
}

pub struct OvernightShippingStrategy;

impl ShippingStrategy for OvernightShippingStrategy {
    fn calculate(&self, weight_kg: f64) -> f64 {
        (weight_kg * 7.5).max(25.0)
    }
}

pub struct ShippingCostCalculator {
    strategy: Box<dyn ShippingStrategy>,
}

impl ShippingCostCalculator {
    pub fn new(strategy: Box<dyn ShippingStrategy>) -> Self {
        Self { strategy }
    }

    pub fn set_strategy(&mut self, strategy: Box<dyn ShippingStrategy>) {
        self.strategy = strategy;
    }

    pub fn calculate_cost(&self, weight_kg: f64) -> f64 {
        self.strategy.calculate(weight_kg)
    }
}
