package orderfulfillment

import (
	"errors"
	"math"
)

var (
	ErrInvalidDiscount = errors.New("invalid discount percentage")
)

type PricingStrategy interface {
	Calculate(order *Order) float64
}

type StandardPricingStrategy struct{}

func NewStandardPricingStrategy() *StandardPricingStrategy {
	return &StandardPricingStrategy{}
}

func (s *StandardPricingStrategy) Calculate(order *Order) float64 {
	return math.Round(order.Subtotal()*100) / 100
}

type PremiumPricingStrategy struct {
	DiscountPercentage float64
}

func NewPremiumPricingStrategy(discount float64) (*PremiumPricingStrategy, error) {
	if discount < 0.0 || discount > 1.0 {
		return nil, ErrInvalidDiscount
	}
	return &PremiumPricingStrategy{DiscountPercentage: discount}, nil
}

func (p *PremiumPricingStrategy) Calculate(order *Order) float64 {
	raw := order.Subtotal() * (1.0 - p.DiscountPercentage)
	return math.Round(raw*100) / 100
}
