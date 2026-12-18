package orderfulfillment

import (
	"errors"
	"fmt"
)

var (
	ErrInvalidStateTransition = errors.New("invalid order state transition")
)

type OrderStatus string

const (
	OrderStatusDraft     OrderStatus = "DRAFT"
	OrderStatusPaid      OrderStatus = "PAID"
	OrderStatusShipped   OrderStatus = "SHIPPED"
	OrderStatusCancelled OrderStatus = "CANCELLED"
)

type OrderStateContext interface {
	SetState(state OrderState)
	GetState() OrderState
}

type OrderState interface {
	Status() OrderStatus
	Pay(ctx OrderStateContext) error
	Ship(ctx OrderStateContext) error
	Cancel(ctx OrderStateContext) error
}

type DraftState struct{}

func (s *DraftState) Status() OrderStatus {
	return OrderStatusDraft
}

func (s *DraftState) Pay(ctx OrderStateContext) error {
	ctx.SetState(&PaidState{})
	return nil
}

func (s *DraftState) Ship(ctx OrderStateContext) error {
	return fmt.Errorf("%w: cannot ship an order in DRAFT state", ErrInvalidStateTransition)
}

func (s *DraftState) Cancel(ctx OrderStateContext) error {
	ctx.SetState(&CancelledState{})
	return nil
}

type PaidState struct{}

func (s *PaidState) Status() OrderStatus {
	return OrderStatusPaid
}

func (s *PaidState) Pay(ctx OrderStateContext) error {
	return fmt.Errorf("%w: order is already paid", ErrInvalidStateTransition)
}

func (s *PaidState) Ship(ctx OrderStateContext) error {
	ctx.SetState(&ShippedState{})
	return nil
}

func (s *PaidState) Cancel(ctx OrderStateContext) error {
	ctx.SetState(&CancelledState{})
	return nil
}

type ShippedState struct{}

func (s *ShippedState) Status() OrderStatus {
	return OrderStatusShipped
}

func (s *ShippedState) Pay(ctx OrderStateContext) error {
	return fmt.Errorf("%w: cannot pay an order that has already been shipped", ErrInvalidStateTransition)
}

func (s *ShippedState) Ship(ctx OrderStateContext) error {
	return fmt.Errorf("%w: order is already shipped", ErrInvalidStateTransition)
}

func (s *ShippedState) Cancel(ctx OrderStateContext) error {
	return fmt.Errorf("%w: cannot cancel an order that has already been shipped", ErrInvalidStateTransition)
}

type CancelledState struct{}

func (s *CancelledState) Status() OrderStatus {
	return OrderStatusCancelled
}

func (s *CancelledState) Pay(ctx OrderStateContext) error {
	return fmt.Errorf("%w: cannot pay a cancelled order", ErrInvalidStateTransition)
}

func (s *CancelledState) Ship(ctx OrderStateContext) error {
	return fmt.Errorf("%w: cannot ship a cancelled order", ErrInvalidStateTransition)
}

func (s *CancelledState) Cancel(ctx OrderStateContext) error {
	return fmt.Errorf("%w: order is already cancelled", ErrInvalidStateTransition)
}
