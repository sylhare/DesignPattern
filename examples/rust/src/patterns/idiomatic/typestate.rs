use std::marker::PhantomData;

/// Compile-time state markers (zero-sized types).
pub struct Draft;
pub struct UnderReview;
pub struct Published;
pub struct Archived;

/// Post parameterized by its lifecycle state S.
#[derive(Debug)]
pub struct Post<S> {
    title: String,
    content: String,
    _state: PhantomData<S>,
}

impl Post<Draft> {
    pub fn new(title: impl Into<String>, content: impl Into<String>) -> Self {
        Self {
            title: title.into(),
            content: content.into(),
            _state: PhantomData,
        }
    }

    pub fn edit(&mut self, new_content: impl Into<String>) {
        self.content = new_content.into();
    }

    pub fn submit_for_review(self) -> Post<UnderReview> {
        Post {
            title: self.title,
            content: self.content,
            _state: PhantomData,
        }
    }
}

impl Post<UnderReview> {
    pub fn approve(self) -> Post<Published> {
        Post {
            title: self.title,
            content: self.content,
            _state: PhantomData,
        }
    }

    pub fn reject(self) -> Post<Draft> {
        Post {
            title: self.title,
            content: self.content,
            _state: PhantomData,
        }
    }
}

impl Post<Published> {
    pub fn content(&self) -> &str {
        &self.content
    }

    pub fn render(&self) -> String {
        format!("{}: {}", self.title, self.content)
    }

    pub fn archive(self) -> Post<Archived> {
        Post {
            title: self.title,
            content: self.content,
            _state: PhantomData,
        }
    }
}

impl Post<Archived> {
    pub fn title(&self) -> &str {
        &self.title
    }
}
