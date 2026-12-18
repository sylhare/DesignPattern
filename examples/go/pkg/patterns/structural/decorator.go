package structural

import (
	"encoding/base64"
	"fmt"
)

type MessageSender interface {
	Send(message string) string
}

type BaseMessageSender struct{}

func (b *BaseMessageSender) Send(message string) string {
	return message
}

type TimestampDecorator struct {
	wrappee MessageSender
}

func NewTimestampDecorator(wrappee MessageSender) *TimestampDecorator {
	return &TimestampDecorator{wrappee: wrappee}
}

func (t *TimestampDecorator) Send(message string) string {
	timestamp := "2026-01-01T00:00:00Z"
	return fmt.Sprintf("[%s] %s", timestamp, t.wrappee.Send(message))
}

type EncryptionDecorator struct {
	wrappee MessageSender
}

func NewEncryptionDecorator(wrappee MessageSender) *EncryptionDecorator {
	return &EncryptionDecorator{wrappee: wrappee}
}

func (e *EncryptionDecorator) Send(message string) string {
	raw := e.wrappee.Send(message)
	encoded := base64.StdEncoding.EncodeToString([]byte(raw))
	return fmt.Sprintf("ENCRYPTED:%s", encoded)
}
