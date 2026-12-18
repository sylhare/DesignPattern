package orderfulfillment

import (
	"errors"
	"math"
)

var (
	ErrInvalidTaxRate = errors.New("tax rate cannot be negative")
)

type TaxDecorator struct {
	wrapped PricingStrategy
	taxRate float64
}

func NewTaxDecorator(wrapped PricingStrategy, taxRate float64) (*TaxDecorator, error) {
	if taxRate < 0.0 {
		return nil, ErrInvalidTaxRate
	}
	return &TaxDecorator{
		wrapped: wrapped,
		taxRate: taxRate,
	}, nil
}

func (t *TaxDecorator) Calculate(order *Order) float64 {
	base := t.wrapped.Calculate(order)
	withTax := base * (1.0 + t.taxRate)
	return math.Round(withTax*100) / 100
}

type DiscountDecorator struct {
	wrapped            PricingStrategy
	discountPercentage float64
}

func NewDiscountDecorator(wrapped PricingStrategy, discountPercentage float64) (*DiscountDecorator, error) {
	if discountPercentage < 0.0 || discountPercentage > 1.0 {
		return nil, ErrInvalidDiscount
	}
	return &DiscountDecorator{
		wrapped:            wrapped,
		discountPercentage: discountPercentage,
	}, nil
}

func (d *DiscountDecorator) Calculate(order *Order) float64 {
	base := d.wrapped.Calculate(order)
	discounted := base * (1.0 - d.discountPercentage)
	return math.Round(discounted*100) / 100
}
