use std::fmt;

/// Strongly-typed UserId wrapper preventing accidental substitution with other numeric IDs.
#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord, Hash)]
pub struct UserId(pub u64);

impl fmt::Display for UserId {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        write!(f, "usr_{}", self.0)
    }
}

/// Strongly-typed OrderId wrapper.
#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord, Hash)]
pub struct OrderId(pub u64);

impl fmt::Display for OrderId {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        write!(f, "ord_{}", self.0)
    }
}

/// Strongly-typed Email address ensuring invariants upon creation.
#[derive(Debug, Clone, PartialEq, Eq, Hash)]
pub struct Email(String);

impl Email {
    pub fn parse(raw: impl Into<String>) -> Result<Self, &'static str> {
        let s = raw.into();
        let trimmed = s.trim();
        if trimmed.is_empty() {
            return Err("Email cannot be empty");
        }
        if !trimmed.contains('@') || !trimmed.contains('.') {
            return Err("Email must contain '@' and '.'");
        }
        Ok(Self(trimmed.to_lowercase()))
    }

    pub fn as_str(&self) -> &str {
        &self.0
    }
}

impl fmt::Display for Email {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        write!(f, "{}", self.0)
    }
}

/// Strongly-typed monetary value in integer cents avoiding floating-point rounding errors.
#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord)]
pub struct UsdCents(pub u64);

impl UsdCents {
    pub fn from_dollars(dollars: f64) -> Result<Self, &'static str> {
        if dollars < 0.0 {
            return Err("Dollar amount cannot be negative");
        }
        let cents = (dollars * 100.0).round() as u64;
        Ok(Self(cents))
    }

    pub fn to_dollars(&self) -> f64 {
        self.0 as f64 / 100.0
    }
}

impl fmt::Display for UsdCents {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        write!(f, "${:.2}", self.to_dollars())
    }
}

pub struct UserOrder {
    pub user_id: UserId,
    pub order_id: OrderId,
    pub contact_email: Email,
    pub amount: UsdCents,
}
