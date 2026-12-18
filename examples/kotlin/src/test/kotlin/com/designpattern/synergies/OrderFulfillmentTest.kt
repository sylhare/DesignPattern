package com.designpattern.synergies

import com.designpattern.synergies.order_fulfillment.CancelOrderCommand
import com.designpattern.synergies.order_fulfillment.CancelledState
import com.designpattern.synergies.order_fulfillment.DiscountDecorator
import com.designpattern.synergies.order_fulfillment.DraftState
import com.designpattern.synergies.order_fulfillment.EmailNotifierObserver
import com.designpattern.synergies.order_fulfillment.FulfillmentOptions
import com.designpattern.synergies.order_fulfillment.InventoryReservationObserver
import com.designpattern.synergies.order_fulfillment.OrderBuilder
import com.designpattern.synergies.order_fulfillment.OrderEvent
import com.designpattern.synergies.order_fulfillment.OrderEventPublisher
import com.designpattern.synergies.order_fulfillment.OrderEventType
import com.designpattern.synergies.order_fulfillment.OrderFulfillmentFacade
import com.designpattern.synergies.order_fulfillment.OrderItem
import com.designpattern.synergies.order_fulfillment.OrderStatus
import com.designpattern.synergies.order_fulfillment.PaidState
import com.designpattern.synergies.order_fulfillment.PremiumPricingStrategy
import com.designpattern.synergies.order_fulfillment.ShippedState
import com.designpattern.synergies.order_fulfillment.StandardPricingStrategy
import com.designpattern.synergies.order_fulfillment.SubmitOrderCommand
import com.designpattern.synergies.order_fulfillment.TaxDecorator
import io.kotest.assertions.throwables.shouldThrow
import io.kotest.matchers.collections.shouldHaveSize
import io.kotest.matchers.shouldBe
import io.kotest.matchers.string.shouldContain
import org.junit.jupiter.api.DisplayName
import org.junit.jupiter.api.Nested
import org.junit.jupiter.api.Test

class OrderFulfillmentTest {

    @Nested
    @DisplayName("Pattern 1: Builder Pattern")
    inner class BuilderTests {
        @Test
        fun `builds valid Order with items and subtotal`() {
            val order = OrderBuilder()
                .withId("ord-kt-1")
                .withCustomerEmail("kotlin@example.com")
                .addItem("item-1", "Kotlin in Action", 40.0, 2)
                .addItem(OrderItem("item-2", "Sticker", 5.0, 4))
                .build()

            order.id shouldBe "ord-kt-1"
            order.customerEmail shouldBe "kotlin@example.com"
            order.items shouldHaveSize 2
            order.subtotal shouldBe 100.0
            order.status shouldBe OrderStatus.DRAFT
            order.getState() shouldBe DraftState
        }

        @Test
        fun `validates empty id, invalid email, empty items`() {
            shouldThrow<IllegalArgumentException> {
                OrderBuilder().withCustomerEmail("test@example.com").build()
            }

            shouldThrow<IllegalArgumentException> {
                OrderBuilder().withId("ord-1").withCustomerEmail("notanemail").build()
            }

            shouldThrow<IllegalArgumentException> {
                OrderBuilder().withId("ord-1").withCustomerEmail("test@example.com").build()
            }

            shouldThrow<IllegalArgumentException> {
                OrderItem("i1", "Item", -1.0, 1)
            }

            shouldThrow<IllegalArgumentException> {
                OrderItem("i1", "Item", 1.0, 0)
            }
        }
    }

    @Nested
    @DisplayName("Pattern 2: Strategy Pattern")
    inner class StrategyTests {
        @Test
        fun `standard and premium pricing calculations`() {
            val order = OrderBuilder()
                .withId("ord-strat")
                .withCustomerEmail("strat@example.com")
                .addItem("p1", "Item", 100.0, 2)
                .build()

            val standard = StandardPricingStrategy()
            standard.calculate(order) shouldBe 200.0

            val premium = PremiumPricingStrategy(0.15)
            premium.calculate(order) shouldBe 170.0
        }
    }

    @Nested
    @DisplayName("Pattern 3: Decorator Pattern")
    inner class DecoratorTests {
        @Test
        fun `tax and discount decorator composition`() {
            val order = OrderBuilder()
                .withId("ord-dec")
                .withCustomerEmail("dec@example.com")
                .addItem("p1", "Item", 100.0, 1)
                .build()

            val standard = StandardPricingStrategy()
            val withTax = TaxDecorator(standard, 0.20)
            withTax.calculate(order) shouldBe 120.0

            val discounted = DiscountDecorator(standard, 0.10)
            val withTaxAndDiscount = TaxDecorator(discounted, 0.10)
            withTaxAndDiscount.calculate(order) shouldBe 99.0
        }
    }

    @Nested
    @DisplayName("Pattern 4: State Pattern")
    inner class StateTests {
        @Test
        fun `order follows Draft to Paid to Shipped lifecycle`() {
            val order = OrderBuilder()
                .withId("ord-state")
                .withCustomerEmail("state@example.com")
                .addItem("p1", "Item", 50.0, 1)
                .build()

            order.status shouldBe OrderStatus.DRAFT
            order.getState() shouldBe DraftState

            order.pay()
            order.status shouldBe OrderStatus.PAID
            order.getState() shouldBe PaidState

            order.ship()
            order.status shouldBe OrderStatus.SHIPPED
            order.getState() shouldBe ShippedState
        }

        @Test
        fun `allows cancellation from Draft and rejects invalid transitions`() {
            val order = OrderBuilder()
                .withId("ord-state-2")
                .withCustomerEmail("state@example.com")
                .addItem("p1", "Item", 50.0, 1)
                .build()

            shouldThrow<IllegalStateException> {
                order.ship()
            }

            order.cancel()
            order.status shouldBe OrderStatus.CANCELLED
            order.getState() shouldBe CancelledState

            shouldThrow<IllegalStateException> {
                order.pay()
            }
        }
    }

