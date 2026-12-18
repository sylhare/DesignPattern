package com.designpattern.synergies.order_fulfillment;

public interface OrderCommand {
    boolean execute();

    boolean undo();
}
