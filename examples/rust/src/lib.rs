pub mod patterns;
pub mod synergies;

pub fn greeting() -> &'static str {
    "Design Patterns in Rust"
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn it_works() {
        assert_eq!(greeting(), "Design Patterns in Rust");
    }
}