    @Nested
    @DisplayName("Pattern 5: Command Pattern")
    inner class CommandTests {
        @Test
        fun `submits and undoes order command`() {
            val order = OrderBuilder()
                .withId("ord-cmd-1")
                .withCustomerEmail("cmd@example.com")
                .addItem("sku-1", "Keyboard", 150.0, 1)
                .build()

            val publisher = OrderEventPublisher()
            val inventory = InventoryReservationObserver()
            publisher.subscribe(inventory)

            val cmd = SubmitOrderCommand(order, StandardPricingStrategy(), publisher)

            order.status shouldBe OrderStatus.DRAFT
            inventory.isOrderReserved(order.id) shouldBe false

            cmd.execute() shouldBe true
            order.status shouldBe OrderStatus.PAID
            order.totalPrice shouldBe 150.0
            inventory.isOrderReserved(order.id) shouldBe true

            cmd.undo() shouldBe true
            order.status shouldBe OrderStatus.DRAFT
            inventory.isOrderReserved(order.id) shouldBe false
        }

        @Test
        fun `cancels and undoes cancel command`() {
            val order = OrderBuilder()
                .withId("ord-cmd-2")
                .withCustomerEmail("cmd2@example.com")
                .addItem("sku-2", "Mouse", 50.0, 1)
                .build()

            val publisher = OrderEventPublisher()
            val inventory = InventoryReservationObserver()
            publisher.subscribe(inventory)

            val submitCmd = SubmitOrderCommand(order, StandardPricingStrategy(), publisher)
            submitCmd.execute()
            order.status shouldBe OrderStatus.PAID
            inventory.isOrderReserved(order.id) shouldBe true

            val cancelCmd = CancelOrderCommand(order, publisher)
            cancelCmd.execute() shouldBe true
            order.status shouldBe OrderStatus.CANCELLED
            inventory.isOrderReserved(order.id) shouldBe false

            cancelCmd.undo() shouldBe true
            order.status shouldBe OrderStatus.PAID
            inventory.isOrderReserved(order.id) shouldBe true
        }
    }

    @Nested
    @DisplayName("Pattern 6: Observer Pattern")
    inner class ObserverTests {
        @Test
        fun `notifies inventory and email observers upon order events`() {
            val publisher = OrderEventPublisher()
            val inventory = InventoryReservationObserver()
            val emailNotifier = EmailNotifierObserver()

            publisher.subscribe(inventory)
            publisher.subscribe(emailNotifier)

            val order = OrderBuilder()
                .withId("ord-obs")
                .withCustomerEmail("observer@example.com")
                .addItem("prod-1", "Laptop", 800.0, 2)
                .build()
            order.totalPrice = 1600.0

            publisher.notify(OrderEvent(OrderEventType.ORDER_PLACED, order))
            inventory.isOrderReserved("ord-obs") shouldBe true
            inventory.getReservedQuantity("prod-1") shouldBe 2
            val emails = emailNotifier.getEmailsFor("observer@example.com")
            emails shouldHaveSize 1
            emails[0].subject shouldContain "ord-obs Confirmation"

            publisher.notify(OrderEvent(OrderEventType.ORDER_CANCELLED, order))
            inventory.isOrderReserved("ord-obs") shouldBe false
            inventory.getReservedQuantity("prod-1") shouldBe 0
            val emailsAfter = emailNotifier.getEmailsFor("observer@example.com")
            emailsAfter shouldHaveSize 2
            emailsAfter[1].subject shouldContain "ord-obs Cancellation"
        }
    }

    @Nested
    @DisplayName("Pattern 7: Facade Pattern")
    inner class FacadeTests {
        @Test
        fun `end-to-end synergy orchestration via 2 simple facade methods`() {
            val facade = OrderFulfillmentFacade()

            val order = OrderBuilder()
                .withId("ord-facade-kt")
                .withCustomerEmail("buyer@example.com")
                .addItem("sku-1", "Monitor", 300.0, 1)
                .addItem("sku-2", "Cable", 20.0, 2)
                .build()

            // Method 1: placeOrder
            val fulfilled = facade.placeOrder(
                order,
                FulfillmentOptions(isPremium = true, discountRate = 0.10, taxRate = 0.10)
            )

            fulfilled.status shouldBe OrderStatus.PAID
            fulfilled.totalPrice shouldBe 302.94
            facade.inventoryObserver.isOrderReserved("ord-facade-kt") shouldBe true
            facade.inventoryObserver.getReservedQuantity("sku-1") shouldBe 1
            facade.inventoryObserver.getReservedQuantity("sku-2") shouldBe 2
            facade.emailObserver.getEmailsFor("buyer@example.com") shouldHaveSize 1

            // Method 2: cancelOrder
            val cancelled = facade.cancelOrder("ord-facade-kt")
            cancelled shouldBe true
            fulfilled.status shouldBe OrderStatus.CANCELLED
            facade.inventoryObserver.isOrderReserved("ord-facade-kt") shouldBe false
            facade.emailObserver.getEmailsFor("buyer@example.com") shouldHaveSize 2
        }
    }
}
