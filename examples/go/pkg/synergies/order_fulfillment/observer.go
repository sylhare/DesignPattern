package orderfulfillment

import (
	"fmt"
	"sync"
	"time"
)

type OrderEventType string

const (
	OrderPlacedEvent    OrderEventType = "ORDER_PLACED"
	OrderCancelledEvent OrderEventType = "ORDER_CANCELLED"
)

type OrderEvent struct {
	Type      OrderEventType
	Order     *Order
	Timestamp time.Time
}

type OrderObserver interface {
	OnEvent(event OrderEvent)
}

type OrderEventPublisher struct {
	mu        sync.RWMutex
	observers []OrderObserver
}

func NewOrderEventPublisher() *OrderEventPublisher {
	return &OrderEventPublisher{
		observers: make([]OrderObserver, 0),
	}
}

func (p *OrderEventPublisher) Subscribe(observer OrderObserver) {
	p.mu.Lock()
	defer p.mu.Unlock()
	for _, obs := range p.observers {
		if obs == observer {
			return
		}
	}
	p.observers = append(p.observers, observer)
}

func (p *OrderEventPublisher) Unsubscribe(observer OrderObserver) {
	p.mu.Lock()
	defer p.mu.Unlock()
	filtered := make([]OrderObserver, 0, len(p.observers))
	for _, obs := range p.observers {
		if obs != observer {
			filtered = append(filtered, obs)
		}
	}
	p.observers = filtered
}

func (p *OrderEventPublisher) Notify(event OrderEvent) {
	p.mu.RLock()
	defer p.mu.RUnlock()
	for _, observer := range p.observers {
		observer.OnEvent(event)
	}
}

type InventoryReservationObserver struct {
	mu             sync.RWMutex
	reservations   map[string]int
	reservedOrders map[string]bool
}

func NewInventoryReservationObserver() *InventoryReservationObserver {
	return &InventoryReservationObserver{
		reservations:   make(map[string]int),
		reservedOrders: make(map[string]bool),
	}
}

func (i *InventoryReservationObserver) OnEvent(event OrderEvent) {
	i.mu.Lock()
	defer i.mu.Unlock()

	switch event.Type {
	case OrderPlacedEvent:
		if !i.reservedOrders[event.Order.ID] {
			for _, item := range event.Order.Items {
				i.reservations[item.ID] += item.Quantity
			}
			i.reservedOrders[event.Order.ID] = true
		}
	case OrderCancelledEvent:
		if i.reservedOrders[event.Order.ID] {
			for _, item := range event.Order.Items {
				i.reservations[item.ID] -= item.Quantity
				if i.reservations[item.ID] < 0 {
					i.reservations[item.ID] = 0
				}
			}
			delete(i.reservedOrders, event.Order.ID)
		}
	}
}

func (i *InventoryReservationObserver) IsOrderReserved(orderID string) bool {
	i.mu.RLock()
	defer i.mu.RUnlock()
	return i.reservedOrders[orderID]
}

func (i *InventoryReservationObserver) GetReservedQuantity(itemID string) int {
	i.mu.RLock()
	defer i.mu.RUnlock()
	return i.reservations[itemID]
}

type SentEmail struct {
	To      string
	Subject string
	Body    string
}

type EmailNotifierObserver struct {
	mu         sync.RWMutex
	SentEmails []SentEmail
}

func NewEmailNotifierObserver() *EmailNotifierObserver {
	return &EmailNotifierObserver{
		SentEmails: make([]SentEmail, 0),
	}
}

func (e *EmailNotifierObserver) OnEvent(event OrderEvent) {
	e.mu.Lock()
	defer e.mu.Unlock()

	switch event.Type {
	case OrderPlacedEvent:
		e.SentEmails = append(e.SentEmails, SentEmail{
			To:      event.Order.CustomerEmail,
			Subject: fmt.Sprintf("Order %s Confirmation", event.Order.ID),
			Body:    fmt.Sprintf("Your order for $%.2f has been confirmed.", event.Order.TotalPrice),
		})
	case OrderCancelledEvent:
		e.SentEmails = append(e.SentEmails, SentEmail{
			To:      event.Order.CustomerEmail,
			Subject: fmt.Sprintf("Order %s Cancellation", event.Order.ID),
			Body:    fmt.Sprintf("Your order %s has been cancelled.", event.Order.ID),
		})
	}
}

func (e *EmailNotifierObserver) GetEmailsFor(email string) []SentEmail {
	e.mu.RLock()
	defer e.mu.RUnlock()

	matched := make([]SentEmail, 0)
	for _, msg := range e.SentEmails {
		if msg.To == email {
			matched = append(matched, msg)
		}
	}
	return matched
}
