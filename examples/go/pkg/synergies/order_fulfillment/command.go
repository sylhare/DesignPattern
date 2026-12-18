package orderfulfillment

import (
	"errors"
	"time"
)

var (
	ErrCommandNotExecuted = errors.New("command was not executed")
)

type OrderCommand interface {
	Execute() error
	Undo() error
}

type SubmitOrderCommand struct {
	order           *Order
	pricingStrategy PricingStrategy
	publisher       *OrderEventPublisher
	previousState   OrderState
	executed        bool
}

func NewSubmitOrderCommand(order *Order, pricingStrategy PricingStrategy, publisher *OrderEventPublisher) *SubmitOrderCommand {
	return &SubmitOrderCommand{
		order:           order,
		pricingStrategy: pricingStrategy,
		publisher:       publisher,
	}
}

func (c *SubmitOrderCommand) Execute() error {
	c.previousState = c.order.GetState()
	finalPrice := c.pricingStrategy.Calculate(c.order)
	c.order.TotalPrice = finalPrice

	if err := c.order.Pay(); err != nil {
		return err
	}

	c.publisher.Notify(OrderEvent{
		Type:      OrderPlacedEvent,
		Order:     c.order,
		Timestamp: time.Now(),
	})
	c.executed = true
	return nil
}

func (c *SubmitOrderCommand) Undo() error {
	if !c.executed {
		return ErrCommandNotExecuted
	}

	if c.previousState != nil {
		c.order.SetState(c.previousState)
	} else {
		c.order.SetState(&DraftState{})
	}

	c.publisher.Notify(OrderEvent{
		Type:      OrderCancelledEvent,
		Order:     c.order,
		Timestamp: time.Now(),
	})
	c.executed = false
	return nil
}

type CancelOrderCommand struct {
	order         *Order
	publisher     *OrderEventPublisher
	previousState OrderState
	executed      bool
}

func NewCancelOrderCommand(order *Order, publisher *OrderEventPublisher) *CancelOrderCommand {
	return &CancelOrderCommand{
		order:     order,
		publisher: publisher,
	}
}

func (c *CancelOrderCommand) Execute() error {
	c.previousState = c.order.GetState()
	if err := c.order.Cancel(); err != nil {
		return err
	}

	c.publisher.Notify(OrderEvent{
		Type:      OrderCancelledEvent,
		Order:     c.order,
		Timestamp: time.Now(),
	})
	c.executed = true
	return nil
}

func (c *CancelOrderCommand) Undo() error {
	if !c.executed || c.previousState == nil {
		return ErrCommandNotExecuted
	}

	c.order.SetState(c.previousState)
	if c.previousState.Status() == OrderStatusPaid {
		c.publisher.Notify(OrderEvent{
			Type:      OrderPlacedEvent,
			Order:     c.order,
			Timestamp: time.Now(),
		})
	}
	c.executed = false
	return nil
}
