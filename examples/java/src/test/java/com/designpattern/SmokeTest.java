package com.designpattern;

import org.junit.jupiter.api.Test;
import static org.assertj.core.api.Assertions.assertThat;

class SmokeTest {
    @Test
    void smokeTest() {
        Application app = new Application();
        assertThat(app.getGreeting()).isEqualTo("Design Patterns in Java");
    }
}
