package behavioral

import "math"

type ShippingStrategy interface {
	Calculate(weightKg float64) float64
}

type StandardShippingStrategy struct{}

func (s *StandardShippingStrategy) Calculate(weightKg float64) float64 {
	return math.Max(5.0, weightKg*1.5)
}

type ExpressShippingStrategy struct{}

func (e *ExpressShippingStrategy) Calculate(weightKg float64) float64 {
	return math.Max(10.0, weightKg*3.0)
}

type OvernightShippingStrategy struct{}

func (o *OvernightShippingStrategy) Calculate(weightKg float64) float64 {
	return math.Max(25.0, weightKg*7.5)
}

type ShippingCostCalculator struct {
	strategy ShippingStrategy
}

func NewShippingCostCalculator(strategy ShippingStrategy) *ShippingCostCalculator {
	return &ShippingCostCalculator{strategy: strategy}
}

func (c *ShippingCostCalculator) SetStrategy(strategy ShippingStrategy) {
	c.strategy = strategy
}

func (c *ShippingCostCalculator) CalculateCost(weightKg float64) float64 {
	return c.strategy.Calculate(weightKg)
}
