package com.designpattern.patterns.idiomatic;

import java.util.Locale;

/**
 * Idiomatic Java 21 Pattern Matching with Sealed Interfaces and Records.
 * Demonstrates exhaustive pattern matching, record deconstruction, and guarded patterns (when clauses).
 */
public class RecordPatternMatching {

    public sealed interface PaymentMethod permits CreditCard, BankTransfer, Crypto, Cash {}

    public record CreditCard(String cardNumber, String holder, int expiryYear) implements PaymentMethod {}
    public record BankTransfer(String iban, String bic) implements PaymentMethod {}
    public record Crypto(String walletAddress, String network) implements PaymentMethod {}
    public record Cash(double amountReceived) implements PaymentMethod {}

    public sealed interface OrderStatus permits Placed, Shipped, Delivered, Cancelled {}

    public record Placed(String orderId, double totalAmount) implements OrderStatus {}
    public record Shipped(String orderId, String trackingNumber, String carrier) implements OrderStatus {}
    public record Delivered(String orderId, long timestampEpochMs) implements OrderStatus {}
    public record Cancelled(String orderId, String reason) implements OrderStatus {}

    /**
     * Pattern matches payment method and deconstructs records directly in the switch case.
     */
    public static String formatPayment(PaymentMethod method) {
        return switch (method) {
            case CreditCard(String num, String holder, int year) -> {
                String last4 = num.length() > 4 ? num.substring(num.length() - 4) : num;
                yield "CreditCard ending in " + last4 + " for " + holder + " (exp: " + year + ")";
            }
            case BankTransfer(String iban, String bic) ->
                "BankTransfer to " + iban + " (BIC: " + bic + ")";
            case Crypto(String addr, String net) ->
                "Crypto on " + net + " to " + addr;
            case Cash(double amount) ->
                String.format(Locale.US, "Cash payment of $%.2f", amount);
        };
    }

    /**
     * Pattern matching with guarded patterns (when expression).
     */
    public static String describeOrderStatus(OrderStatus status) {
        return switch (status) {
            case Placed(String id, double total) when total >= 1000.0 ->
                "High-value order " + id + " placed ($" + total + ")";
            case Placed(String id, double total) ->
                "Standard order " + id + " placed ($" + total + ")";
            case Shipped(String id, String tracking, String carrier) ->
                "Order " + id + " shipped via " + carrier + " [" + tracking + "]";
            case Delivered(String id, long ts) ->
                "Order " + id + " delivered at " + ts;
            case Cancelled(String id, String reason) ->
                "Order " + id + " cancelled: " + reason;
        };
    }

    /**
     * Calculates fee based on payment method and transaction amount.
     */
    public static double calculateTransactionFee(PaymentMethod method, double amount) {
        return switch (method) {
            case CreditCard(String ignoredNum, String ignoredHolder, int ignoredYear) -> amount * 0.025;
            case BankTransfer(String ignoredIban, String ignoredBic) -> 0.50;
            case Crypto(String ignoredAddr, String net) -> "Ethereum".equalsIgnoreCase(net) ? 5.00 : 1.00;
            case Cash(double ignored) -> 0.0;
        };
    }
}
