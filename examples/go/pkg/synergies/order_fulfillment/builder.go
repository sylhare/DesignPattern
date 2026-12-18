package orderfulfillment

import (
	"errors"
	"fmt"
	"strings"
)

var (
	ErrInvalidOrder = errors.New("invalid order data")
)

type OrderItem struct {
	ID       string
	Name     string
	Price    float64
	Quantity int
}

type Order struct {
	ID            string
	CustomerEmail string
	Items         []OrderItem
	TotalPrice    float64
	state         OrderState
}

func (o *Order) Subtotal() float64 {
	var total float64
	for _, item := range o.Items {
		total += item.Price * float64(item.Quantity)
	}
	return total
}

func (o *Order) Status() OrderStatus {
	if o.state == nil {
		return OrderStatusDraft
	}
	return o.state.Status()
}

func (o *Order) GetState() OrderState {
	return o.state
}

func (o *Order) SetState(s OrderState) {
	o.state = s
}

func (o *Order) Pay() error {
	if o.state == nil {
		o.state = &DraftState{}
	}
	return o.state.Pay(o)
}

func (o *Order) Ship() error {
	if o.state == nil {
		o.state = &DraftState{}
	}
	return o.state.Ship(o)
}

func (o *Order) Cancel() error {
	if o.state == nil {
		o.state = &DraftState{}
	}
	return o.state.Cancel(o)
}

type OrderBuilder struct {
	id            string
	customerEmail string
	items         []OrderItem
}

func NewOrderBuilder() *OrderBuilder {
	return &OrderBuilder{
		items: make([]OrderItem, 0),
	}
}

func (b *OrderBuilder) WithID(id string) *OrderBuilder {
	b.id = id
	return b
}

func (b *OrderBuilder) WithCustomerEmail(email string) *OrderBuilder {
	b.customerEmail = email
	return b
}

func (b *OrderBuilder) AddItem(id, name string, price float64, quantity int) (*OrderBuilder, error) {
	if strings.TrimSpace(id) == "" {
		return nil, fmt.Errorf("%w: item ID cannot be empty", ErrInvalidOrder)
	}
	if strings.TrimSpace(name) == "" {
		return nil, fmt.Errorf("%w: item name cannot be empty", ErrInvalidOrder)
	}
	if price < 0 {
		return nil, fmt.Errorf("%w: item price cannot be negative", ErrInvalidOrder)
	}
	if quantity <= 0 {
		return nil, fmt.Errorf("%w: item quantity must be greater than zero", ErrInvalidOrder)
	}

	b.items = append(b.items, OrderItem{
		ID:       id,
		Name:     name,
		Price:    price,
		Quantity: quantity,
	})
	return b, nil
}

func (b *OrderBuilder) MustAddItem(id, name string, price float64, quantity int) *OrderBuilder {
	builder, err := b.AddItem(id, name, price, quantity)
	if err != nil {
		panic(err)
	}
	return builder
}

func (b *OrderBuilder) Build() (*Order, error) {
	if strings.TrimSpace(b.id) == "" {
		return nil, fmt.Errorf("%w: order ID cannot be empty", ErrInvalidOrder)
	}
	if !strings.Contains(b.customerEmail, "@") {
		return nil, fmt.Errorf("%w: invalid customer email: %s", ErrInvalidOrder, b.customerEmail)
	}
	if len(b.items) == 0 {
		return nil, fmt.Errorf("%w: order must contain at least one item", ErrInvalidOrder)
	}

	itemsCopy := make([]OrderItem, len(b.items))
	copy(itemsCopy, b.items)

	return &Order{
		ID:            b.id,
		CustomerEmail: b.customerEmail,
		Items:         itemsCopy,
		TotalPrice:    0.0,
		state:         &DraftState{},
	}, nil
}
