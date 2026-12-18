package creational

import "fmt"

type Notification interface {
	Send(message string) string
}

type EmailNotification struct{}

func (e *EmailNotification) Send(message string) string {
	return fmt.Sprintf("[Email] Sent: %s", message)
}

type SMSNotification struct{}

func (s *SMSNotification) Send(message string) string {
	return fmt.Sprintf("[SMS] Sent: %s", message)
}

type PushNotification struct{}

func (p *PushNotification) Send(message string) string {
	return fmt.Sprintf("[Push] Sent: %s", message)
}

func CreateNotification(notificationType string) (Notification, error) {
	switch notificationType {
	case "email":
		return &EmailNotification{}, nil
	case "sms":
		return &SMSNotification{}, nil
	case "push":
		return &PushNotification{}, nil
	default:
		return nil, fmt.Errorf("unknown notification type: %s", notificationType)
	}
}
