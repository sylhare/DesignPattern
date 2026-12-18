package com.designpattern.synergies;

import com.designpattern.synergies.order_fulfillment.CancelOrderCommand;
import com.designpattern.synergies.order_fulfillment.CancelledState;
import com.designpattern.synergies.order_fulfillment.DiscountDecorator;
import com.designpattern.synergies.order_fulfillment.DraftState;
import com.designpattern.synergies.order_fulfillment.EmailNotifierObserver;
import com.designpattern.synergies.order_fulfillment.InventoryReservationObserver;
import com.designpattern.synergies.order_fulfillment.Order;
import com.designpattern.synergies.order_fulfillment.OrderBuilder;
import com.designpattern.synergies.order_fulfillment.OrderEvent;
import com.designpattern.synergies.order_fulfillment.OrderEventPublisher;
import com.designpattern.synergies.order_fulfillment.OrderEventType;
import com.designpattern.synergies.order_fulfillment.OrderFulfillmentFacade;
import com.designpattern.synergies.order_fulfillment.OrderItem;
import com.designpattern.synergies.order_fulfillment.OrderStatus;
import com.designpattern.synergies.order_fulfillment.PaidState;
import com.designpattern.synergies.order_fulfillment.PremiumPricingStrategy;
import com.designpattern.synergies.order_fulfillment.PricingStrategy;
import com.designpattern.synergies.order_fulfillment.ShippedState;
import com.designpattern.synergies.order_fulfillment.StandardPricingStrategy;
import com.designpattern.synergies.order_fulfillment.SubmitOrderCommand;
import com.designpattern.synergies.order_fulfillment.TaxDecorator;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Nested;
import org.junit.jupiter.api.Test;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

class OrderFulfillmentTest {

    @Nested
    @DisplayName("Pattern 1: Builder Pattern")
    class BuilderTests {
        @Test
        @DisplayName("Builds valid Order with items and subtotal")
        void shouldBuildValidOrder() {
            Order order = new OrderBuilder()
                    .withId("ord-jv-1")
                    .withCustomerEmail("user@example.com")
                    .addItem("item-1", "Java Book", 45.0, 2)
                    .addItem(new OrderItem("item-2", "Coffee Mug", 10.0, 1))
                    .build();

            assertThat(order.getId()).isEqualTo("ord-jv-1");
            assertThat(order.getCustomerEmail()).isEqualTo("user@example.com");
            assertThat(order.getItems()).hasSize(2);
            assertThat(order.getSubtotal()).isEqualTo(100.0);
            assertThat(order.getStatus()).isEqualTo(OrderStatus.DRAFT);
            assertThat(order.getState()).isInstanceOf(DraftState.class);
        }

        @Test
        @DisplayName("Validates missing ID, invalid email, empty items")
        void shouldValidateInvariants() {
            assertThatThrownBy(() -> new OrderBuilder().withCustomerEmail("user@example.com").build())
                    .isInstanceOf(IllegalArgumentException.class)
                    .hasMessageContaining("Order ID cannot be empty");

            assertThatThrownBy(() -> new OrderBuilder().withId("ord-1").withCustomerEmail("bademail").build())
                    .isInstanceOf(IllegalArgumentException.class)
                    .hasMessageContaining("Invalid customer email");

            assertThatThrownBy(() -> new OrderBuilder().withId("ord-1").withCustomerEmail("user@example.com").build())
                    .isInstanceOf(IllegalArgumentException.class)
                    .hasMessageContaining("Order must contain at least one item");

            assertThatThrownBy(() -> new OrderItem("i1", "Item", -5.0, 1))
                    .isInstanceOf(IllegalArgumentException.class)
                    .hasMessageContaining("Item price cannot be negative");

            assertThatThrownBy(() -> new OrderItem("i1", "Item", 5.0, 0))
                    .isInstanceOf(IllegalArgumentException.class)
                    .hasMessageContaining("Item quantity must be greater than zero");
        }
    }

    @Nested
    @DisplayName("Pattern 2: Strategy Pattern")
    class StrategyTests {
        @Test
        @DisplayName("Standard vs Premium pricing calculations")
        void shouldCalculatePricing() {
            Order order = new OrderBuilder()
                    .withId("ord-strat")
                    .withCustomerEmail("strat@example.com")
                    .addItem("p1", "Item", 100.0, 2)
                    .build();

            PricingStrategy standard = new StandardPricingStrategy();
            assertThat(standard.calculate(order)).isEqualTo(200.0);

            PricingStrategy premium = new PremiumPricingStrategy(0.15);
            assertThat(premium.calculate(order)).isEqualTo(170.0);
        }
    }

