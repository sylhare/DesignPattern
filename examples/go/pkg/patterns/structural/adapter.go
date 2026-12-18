package structural

import (
	"fmt"
	"math"
)

type PaymentProcessor interface {
	Pay(amountInDollars float64) string
}

type LegacyStripeService struct{}

func (s *LegacyStripeService) Charge(cents int) string {
	return fmt.Sprintf("Charged %d cents via LegacyStripeService", cents)
}

type StripePaymentAdapter struct {
	stripeService *LegacyStripeService
}

func NewStripePaymentAdapter(service *LegacyStripeService) *StripePaymentAdapter {
	return &StripePaymentAdapter{stripeService: service}
}

func (a *StripePaymentAdapter) Pay(amountInDollars float64) string {
	cents := int(math.Round(amountInDollars * 100))
	return a.stripeService.Charge(cents)
}
