pub mod newtype;
pub mod raii_guard;
pub mod typestate;

pub use newtype::*;
pub use raii_guard::*;
pub use typestate::*;

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_typestate_transitions() {
        let mut draft = Post::<Draft>::new("Rust Patterns", "Initial draft content");
        draft.edit("Refined draft content");

        // Transition: Draft -> UnderReview
        let review = draft.submit_for_review();

        // Transition: UnderReview -> Published
        let published = review.approve();
        assert_eq!(published.content(), "Refined draft content");
        assert_eq!(
            published.render(),
            "Rust Patterns: Refined draft content"
        );

        // Transition: Published -> Archived
        let archived = published.archive();
        assert_eq!(archived.title(), "Rust Patterns");
    }

    #[test]
    fn test_typestate_rejection_cycle() {
        let draft = Post::<Draft>::new("Rejected Post", "Draft body");
        let review = draft.submit_for_review();

        // Reject returns back to Draft state
        let mut back_to_draft = review.reject();
        back_to_draft.edit("Corrected draft body");
        let review_again = back_to_draft.submit_for_review();
        let published = review_again.approve();
        assert_eq!(published.content(), "Corrected draft body");
    }

    #[test]
    fn test_raii_transaction_guard_committed() {
        let mut journal = Vec::new();
        {
            let mut tx = TransactionGuard::begin("tx_101", &mut journal);
            tx.record("INSERT user");
            tx.record("UPDATE profile");
            tx.commit();
        }

        assert_eq!(
            journal,
            vec![
                "BEGIN tx_101",
                "EXEC tx_101: INSERT user",
                "EXEC tx_101: UPDATE profile",
                "COMMIT tx_101",
            ]
        );
    }

    #[test]
    fn test_raii_transaction_guard_rollback_on_drop() {
        let mut journal = Vec::new();
        {
            let mut tx = TransactionGuard::begin("tx_102", &mut journal);
            tx.record("INSERT payment");
            // Exits scope without committing -> drop triggers rollback
        }

        assert_eq!(
            journal,
            vec![
                "BEGIN tx_102",
                "EXEC tx_102: INSERT payment",
                "ROLLBACK tx_102",
            ]
        );
    }

    #[test]
    fn test_raii_defer_guard() {
        use std::sync::atomic::{AtomicBool, Ordering};
        let executed = AtomicBool::new(false);
        {
            let _guard = DeferGuard::new(|| {
                executed.store(true, Ordering::SeqCst);
            });
            assert!(!executed.load(Ordering::SeqCst));
        }
        assert!(executed.load(Ordering::SeqCst));
    }

    #[test]
    fn test_raii_resource_guard() {
        use std::sync::{Arc, Mutex};
        let released_value = Arc::new(Mutex::new(String::new()));
        let released_clone = Arc::clone(&released_value);
        {
            let mut guard = ResourceGuard::new(String::from("data"), move |val| {
                let mut lock = released_clone.lock().unwrap();
                *lock = format!("Cleaned up: {}", val);
            });
            guard.push_str(" modified");
            assert_eq!(&*guard, "data modified");
        }
        assert_eq!(*released_value.lock().unwrap(), "Cleaned up: data modified");
    }

    #[test]
    fn test_newtype_validation_and_safety() {
        let user_id = UserId(42);
        let order_id = OrderId(999);
        assert_eq!(user_id.to_string(), "usr_42");
        assert_eq!(order_id.to_string(), "ord_999");

        let email = Email::parse("Alice@Example.COM").expect("valid email");
        assert_eq!(email.as_str(), "alice@example.com");

        assert!(Email::parse("invalid-email").is_err());
        assert!(Email::parse("").is_err());

        let price = UsdCents::from_dollars(29.99).expect("valid dollars");
        assert_eq!(price.0, 2999);
        assert_eq!(price.to_dollars(), 29.99);
        assert_eq!(price.to_string(), "$29.99");

        assert!(UsdCents::from_dollars(-1.0).is_err());

        let order = UserOrder {
            user_id,
            order_id,
            contact_email: email,
            amount: price,
        };

        assert_eq!(order.user_id.0, 42);
        assert_eq!(order.amount.0, 2999);
    }
}
