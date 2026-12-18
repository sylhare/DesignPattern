pub trait PaymentProcessor {
    fn pay(&self, amount_dollars: f64) -> String;
}

pub struct LegacyStripeService;

impl LegacyStripeService {
    pub fn charge_cents(&self, cents: u64) -> String {
        format!("Charged {} cents via LegacyStripeService", cents)
    }
}

pub struct StripePaymentAdapter {
    service: LegacyStripeService,
}

impl StripePaymentAdapter {
    pub fn new(service: LegacyStripeService) -> Self {
        Self { service }
    }
}

impl PaymentProcessor for StripePaymentAdapter {
    fn pay(&self, amount_dollars: f64) -> String {
        let cents = (amount_dollars * 100.0).round() as u64;
        self.service.charge_cents(cents)
    }
}