    @Nested
    @DisplayName("Pattern 3: Decorator Pattern")
    class DecoratorTests {
        @Test
        @DisplayName("TaxDecorator and DiscountDecorator composition")
        void shouldDecoratePricing() {
            Order order = new OrderBuilder()
                    .withId("ord-dec")
                    .withCustomerEmail("dec@example.com")
                    .addItem("p1", "Item", 100.0, 1)
                    .build();

            PricingStrategy standard = new StandardPricingStrategy();
            PricingStrategy withTax = new TaxDecorator(standard, 0.20);
            assertThat(withTax.calculate(order)).isEqualTo(120.0);

            PricingStrategy discounted = new DiscountDecorator(standard, 0.10);
            PricingStrategy withTaxAndDiscount = new TaxDecorator(discounted, 0.10);
            assertThat(withTaxAndDiscount.calculate(order)).isEqualTo(99.0);
        }
    }

    @Nested
    @DisplayName("Pattern 4: State Pattern")
    class StateTests {
        @Test
        @DisplayName("Lifecycle transitions Draft -> Paid -> Shipped")
        void shouldFollowLifecycle() {
            Order order = new OrderBuilder()
                    .withId("ord-state")
                    .withCustomerEmail("state@example.com")
                    .addItem("p1", "Item", 50.0, 1)
                    .build();

            assertThat(order.getStatus()).isEqualTo(OrderStatus.DRAFT);
            assertThat(order.getState()).isInstanceOf(DraftState.class);

            order.pay();
            assertThat(order.getStatus()).isEqualTo(OrderStatus.PAID);
            assertThat(order.getState()).isInstanceOf(PaidState.class);

            order.ship();
            assertThat(order.getStatus()).isEqualTo(OrderStatus.SHIPPED);
            assertThat(order.getState()).isInstanceOf(ShippedState.class);
        }

        @Test
        @DisplayName("Cancelling from Draft and Paid, and illegal transitions")
        void shouldHandleCancellationAndIllegalTransitions() {
            Order order = new OrderBuilder()
                    .withId("ord-state-2")
                    .withCustomerEmail("state@example.com")
                    .addItem("p1", "Item", 50.0, 1)
                    .build();

            assertThatThrownBy(order::ship)
                    .isInstanceOf(IllegalStateException.class)
                    .hasMessageContaining("Cannot ship an order in DRAFT state");

            order.cancel();
            assertThat(order.getStatus()).isEqualTo(OrderStatus.CANCELLED);
            assertThat(order.getState()).isInstanceOf(CancelledState.class);

            assertThatThrownBy(order::pay)
                    .isInstanceOf(IllegalStateException.class)
                    .hasMessageContaining("Cannot pay a cancelled order");
        }
    }

    @Nested
    @DisplayName("Pattern 5: Command Pattern")
    class CommandTests {
        @Test
        @DisplayName("SubmitOrderCommand execute and undo")
        void shouldExecuteAndUndoSubmit() {
            Order order = new OrderBuilder()
                    .withId("ord-cmd-1")
                    .withCustomerEmail("cmd@example.com")
                    .addItem("sku-1", "Keyboard", 150.0, 1)
                    .build();

            OrderEventPublisher publisher = new OrderEventPublisher();
            InventoryReservationObserver inventory = new InventoryReservationObserver();
            publisher.subscribe(inventory);

            SubmitOrderCommand cmd = new SubmitOrderCommand(order, new StandardPricingStrategy(), publisher);

            assertThat(order.getStatus()).isEqualTo(OrderStatus.DRAFT);
            assertThat(inventory.isOrderReserved(order.getId())).isFalse();

            boolean executed = cmd.execute();
            assertThat(executed).isTrue();
            assertThat(order.getStatus()).isEqualTo(OrderStatus.PAID);
            assertThat(order.getTotalPrice()).isEqualTo(150.0);
            assertThat(inventory.isOrderReserved(order.getId())).isTrue();

            boolean undone = cmd.undo();
            assertThat(undone).isTrue();
            assertThat(order.getStatus()).isEqualTo(OrderStatus.DRAFT);
            assertThat(inventory.isOrderReserved(order.getId())).isFalse();
        }

