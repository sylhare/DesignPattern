package orderfulfillment

import (
	"errors"
	"fmt"
	"sync"
)

var (
	ErrOrderNotFound = errors.New("order not found")
)

type FulfillmentOptions struct {
	IsPremium    bool
	DiscountRate float64
	TaxRate      float64
}

type OrderFulfillmentFacade struct {
	mu                sync.RWMutex
	publisher         *OrderEventPublisher
	inventoryObserver *InventoryReservationObserver
	emailObserver     *EmailNotifierObserver
	orders            map[string]*Order
	commands          map[string]OrderCommand
}

func NewOrderFulfillmentFacade() *OrderFulfillmentFacade {
	pub := NewOrderEventPublisher()
	inv := NewInventoryReservationObserver()
	email := NewEmailNotifierObserver()

	pub.Subscribe(inv)
	pub.Subscribe(email)

	return &OrderFulfillmentFacade{
		publisher:         pub,
		inventoryObserver: inv,
		emailObserver:     email,
		orders:            make(map[string]*Order),
		commands:          make(map[string]OrderCommand),
	}
}

// Method 1: PlaceOrder orchestrates builder aggregate, strategy, decorators, command, and observers.
func (f *OrderFulfillmentFacade) PlaceOrder(order *Order, opts *FulfillmentOptions) (*Order, error) {
	if order == nil {
		return nil, fmt.Errorf("%w: cannot fulfill nil order", ErrInvalidOrder)
	}

	var strategy PricingStrategy
	if opts != nil && opts.IsPremium {
		premium, err := NewPremiumPricingStrategy(0.10)
		if err != nil {
			return nil, err
		}
		strategy = premium
	} else {
		strategy = NewStandardPricingStrategy()
	}

	if opts != nil && opts.DiscountRate > 0.0 {
		discountDec, err := NewDiscountDecorator(strategy, opts.DiscountRate)
		if err != nil {
			return nil, err
		}
		strategy = discountDec
	}

	if opts != nil && opts.TaxRate > 0.0 {
		taxDec, err := NewTaxDecorator(strategy, opts.TaxRate)
		if err != nil {
			return nil, err
		}
		strategy = taxDec
	}

	cmd := NewSubmitOrderCommand(order, strategy, f.publisher)
	if err := cmd.Execute(); err != nil {
		return nil, err
	}

	f.mu.Lock()
	f.orders[order.ID] = order
	f.commands[order.ID] = cmd
	f.mu.Unlock()

	return order, nil
}

// Method 2: CancelOrder cancels an order by ID, executing the cancel command and notifying observers.
func (f *OrderFulfillmentFacade) CancelOrder(orderID string) error {
	f.mu.Lock()
	order, exists := f.orders[orderID]
	f.mu.Unlock()

	if !exists {
		return fmt.Errorf("%w: %s", ErrOrderNotFound, orderID)
	}

	cmd := NewCancelOrderCommand(order, f.publisher)
	if err := cmd.Execute(); err != nil {
		return err
	}

	f.mu.Lock()
	f.commands[order.ID] = cmd
	f.mu.Unlock()

	return nil
}

func (f *OrderFulfillmentFacade) GetOrder(id string) (*Order, bool) {
	f.mu.RLock()
	defer f.mu.RUnlock()
	o, exists := f.orders[id]
	return o, exists
}

func (f *OrderFulfillmentFacade) GetLastCommand(orderID string) (OrderCommand, bool) {
	f.mu.RLock()
	defer f.mu.RUnlock()
	c, exists := f.commands[orderID]
	return c, exists
}

func (f *OrderFulfillmentFacade) Publisher() *OrderEventPublisher {
	return f.publisher
}

func (f *OrderFulfillmentFacade) InventoryObserver() *InventoryReservationObserver {
	return f.inventoryObserver
}

func (f *OrderFulfillmentFacade) EmailObserver() *EmailNotifierObserver {
	return f.emailObserver
}
