package kz.iitu.springlab.catalog;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.scheduling.annotation.Async;
import org.springframework.stereotype.Service;

import java.time.Duration;
import java.util.concurrent.CompletableFuture;

/**
 * Task 2: Wait elsewhere: @Async.
 * Individual Variant 2: recommendation refresh.
 * Simulates a slow recommendation calculation off the web request thread.
 */
@Service
public class RecommendationService {

    private static final Logger log = LoggerFactory.getLogger(RecommendationService.class);

    @Async
    public CompletableFuture<Void> refreshRecommendations(long bookId) {
        log.info("Starting recommendation refresh for book {} on thread {}",
                bookId, Thread.currentThread().getName());
        try {
            Thread.sleep(Duration.ofSeconds(2).toMillis()); // 2-second simulation
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
        }
        log.info("Finished recommendation refresh for book {} on thread {}",
                bookId, Thread.currentThread().getName());
        return CompletableFuture.completedFuture(null);
    }

    /**
     * Self-invocation demonstration (breaks @Async on purpose):
     * Calling the @Async method directly from another method of the same class
     * bypasses the Spring AOP proxy, executing synchronously on the caller thread.
     */
    public CompletableFuture<Void> refreshRecommendationsSelfInvocation(long bookId) {
        log.info("Self-invocation: calling refreshRecommendations on caller thread {}",
                Thread.currentThread().getName());
        return refreshRecommendations(bookId);
    }
}
