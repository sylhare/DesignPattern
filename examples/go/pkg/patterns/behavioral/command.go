package behavioral

type Command interface {
	Execute()
	Undo()
}

type TextDocument struct {
	content string
}

func NewTextDocument() *TextDocument {
	return &TextDocument{content: ""}
}

func (d *TextDocument) Append(text string) {
	d.content += text
}

func (d *TextDocument) DeleteEnd(length int) {
	if length <= 0 {
		return
	}
	if length >= len(d.content) {
		d.content = ""
		return
	}
	d.content = d.content[:len(d.content)-length]
}

func (d *TextDocument) GetText() string {
	return d.content
}

func (d *TextDocument) Clear() {
	d.content = ""
}

type AppendTextCommand struct {
	document *TextDocument
	text     string
}

func NewAppendTextCommand(doc *TextDocument, text string) *AppendTextCommand {
	return &AppendTextCommand{document: doc, text: text}
}

func (c *AppendTextCommand) Execute() {
	c.document.Append(c.text)
}

func (c *AppendTextCommand) Undo() {
	c.document.DeleteEnd(len(c.text))
}

type CommandHistory struct {
	history []Command
}

func NewCommandHistory() *CommandHistory {
	return &CommandHistory{history: make([]Command, 0)}
}

func (h *CommandHistory) ExecuteCommand(cmd Command) {
	cmd.Execute()
	h.history = append(h.history, cmd)
}

func (h *CommandHistory) Undo() bool {
	if len(h.history) == 0 {
		return false
	}
	lastIdx := len(h.history) - 1
	cmd := h.history[lastIdx]
	cmd.Undo()
	h.history = h.history[:lastIdx]
	return true
}

func (h *CommandHistory) HistoryLength() int {
	return len(h.history)
}
