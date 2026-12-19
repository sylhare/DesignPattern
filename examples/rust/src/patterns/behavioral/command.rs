#[derive(Default, Debug, Clone, PartialEq)]
pub struct TextDocument {
    content: String,
}

impl TextDocument {
    pub fn new() -> Self {
        Self {
            content: String::new(),
        }
    }

    pub fn append(&mut self, text: &str) {
        self.content.push_str(text);
    }

    pub fn delete_end(&mut self, length: usize) {
        let new_len = self.content.len().saturating_sub(length);
        self.content.truncate(new_len);
    }

    pub fn text(&self) -> &str {
        &self.content
    }

    pub fn clear(&mut self) {
        self.content.clear();
    }
}

pub trait Command {
    fn execute(&mut self, doc: &mut TextDocument);
    fn undo(&mut self, doc: &mut TextDocument);
}

pub struct AppendTextCommand {
    text: String,
}

impl AppendTextCommand {
    pub fn new(text: impl Into<String>) -> Self {
        Self { text: text.into() }
    }
}

impl Command for AppendTextCommand {
    fn execute(&mut self, doc: &mut TextDocument) {
        doc.append(&self.text);
    }

    fn undo(&mut self, doc: &mut TextDocument) {
        doc.delete_end(self.text.len());
    }
}

#[derive(Default)]
pub struct CommandHistory {
    history: Vec<Box<dyn Command>>,
}

impl CommandHistory {
    pub fn new() -> Self {
        Self {
            history: Vec::new(),
        }
    }

    pub fn execute(&mut self, mut command: Box<dyn Command>, doc: &mut TextDocument) {
        command.execute(doc);
        self.history.push(command);
    }

    pub fn undo(&mut self, doc: &mut TextDocument) -> bool {
        if let Some(mut command) = self.history.pop() {
            command.undo(doc);
            true
        } else {
            false
        }
    }

    pub fn len(&self) -> usize {
        self.history.len()
    }

    pub fn is_empty(&self) -> bool {
        self.history.is_empty()
    }
}
