pub mod adapter;
pub mod decorator;
pub mod facade;
pub mod proxy;

pub use adapter::{LegacyStripeService, PaymentProcessor, StripePaymentAdapter};
pub use decorator::{
    BaseMessageSender, EncryptionDecorator, MessageSender, TimestampDecorator,
};
pub use facade::MediaConverterFacade;
pub use proxy::{ExpensiveService, LoggingProxy};
