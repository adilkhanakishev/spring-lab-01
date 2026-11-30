package kz.iitu.springlab.web;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;

import java.util.Map;

/**
 * Task 4: Make waiting cheap: virtual threads.
 * Individual Variant 2: delay = 250 ms.
 * Echoes the current thread so we can visually observe platform vs virtual thread handling.
 */
@RestController
public class SlowController {

    @GetMapping("/api/slow")
    public Map<String, Object> slow() throws InterruptedException {
        Thread.sleep(250); // Variant 2: 250 ms delay
        return Map.of(
                "ok", true,
                "thread", Thread.currentThread().toString()
        );
    }
}
