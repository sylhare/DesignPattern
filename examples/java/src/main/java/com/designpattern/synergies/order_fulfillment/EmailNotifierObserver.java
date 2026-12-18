package com.designpattern.synergies.order_fulfillment;

import java.util.List;
import java.util.concurrent.CopyOnWriteArrayList;

public class EmailNotifierObserver implements OrderObserver {
    private final List<SentEmail> sentEmails = new CopyOnWriteArrayList<>();

    @Override
    public void onEvent(OrderEvent event) {
        if (event.type() == OrderEventType.ORDER_PLACED) {
            sentEmails.add(new SentEmail(
                    event.order().getCustomerEmail(),
                    "Order " + event.order().getId() + " Confirmation",
                    String.format("Your order for $%.2f has been confirmed.", event.order().getTotalPrice())
            ));
        } else if (event.type() == OrderEventType.ORDER_CANCELLED) {
            sentEmails.add(new SentEmail(
                    event.order().getCustomerEmail(),
                    "Order " + event.order().getId() + " Cancellation",
                    "Your order " + event.order().getId() + " has been cancelled."
            ));
        }
    }

    public List<SentEmail> getSentEmails() {
        return List.copyOf(sentEmails);
    }

    public List<SentEmail> getEmailsFor(String email) {
        return sentEmails.stream()
                .filter(e -> e.to().equals(email))
                .toList();
    }
}
