package com.designpattern.architectures.hexagonal;

public interface PaymentPort {
    boolean processPayment(String orderId, double amount);
}
