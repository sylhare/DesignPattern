package orderfulfillment_test

import (
	"testing"

	"github.com/stretchr/testify/assert"
	"github.com/stretchr/testify/require"

	orderfulfillment "github.com/sylhare/DesignPattern/go/pkg/synergies/order_fulfillment"
)

func TestOrderFulfillmentSynergy(t *testing.T) {
	t.Run("Pattern 1: Builder Pattern (Order Construction & Validation)", func(t *testing.T) {
		builder := orderfulfillment.NewOrderBuilder().
			WithID("ord-go-1").
			WithCustomerEmail("alice@example.com").
			MustAddItem("prod-1", "Go Gopher Plush", 25.0, 2).
			MustAddItem("prod-2", "Go Sticker Pack", 5.0, 3)

		order, err := builder.Build()
		require.NoError(t, err)
		assert.Equal(t, "ord-go-1", order.ID)
		assert.Equal(t, "alice@example.com", order.CustomerEmail)
		assert.Len(t, order.Items, 2)
		assert.Equal(t, 65.0, order.Subtotal())
		assert.Equal(t, orderfulfillment.OrderStatusDraft, order.Status())

		// Validation errors
		_, err = orderfulfillment.NewOrderBuilder().WithCustomerEmail("alice@example.com").Build()
		assert.ErrorIs(t, err, orderfulfillment.ErrInvalidOrder)

		_, err = orderfulfillment.NewOrderBuilder().WithID("ord-bad").WithCustomerEmail("invalid-email").Build()
		assert.ErrorIs(t, err, orderfulfillment.ErrInvalidOrder)

		_, err = orderfulfillment.NewOrderBuilder().WithID("ord-bad").WithCustomerEmail("alice@example.com").Build()
		assert.ErrorIs(t, err, orderfulfillment.ErrInvalidOrder)

		_, err = orderfulfillment.NewOrderBuilder().AddItem("item-1", "Bad", -10.0, 1)
		assert.ErrorIs(t, err, orderfulfillment.ErrInvalidOrder)

		_, err = orderfulfillment.NewOrderBuilder().AddItem("item-1", "Bad", 10.0, 0)
		assert.ErrorIs(t, err, orderfulfillment.ErrInvalidOrder)
	})

	t.Run("Pattern 2: Strategy Pattern (Standard vs Premium Pricing)", func(t *testing.T) {
		order, err := orderfulfillment.NewOrderBuilder().
			WithID("ord-strat").
			WithCustomerEmail("user@example.com").
			MustAddItem("p1", "Item", 100.0, 2).
			Build()
		require.NoError(t, err)

		standard := orderfulfillment.NewStandardPricingStrategy()
		assert.Equal(t, 200.0, standard.Calculate(order))

		premium, err := orderfulfillment.NewPremiumPricingStrategy(0.15)
		require.NoError(t, err)
		assert.Equal(t, 170.0, premium.Calculate(order))
	})

	t.Run("Pattern 3: Decorator Pattern (Tax and Discount Decorators)", func(t *testing.T) {
		order, err := orderfulfillment.NewOrderBuilder().
			WithID("ord-dec").
			WithCustomerEmail("user@example.com").
			MustAddItem("p1", "Item", 100.0, 1).
			Build()
		require.NoError(t, err)

		standard := orderfulfillment.NewStandardPricingStrategy()
		withTax, err := orderfulfillment.NewTaxDecorator(standard, 0.20)
		require.NoError(t, err)
		assert.Equal(t, 120.0, withTax.Calculate(order))

		discounted, err := orderfulfillment.NewDiscountDecorator(standard, 0.10)
		require.NoError(t, err)
		withTaxAndDiscount, err := orderfulfillment.NewTaxDecorator(discounted, 0.10)
		require.NoError(t, err)
		assert.Equal(t, 99.0, withTaxAndDiscount.Calculate(order))
	})

	t.Run("Pattern 4: State Pattern (Order Lifecycle Transitions)", func(t *testing.T) {
		order, err := orderfulfillment.NewOrderBuilder().
			WithID("ord-state").
			WithCustomerEmail("user@example.com").
			MustAddItem("p1", "Item", 50.0, 1).
			Build()
		require.NoError(t, err)

		assert.Equal(t, orderfulfillment.OrderStatusDraft, order.Status())

		require.NoError(t, order.Pay())
		assert.Equal(t, orderfulfillment.OrderStatusPaid, order.Status())

		require.NoError(t, order.Ship())
		assert.Equal(t, orderfulfillment.OrderStatusShipped, order.Status())

		// Invalid transitions
		assert.ErrorIs(t, order.Pay(), orderfulfillment.ErrInvalidStateTransition)
		assert.ErrorIs(t, order.Ship(), orderfulfillment.ErrInvalidStateTransition)
		assert.ErrorIs(t, order.Cancel(), orderfulfillment.ErrInvalidStateTransition)

		// Cancel from Draft
		draftOrder, err := orderfulfillment.NewOrderBuilder().
			WithID("ord-cancel-draft").
			WithCustomerEmail("cancel@example.com").
			MustAddItem("p1", "Item", 50.0, 1).
			Build()
		require.NoError(t, err)
		require.NoError(t, draftOrder.Cancel())
		assert.Equal(t, orderfulfillment.OrderStatusCancelled, draftOrder.Status())
	})

	t.Run("Pattern 5: Command Pattern (Execute & Undo)", func(t *testing.T) {
		order, err := orderfulfillment.NewOrderBuilder().
			WithID("ord-cmd").
			WithCustomerEmail("cmd@example.com").
			MustAddItem("sku-1", "Mechanical Keyboard", 150.0, 1).
			Build()
		require.NoError(t, err)

		pub := orderfulfillment.NewOrderEventPublisher()
		inv := orderfulfillment.NewInventoryReservationObserver()
		pub.Subscribe(inv)

		submitCmd := orderfulfillment.NewSubmitOrderCommand(order, orderfulfillment.NewStandardPricingStrategy(), pub)

		assert.Equal(t, orderfulfillment.OrderStatusDraft, order.Status())
		assert.False(t, inv.IsOrderReserved(order.ID))

		require.NoError(t, submitCmd.Execute())
		assert.Equal(t, orderfulfillment.OrderStatusPaid, order.Status())
		assert.Equal(t, 150.0, order.TotalPrice)
		assert.True(t, inv.IsOrderReserved(order.ID))

		require.NoError(t, submitCmd.Undo())
		assert.Equal(t, orderfulfillment.OrderStatusDraft, order.Status())
		assert.False(t, inv.IsOrderReserved(order.ID))

		// Cancel command execute & undo
		require.NoError(t, submitCmd.Execute())
		assert.Equal(t, orderfulfillment.OrderStatusPaid, order.Status())

		cancelCmd := orderfulfillment.NewCancelOrderCommand(order, pub)
		require.NoError(t, cancelCmd.Execute())
		assert.Equal(t, orderfulfillment.OrderStatusCancelled, order.Status())
		assert.False(t, inv.IsOrderReserved(order.ID))

		require.NoError(t, cancelCmd.Undo())
		assert.Equal(t, orderfulfillment.OrderStatusPaid, order.Status())
		assert.True(t, inv.IsOrderReserved(order.ID))
	})

	t.Run("Pattern 6: Observer Pattern (Inventory & Email Observers)", func(t *testing.T) {
		pub := orderfulfillment.NewOrderEventPublisher()
		inv := orderfulfillment.NewInventoryReservationObserver()
		emailNotifier := orderfulfillment.NewEmailNotifierObserver()

		pub.Subscribe(inv)
		pub.Subscribe(emailNotifier)

		order, err := orderfulfillment.NewOrderBuilder().
			WithID("ord-obs").
			WithCustomerEmail("notifier@example.com").
			MustAddItem("prod-X", "Headphones", 200.0, 2).
			Build()
		require.NoError(t, err)
		order.TotalPrice = 400.0

		pub.Notify(orderfulfillment.OrderEvent{
			Type:  orderfulfillment.OrderPlacedEvent,
			Order: order,
		})

		assert.True(t, inv.IsOrderReserved(order.ID))
		assert.Equal(t, 2, inv.GetReservedQuantity("prod-X"))
		emails := emailNotifier.GetEmailsFor("notifier@example.com")
		require.Len(t, emails, 1)
		assert.Contains(t, emails[0].Subject, "ord-obs Confirmation")

		pub.Notify(orderfulfillment.OrderEvent{
			Type:  orderfulfillment.OrderCancelledEvent,
			Order: order,
		})

		assert.False(t, inv.IsOrderReserved(order.ID))
		assert.Equal(t, 0, inv.GetReservedQuantity("prod-X"))
		emails = emailNotifier.GetEmailsFor("notifier@example.com")
		require.Len(t, emails, 2)
		assert.Contains(t, emails[1].Subject, "ord-obs Cancellation")
	})

	t.Run("Pattern 7: Facade Pattern (End-to-End Synergy Orchestration)", func(t *testing.T) {
		facade := orderfulfillment.NewOrderFulfillmentFacade()

		order, err := orderfulfillment.NewOrderBuilder().
			WithID("ord-facade-go").
			WithCustomerEmail("facade@example.com").
			MustAddItem("item-1", "Monitor", 300.0, 1).
			MustAddItem("item-2", "Cable", 20.0, 2).
			Build()
		require.NoError(t, err)

		// Method 1: PlaceOrder
		fulfilled, err := facade.PlaceOrder(order, &orderfulfillment.FulfillmentOptions{
			IsPremium:    true,
			DiscountRate: 0.10,
			TaxRate:      0.10,
		})
		require.NoError(t, err)

		assert.Equal(t, orderfulfillment.OrderStatusPaid, fulfilled.Status())
		assert.Equal(t, 302.94, fulfilled.TotalPrice)
		assert.True(t, facade.InventoryObserver().IsOrderReserved("ord-facade-go"))
		assert.Equal(t, 1, facade.InventoryObserver().GetReservedQuantity("item-1"))
		assert.Equal(t, 2, facade.InventoryObserver().GetReservedQuantity("item-2"))
		assert.Len(t, facade.EmailObserver().GetEmailsFor("facade@example.com"), 1)

		// Method 2: CancelOrder
		err = facade.CancelOrder("ord-facade-go")
		require.NoError(t, err)
		assert.Equal(t, orderfulfillment.OrderStatusCancelled, fulfilled.Status())
		assert.False(t, facade.InventoryObserver().IsOrderReserved("ord-facade-go"))
		assert.Len(t, facade.EmailObserver().GetEmailsFor("facade@example.com"), 2)
	})
}