        @Test
        @DisplayName("CancelOrderCommand execute and undo")
        void shouldExecuteAndUndoCancel() {
            Order order = new OrderBuilder()
                    .withId("ord-cmd-2")
                    .withCustomerEmail("cmd2@example.com")
                    .addItem("sku-2", "Mouse", 50.0, 1)
                    .build();

            OrderEventPublisher publisher = new OrderEventPublisher();
            InventoryReservationObserver inventory = new InventoryReservationObserver();
            publisher.subscribe(inventory);

            SubmitOrderCommand submitCmd = new SubmitOrderCommand(order, new StandardPricingStrategy(), publisher);
            submitCmd.execute();
            assertThat(order.getStatus()).isEqualTo(OrderStatus.PAID);
            assertThat(inventory.isOrderReserved(order.getId())).isTrue();

            CancelOrderCommand cancelCmd = new CancelOrderCommand(order, publisher);
            cancelCmd.execute();
            assertThat(order.getStatus()).isEqualTo(OrderStatus.CANCELLED);
            assertThat(inventory.isOrderReserved(order.getId())).isFalse();

            cancelCmd.undo();
            assertThat(order.getStatus()).isEqualTo(OrderStatus.PAID);
            assertThat(inventory.isOrderReserved(order.getId())).isTrue();
        }
    }

    @Nested
    @DisplayName("Pattern 6: Observer Pattern")
    class ObserverTests {
        @Test
        @DisplayName("Inventory and Email observers react to order events")
        void shouldNotifyObservers() {
            OrderEventPublisher publisher = new OrderEventPublisher();
            InventoryReservationObserver inventory = new InventoryReservationObserver();
            EmailNotifierObserver emailNotifier = new EmailNotifierObserver();

            publisher.subscribe(inventory);
            publisher.subscribe(emailNotifier);

            Order order = new OrderBuilder()
                    .withId("ord-obs")
                    .withCustomerEmail("test@example.com")
                    .addItem("prod-1", "Laptop", 800.0, 2)
                    .build();
            order.setTotalPrice(1600.0);

            publisher.notify(new OrderEvent(OrderEventType.ORDER_PLACED, order));
            assertThat(inventory.isOrderReserved("ord-obs")).isTrue();
            assertThat(inventory.getReservedQuantity("prod-1")).isEqualTo(2);
            assertThat(emailNotifier.getEmailsFor("test@example.com")).hasSize(1);
            assertThat(emailNotifier.getEmailsFor("test@example.com").get(0).subject())
                    .contains("ord-obs Confirmation");

            publisher.notify(new OrderEvent(OrderEventType.ORDER_CANCELLED, order));
            assertThat(inventory.isOrderReserved("ord-obs")).isFalse();
            assertThat(inventory.getReservedQuantity("prod-1")).isEqualTo(0);
            assertThat(emailNotifier.getEmailsFor("test@example.com")).hasSize(2);
            assertThat(emailNotifier.getEmailsFor("test@example.com").get(1).subject())
                    .contains("ord-obs Cancellation");
        }
    }

    @Nested
    @DisplayName("Pattern 7: Facade Pattern")
    class FacadeTests {
        @Test
        @DisplayName("End-to-end synergy orchestration via 2 simple facade methods")
        void shouldFulfillAndCancelOrderViaFacade() {
            OrderFulfillmentFacade facade = new OrderFulfillmentFacade();

            Order order = new OrderBuilder()
                    .withId("ord-facade-jv")
                    .withCustomerEmail("buyer@example.com")
                    .addItem("sku-1", "Monitor", 300.0, 1)
                    .addItem("sku-2", "Cable", 20.0, 2)
                    .build();

            // Method 1: placeOrder
            Order fulfilled = facade.placeOrder(order, true, 0.10, 0.10);

            assertThat(fulfilled.getStatus()).isEqualTo(OrderStatus.PAID);
            assertThat(fulfilled.getTotalPrice()).isEqualTo(302.94);
            assertThat(facade.getInventoryObserver().isOrderReserved("ord-facade-jv")).isTrue();
            assertThat(facade.getInventoryObserver().getReservedQuantity("sku-1")).isEqualTo(1);
            assertThat(facade.getInventoryObserver().getReservedQuantity("sku-2")).isEqualTo(2);
            assertThat(facade.getEmailObserver().getEmailsFor("buyer@example.com")).hasSize(1);

            // Method 2: cancelOrder
            boolean cancelled = facade.cancelOrder("ord-facade-jv");
            assertThat(cancelled).isTrue();
            assertThat(fulfilled.getStatus()).isEqualTo(OrderStatus.CANCELLED);
            assertThat(facade.getInventoryObserver().isOrderReserved("ord-facade-jv")).isFalse();
            assertThat(facade.getEmailObserver().getEmailsFor("buyer@example.com")).hasSize(2);
        }
    }
}
