package kz.iitu.springlab.security;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;

import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicLong;

/**
 * Task 3: Wait elsewhere: @Scheduled.
 * Individual Variant 2: expired token purge, fixedDelay 60 s.
 * Uses fixedDelay for database-touching background jobs.
 */
@Component
public class TokenPurgeScheduler {

    private static final Logger log = LoggerFactory.getLogger(TokenPurgeScheduler.class);
    private final AtomicLong executionCounter = new AtomicLong();

    @Scheduled(fixedDelay = 60, timeUnit = TimeUnit.SECONDS)
    public void purgeExpiredTokens() {
        long runNumber = executionCounter.incrementAndGet();
        // Simulates inspecting database/token-store and clearing expired authentication tokens
        log.info("Purged expired security tokens: run #{} (thread {})",
                runNumber, Thread.currentThread().getName());
    }

    public long getExecutionCount() {
        return executionCounter.get();
    }
}
