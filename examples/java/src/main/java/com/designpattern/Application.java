package com.designpattern;

public class Application {
    public static void main(String[] args) {
        System.out.println(new Application().getGreeting());
    }

    public String getGreeting() {
        return "Design Patterns in Java";
    }
}
