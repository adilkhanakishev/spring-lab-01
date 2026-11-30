package kz.iitu.reactive;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;
import reactor.core.publisher.Mono;
import reactor.core.scheduler.Schedulers;

import java.time.Duration;
import java.util.Map;

/**
 * Task 5: Make waiting cheap: a WebFlux endpoint.
 * Individual Variant 2: delay = 250 ms.
 */
@RestController
public class SlowReactiveController {

    /**
     * Non-blocking delay: timer ticks on event loop, zero threads blocked.
     */
    @GetMapping("/slow")
    public Mono<Map<String, Object>> slow() {
        return Mono.delay(Duration.ofMillis(250))
                .map(t -> Map.<String, Object>of(
                        "ok", true,
                        "thread", Thread.currentThread().getName()
                ));
    }

    /**
     * The anti-pattern / mistake: blocking Thread.sleep directly on the Netty event loop!
     * Pinches the small pool of event loop threads, causing severe throughput collapse.
     */
    @GetMapping("/blocking")
    public Mono<Map<String, Object>> blocking() throws InterruptedException {
        Thread.sleep(250); // blocks the event loop thread
        return Mono.just(Map.<String, Object>of(
                "ok", true,
                "thread", Thread.currentThread().getName()
        ));
    }

    /**
     * The fix: moving the blocking call off the event loop onto Schedulers.boundedElastic().
     */
    @GetMapping("/blocking-fixed")
    public Mono<Map<String, Object>> blockingFixed() {
        return Mono.fromCallable(() -> {
                    Thread.sleep(250);
                    return Map.<String, Object>of(
                            "ok", true,
                            "thread", Thread.currentThread().getName()
                    );
                })
                .subscribeOn(Schedulers.boundedElastic());
    }
}
