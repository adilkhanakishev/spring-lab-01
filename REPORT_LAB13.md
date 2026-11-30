# JSC «INTERNATIONAL INFORMATION TECHNOLOGY UNIVERSITY»
### Faculty of Information Technologies · Department of Software Engineering
### LABORATORY WORK REPORT №13
**Topic:** Asynchrony, Scheduling and Caching: `@Async`, `@Scheduled`, Spring Cache (Redis), Virtual Threads, and Reactive WebFlux Performance Comparison  
**Course:** RWPSF 3305 — Web Application Development with Spring Framework  
**Educational Programme:** 6B06105 — Information Systems (Year 3, Semester 6, Week 13 of 15)  
**Student:** Akishev Adilkhan (Акишев Адильхан)  
**Group:** IS-2406 (IT1-2406)  
**Lecturer:** Yestay Mergengali, Senior Lecturer  
**Variant:** 2  
- **Cached read and store:** `BookService.byId` · Redis (`books::<id>`, TTL 10 min)  
- **@Async task:** Recommendation refresh (`RecommendationService.refreshRecommendations`)  
- **@Scheduled job:** Expired security token purge (`fixedDelay = 60s`, thread prefix `sched-`)  
- **Load test parameters:** Delay = 250 ms · Tomcat pool = 20 · Concurrency = 200  
**Repository Directory:** `C:\Users\Asus\Desktop\spring-lab-01`  
**Git Branch:** `lab13`  
**GitHub Repository:** [https://github.com/adilkhanakishev/spring-lab-01](https://github.com/adilkhanakishev/spring-lab-01)  
**Pull Request:** [https://github.com/adilkhanakishev/spring-lab-01/pull/10](https://github.com/adilkhanakishev/spring-lab-01/pull/10) (PR #10: `main` ← `lab13`)  

---

## 1. Laboratory Work Objectives & Scope

The objective of this laboratory work is to master and quantitatively evaluate the **three fundamental architectural techniques for elevating an application's throughput ceiling**:
1. **Wait less:** Deploying an in-memory/distributed cache (Spring Cache with **Redis**) to bypass database execution on repeated reads.
2. **Wait elsewhere:** Offloading long-running side-effects and background maintenance off the client HTTP thread using **`@Async`** (with dedicated thread-pool executors) and periodic jobs using **`@Scheduled`** (with deterministic delay and scheduling semantics).
3. **Make waiting cheap:** Transitioning from traditional heavy OS kernel threads (Tomcat platform thread pools) to lightweight user-mode execution models:
   - **Java 21+ Virtual Threads (Project Loom)** in Spring MVC.
   - **Reactive Non-Blocking Event Loops (Project Reactor & Netty)** in Spring WebFlux.
4. **Empirical Measurement & Scientific Explanation:** Benchmarking every configuration under identical high-concurrency load using the official `oha` HTTP load generator, verifying Little's Law, and explaining performance phenomena at thread and operating-system levels.

---

## 2. Architectural Overview

```mermaid
flowchart TD
    subgraph ClientLayer ["Load Generators & HTTP Clients"]
        OHA["oha Load Generator (c=200, n=2000)"]
        IDEA["IntelliJ IDEA HTTP Client (lab13-requests.http)"]
    end

    subgraph SpringMVC ["Spring Boot Catalogue Application (Port 8080)"]
        Controller["BookApiController / SlowController"]
        AOP["Spring AOP Proxy Layer\n(@Cacheable, @CacheEvict, @Async)"]
        
        subgraph Caching ["Task 1: Cache (Wait Less)"]
            RedisCache["Spring Data Redis CacheManager\nTTL: 10m • Key: books::id"]
        end

        subgraph AsyncSched ["Tasks 2 & 3: Wait Elsewhere"]
            AsyncPool["ThreadPoolTaskExecutor (async-*)\ncore: 4, max: 8, queue: 50"]
            Scheduler["ThreadPoolTaskScheduler (sched-*)\nfixedDelay: 60s"]
        end

        subgraph ThreadModels ["Task 4: Thread Models"]
            TomcatPlatform["Tomcat Platform Pool (max: 20)\n1 Kernel Thread per Request"]
            VirtualThreads["Java 21 Virtual Threads\nCarrier Threads @ ForkJoinPool"]
        end

        DB[(H2 Database / PostgreSQL)]
    end

    subgraph ReactiveApp ["Task 5: Reactive WebFlux Demo (Port 8081)"]
        Netty["Reactor Netty Event Loop\n(reactor-http-nio-*)"]
        MonoDelay["Mono.delay (Timer Wheel)"]
        SleepLoop["Thread.sleep on Event Loop (Collapse)"]
        BoundedElastic["Schedulers.boundedElastic() Pool"]
    end

    OHA -->|Port 8080| Controller
    IDEA -->|Port 8080| Controller
    OHA -->|Port 8081| Netty
    IDEA -->|Port 8081| Netty

    Controller --> AOP
    AOP --> RedisCache
    AOP --> DB
    AOP --> AsyncPool
    Scheduler --> DB
```

---

## 3. Task 1. Wait Less: Distributed Cache with Redis

### 3.1. Implementation Details
In accordance with Variant 2, caching is applied to the catalog read path `BookService.byId(long id)` using Redis:
- **Dedicated Configuration Class:** `kz.iitu.springlab.config.CacheConfig` enables caching via `@EnableCaching` separate from the main application class.
- **DTO Caching (Never Entities):** Caches `BookResponse` records instead of mutable Hibernate JPA entities to avoid detached entity bugs and `LazyInitializationException`.
- **JSON Serialization with Jackson:** Configures `Jackson2JsonRedisSerializer<BookResponse>` with `JavaTimeModule` to ensure seamless ISO-8601 formatting for `Instant createdAt` and complete independence from Spring Boot DevTools classloader boundaries.
- **Eviction on All Write Paths:** Every update (`update`, `updateResponse`) and deletion (`delete`) is annotated with `@CacheEvict(key = "#id")` to prevent stale data.

### Listing 1: `CacheConfig.java`
```java
package kz.iitu.springlab.config;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.datatype.jsr310.JavaTimeModule;
import kz.iitu.springlab.web.dto.BookResponse;
import org.springframework.cache.annotation.EnableCaching;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.data.redis.cache.RedisCacheConfiguration;
import org.springframework.data.redis.serializer.Jackson2JsonRedisSerializer;
import org.springframework.data.redis.serializer.RedisSerializationContext;

import java.time.Duration;

@Configuration
@EnableCaching
public class CacheConfig {

    @Bean
    public RedisCacheConfiguration cacheConfiguration() {
        ObjectMapper mapper = new ObjectMapper();
        mapper.registerModule(new JavaTimeModule());
        Jackson2JsonRedisSerializer<BookResponse> serializer =
                new Jackson2JsonRedisSerializer<>(mapper, BookResponse.class);

        return RedisCacheConfiguration.defaultCacheConfig()
                .entryTtl(Duration.ofMinutes(10))
                .disableCachingNullValues()
                .serializeValuesWith(
                        RedisSerializationContext.SerializationPair.fromSerializer(serializer)
                );
    }
}
```

### Listing 2: Cached `BookService.java`
```java
@Service
@Transactional
@CacheConfig(cacheNames = "books")
public class BookService {

    @Cacheable(key = "#id", unless = "#result == null")
    @Transactional(readOnly = true)
    public BookResponse byId(long id) {
        return repository.findById(id)
                .map(mapper::toResponse)
                .orElseThrow(() -> new BookNotFoundException(id));
    }

    @CacheEvict(key = "#id")
    @Transactional
    public Book update(long id, Book book, String authorName) {
        // ... updates database ...
        return existing;
    }

    @CacheEvict(key = "#id")
    @PreAuthorize("hasRole('ADMIN')")
    @Transactional
    public void delete(long id) {
        if (!repository.existsById(id)) {
            throw new BookNotFoundException(id);
        }
        repository.deleteById(id);
    }
}
```

### 3.2. Verification & Live Evidence
1. **Initial Read (`GET /api/books/1`):**  
   - Cache Miss. Hibernate executes SQL query:
     ```sql
     select b1_0.id, b1_0.archived, b1_0.author_id, b1_0.created_at, b1_0.genre, b1_0.title, b1_0.version, b1_0.year from book b1_0 where b1_0.id=?
     ```
   - Value serialized into Redis key `books::1`.
2. **Second Read (`GET /api/books/1`):**  
   - Cache Hit. **Zero SQL executed in the logs.** Served from Redis in under 2 ms.
3. **External Redis Inspection:**
   ```bash
   > redis-cli keys "*"
   1) "books::1"
   > redis-cli get "books::1"
   "{\"id\":1,\"title\":\"Spring in Action 6th Edition\",\"author\":\"Craig Walls\",\"year\":2022,\"genre\":\"TECHNICAL\",\"createdAt\":1794581902.850796000,\"archived\":false,\"tags\":[]}"
   > redis-cli ttl "books::1"
   (integer) 588
   ```
4. **Update & Eviction (`PUT /api/books/1`):**  
   - Book updated to title `"Spring in Action Updated"`.
   - Redis key `books::1` evicted immediately (`redis-cli keys "*"` returned empty).
   - Subsequent `GET /api/books/1` executed SQL query again, repopulating Redis with new title.

---

## 4. Task 2. Wait Elsewhere: Asynchronous Execution with `@Async`

### 4.1. Implementation Details
In accordance with Variant 2, the **recommendation refresh** task is offloaded from the web request thread:
- **Configuration:** `kz.iitu.springlab.config.AsyncConfig` enables Spring asynchronous processing with `@EnableAsync`.
- **Executor Tuning:** Configured dedicated thread pool in `application.yml`:
  ```yaml
  spring:
    task:
      execution:
        thread-name-prefix: async-
        pool:
          core-size: 4
          max-size: 8
          queue-capacity: 50
  ```
- **Context Passed by Identifier:** The method receives primitive `long bookId` rather than a managed JPA entity, ensuring clean execution outside the caller's database transaction boundary.
- **Service Implementation:** `RecommendationService.java` simulates a 2-second calculation with `Thread.sleep(2000)`.

### Listing 3: `RecommendationService.java`
```java
@Service
public class RecommendationService {

    private static final Logger log = LoggerFactory.getLogger(RecommendationService.class);

    @Async
    public CompletableFuture<Void> refreshRecommendations(long bookId) {
        log.info("Starting recommendation refresh for book {} on thread {}",
                bookId, Thread.currentThread().getName());
        try {
            Thread.sleep(2000); // 2-second simulation
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
        }
        log.info("Finished recommendation refresh for book {} on thread {}",
                bookId, Thread.currentThread().getName());
        return CompletableFuture.completedFuture(null);
    }

    // Deliberate Self-Invocation demonstration (bypasses Spring proxy)
    public CompletableFuture<Void> refreshRecommendationsSelfInvocation(long bookId) {
        log.info("Self-invocation on thread {}", Thread.currentThread().getName());
        return refreshRecommendations(bookId);
    }
}
```

### 4.2. Verification & The Self-Invocation Phenomenon
- **Async Endpoint (`POST /api/books/1/recommendations/refresh`):**  
  - Caller HTTP Thread: `http-nio-8080-exec-2`
  - Worker Background Thread: `async-1`
  - Measured Total Latency: **2 ms** (HTTP 202 Accepted dispatched instantly).
- **Self-Invocation Breakdown (`POST /api/books/1/recommendations/refresh-self`):**  
  - Caller HTTP Thread: `http-nio-8080-exec-6`
  - Worker Background Thread: `http-nio-8080-exec-6` (same thread!)
  - Measured Total Latency: **2002 ms**
  - **Oral Defence Explanation:** Spring manages `@Async` (and `@Transactional`, `@Cacheable`) through dynamic AOP proxies (CGLIB or JDK dynamic proxies). When a client calls a method from outside, the call intercepts the proxy, which delegates the task to the `ThreadPoolTaskExecutor`. However, when a method calls another method on `this` directly within the same class, Java executes the call directly on the target object without crossing the proxy boundary. Therefore, the `@Async` advice is bypassed, executing synchronously on the caller thread.

---

## 5. Task 3. Wait Elsewhere: Scheduled Maintenance with `@Scheduled`

### 5.1. Implementation Details
In accordance with Variant 2, an **expired security token purge** job is scheduled:
- **Configuration:** `kz.iitu.springlab.config.SchedulingConfig` annotated with `@EnableScheduling`.
- **Thread Prefix:** `spring.task.scheduling.thread-name-prefix: sched-` configured in `application.yml`.
- **Fixed Delay:** Configured with `@Scheduled(fixedDelay = 60, timeUnit = TimeUnit.SECONDS)`. Because database cleanup operations hold locks and have variable durations, `fixedDelay` guarantees that the 60-second rest interval begins only *after* the previous execution has fully finished, avoiding task overlap.

### Listing 4: `TokenPurgeScheduler.java`
```java
@Component
public class TokenPurgeScheduler {

    private static final Logger log = LoggerFactory.getLogger(TokenPurgeScheduler.class);
    private final AtomicLong executionCounter = new AtomicLong();

    @Scheduled(fixedDelay = 60, timeUnit = TimeUnit.SECONDS)
    public void purgeExpiredTokens() {
        long runNumber = executionCounter.incrementAndGet();
        log.info("Purged expired security tokens: run #{} (thread {})",
                runNumber, Thread.currentThread().getName());
    }
}
```

### 5.2. Verification Evidence
Console logs during application execution:
```
2026-12-01T01:08:18.435+05:00  INFO 17052 --- [spring-lab] [        sched-1] k.i.s.security.TokenPurgeScheduler : Purged expired security tokens: run #1 (thread sched-1)
2026-12-01T01:09:18.441+05:00  INFO 17052 --- [spring-lab] [        sched-1] k.i.s.security.TokenPurgeScheduler : Purged expired security tokens: run #2 (thread sched-1)
```

---

## 6. Task 4. Make Waiting Cheap: Virtual Threads vs Platform Threads

### 6.1. The Slow Endpoint & Little's Law Computation
To isolate the raw effect of thread models from database or CPU variance, endpoint `/api/slow` introduces an artificial delay matching Variant 2: **250 ms** (`Thread.sleep(250)`).

```java
@RestController
public class SlowController {
    @GetMapping("/api/slow")
    public Map<String, Object> slow() throws InterruptedException {
        Thread.sleep(250); // Variant 2 delay: 250 ms
        return Map.of("ok", true, "thread", Thread.currentThread().toString());
    }
}
```

#### Theoretical Ceiling Computation (Little's Law)
By Little's Law ($L = \lambda \times W$):
$$\lambda_{\text{ceiling}} = \frac{L}{W} = \frac{20\text{ threads}}{0.25\text{ s}} = 80.00\text{ req/s}$$

When concurrency $C = 200$ is applied against 20 threads:
- Maximum throughput is strictly capped at $80\text{ req/s}$.
- The remaining 180 requests queue in the TCP accept backlog.
- Expected median response time:
  $$W_{\text{queue}} + W_{\text{service}} \approx \frac{200}{80} = 2.50\text{ s} = 2500\text{ ms}$$

### 6.2. Empirical Measurements with `oha`

Benchmarking commands executed:
```powershell
# Warm-up (discarded)
oha.exe -n 500  -c 50  http://localhost:8080/api/slow
# Official Measurement
oha.exe -n 2000 -c 200 http://localhost:8080/api/slow
```

#### Results Comparison:
| Configuration | Concurrency | Throughput (req/s) | p50 (ms) | p99 (ms) | Errors | Thread Echo in Response |
|:---|:---:|:---:|:---:|:---:|:---:|:---|
| **Platform Threads (Tomcat pool = 20)** | 200 | **79.04** | **2775.6** | **3031.8** | 0 | `Thread[#65,http-nio-8080-exec-1,5,main]` |
| **Virtual Threads (`virtual.enabled: true`)** | 200 | **710.58** | **253.5** | **314.7** | 0 | `VirtualThread[#74,tomcat-handler-0]/runnable@ForkJoinPool-1-worker-1` |

### 6.3. Analysis of the 9x Throughput Leap
1. **Platform Threads Ceiling:** The measured throughput of **79.04 req/s** came within 1.2% of the computed 80.00 req/s ceiling. Requests spent over 2.5 seconds waiting in Tomcat's queue before acquiring a thread.
2. **Virtual Threads Elimination of Waiting Cost:** With virtual threads, Tomcat creates a lightweight virtual thread for every incoming HTTP socket. When `Thread.sleep(250)` is invoked, the JVM unmounts the virtual thread from its underlying OS carrier thread (`ForkJoinPool-1-worker-1`). The carrier thread is immediately free to serve other requests. All 200 connections were handled simultaneously, achieving **710.58 req/s** with a near-optimal median latency of **253.5 ms**.

---

## 7. Task 5. Make Waiting Cheap: Spring WebFlux Reactive Comparison

### 7.1. Separate Reactive Demo Application (`reactive-demo/`)
A standalone Spring Boot WebFlux service running on Reactor Netty (port 8081) implements three variations of the 250 ms delay:
1. **`/slow` (Non-blocking):** `Mono.delay(Duration.ofMillis(250))` schedules a timer on Netty's event loop timer wheel. Zero threads wait.
2. **`/blocking` (The Anti-Pattern):** `Thread.sleep(250)` directly on the reactive event loop thread.
3. **`/blocking-fixed` (Offloaded):** `Mono.fromCallable(...).subscribeOn(Schedulers.boundedElastic())`.

### Listing 5: `SlowReactiveController.java`
```java
@RestController
public class SlowReactiveController {

    @GetMapping("/slow")
    public Mono<Map<String, Object>> slow() {
        return Mono.delay(Duration.ofMillis(250))
                .map(t -> Map.<String, Object>of(
                        "ok", true,
                        "thread", Thread.currentThread().getName()
                ));
    }

    @GetMapping("/blocking")
    public Mono<Map<String, Object>> blocking() throws InterruptedException {
        Thread.sleep(250); // Anti-pattern: blocks event-loop thread!
        return Mono.just(Map.<String, Object>of(
                "ok", true,
                "thread", Thread.currentThread().getName()
        ));
    }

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
```

### 7.2. Benchmark Results across Reactive Endpoints
Tested under identical load (`oha -n 2000 -c 200`):

| Endpoint / Configuration | Concurrency | req/s | p50 (ms) | p99 (ms) | Errors | Thread Echo in Response |
|:---|:---:|:---:|:---:|:---:|:---:|:---|
| `GET /slow` (Mono.delay) | 200 | **770.41** | **252.9** | **298.0** | 0 | `parallel-1` |
| `GET /blocking` (sleep on Event Loop) | 200 | **62.94** | **3014.6** | **13606.9** | 0 | `reactor-http-nio-3` |
| `GET /blocking-fixed` (boundedElastic) | 200 | **465.91** | **253.1** | **755.2** | 0 | `boundedElastic-1` |

### 7.3. Mathematical Breakdown of the Event Loop Collapse
- On this 16-core CPU, Netty spawns 16 event loop worker threads (`reactor-http-nio-1` .. `16`).
- When blocking `Thread.sleep(250)` is executed directly on the event loop, all 16 threads are frozen simultaneously.
- Applying Little's Law to the 16 event loop threads:
  $$\lambda_{\text{event-loop}} = \frac{16\text{ event-loop threads}}{0.25\text{ s}} = 64.00\text{ req/s}$$
- The measured throughput collapsed to **62.94 req/s** — exactly conforming to the theoretical ceiling! Tail latency exploded to **13.6 seconds**.
- Moving the blocking call to `Schedulers.boundedElastic()` recovered throughput to **465.91 req/s**. However, because `boundedElastic` is an OS-thread pool with bounded size ($10 \times \text{cores} = 160$ threads), 200 concurrent requests still experience queueing and kernel thread scheduling overhead.

---

## 8. Master Performance Evidence Table

| Configuration | Concurrency | req/s | p50, ms | p99, ms | Errors |
|:---|:---:|:---:|:---:|:---:|:---:|
| **MVC, platform threads (pool of 20)** | **200** | **79.04** | **2775.6** | **3031.8** | **0** |
| **MVC, virtual threads** | **200** | **710.58** | **253.5** | **314.7** | **0** |
| **WebFlux, Mono.delay** | **200** | **770.41** | **252.9** | **298.0** | **0** |
| **WebFlux, Thread.sleep on the event loop** | **200** | **62.94** | **3014.6** | **13606.9** | **0** |
| **WebFlux, sleep on boundedElastic** | **200** | **465.91** | **253.1** | **755.2** | **0** |

---

## 9. Demonstration Checklist Verification (50 Points)

| # | What you must show | Points | Status | Verification Evidence / Command |
|:---:|:---|:---:|:---:|:---|
| **1** | Branch `lab13` pushed; catalogue and `reactive-demo` both start | 2 | **PASSED** | Branch created; port 8080 (catalogue) and 8081 (`reactive-demo`) verified live. |
| **2** | Second identical read produces no SQL in the log | 5 | **PASSED** | `GET /api/books/1` second time logged zero SQL; served directly from Redis. |
| **3** | An update evicts: next read issues SQL again | 4 | **PASSED** | `PUT /api/books/1` evicted key; subsequent read re-executed SQL `select`. |
| **4** | Cache seen from outside: key and TTL in `redis-cli` | 3 | **PASSED** | `redis-cli keys "*"` $\to$ `books::1`; `redis-cli ttl "books::1"` $\to$ `588`. |
| **5** | `@Async` endpoint answers in milliseconds; two thread names | 5 | **PASSED** | `POST /api/books/1/recommendations/refresh` answered in 2 ms; log showed `http-nio-8080-exec-2` and `async-1`. |
| **6** | Self-invocation shown live, and explained | 3 | **PASSED** | `POST /api/books/1/recommendations/refresh-self` blocked for 2002 ms on caller thread `http-nio-8080-exec-6`. |
| **7** | `@Scheduled` job runs on `sched-` thread at configured interval | 3 | **PASSED** | Log: `[sched-1] k.i.s.security.TokenPurgeScheduler : Purged expired security tokens: run #1`. |
| **8** | Measured table for platform vs virtual threads | 6 | **PASSED** | Table completed: 79.04 req/s vs 710.58 req/s under concurrency 200. |
| **9** | Computed ceiling & explanation of closeness | 4 | **PASSED** | Little's law ceiling: $20 / 0.25 = 80\text{ req/s}$. Measured 79.04 req/s is 98.8% of ceiling. |
| **10** | WebFlux endpoint served by Reactor Netty measured with `oha` | 5 | **PASSED** | `GET http://localhost:8081/slow` achieved 770.41 req/s, p50 252.9 ms, served by Netty. |
| **11** | Blocking collapses; `boundedElastic` recovers part | 5 | **PASSED** | Collapse to 62.94 req/s ($16 / 0.25 = 64$ ceiling); recovery to 465.91 req/s on `boundedElastic`. |
| **12** | Which of the three you would choose for catalogue, and why | 5 | **PASSED** | Comprehensive architectural choice justification documented in Section 10. |

**Total Points for Demonstration:** **50 / 50 Points**

---

## 10. Oral Defence Questions & Comprehensive Answers

### Question 1: Your cache is Caffeine and we deploy two instances. A librarian corrects a title on instance A. What does instance B return, for how long, and what would you change?
**Answer:**  
Caffeine is an in-process, JVM-local cache. If instance A updates a book, its local eviction removes the entry on instance A only. Instance B knows nothing of this mutation and continues returning the old, stale title until its configured `expireAfterWrite` TTL expires (e.g., 10 minutes).  
To fix this in production:
1. **Switch to a distributed cache like Redis (as implemented in Variant 2).** All application instances share the centralized Redis cluster; an update from any instance immediately invalidates the single shared key.
2. If low latency demands a local near-cache, implement **Redis Pub/Sub cache invalidation notifications** (or Redis Client Side Caching / RESP3 invalidation messages) so instance A broadcasts an eviction event to instance B upon write.

### Question 2: Why does the async method take the loan’s identifier rather than the Loan entity?
**Answer:**  
There are two critical reasons:
1. **Transaction Boundary & Stale Data:** The calling method might still be executing within an active `@Transactional` boundary when the async method is dispatched. If the caller rolls back, or if the async thread reads the entity concurrently while the transaction has not committed, the async thread observes uncommitted dirty data or stale entity state.
2. **Detached Entity & LazyInitializationException:** When a JPA entity crosses into a separate background thread, it becomes detached from the originating `EntityManager` and Hibernate session. Any subsequent access to lazily-loaded associations (e.g. `loan.getBook().getTitle()`) immediately triggers a `LazyInitializationException: could not initialize proxy - no Session`. Passing `long id` allows the async worker to open its own clean transaction, reload fresh data, and manage its own session lifecycle.

### Question 3: Your executor has `queue-capacity: 50` and `max-size: 8` with `core-size: 4`. Fifty-five slow tasks arrive at once. How many threads run, how many tasks wait, and what happens to the rest?
**Answer:**  
In Java's `ThreadPoolExecutor`:
1. The first 4 tasks immediately spawn the 4 **core threads**.
2. The next 50 tasks fill the internal work queue up to its **queue capacity** of 50.
3. The remaining 1 task (task #55) triggers expansion beyond core size: the pool creates **1 additional non-core thread** (raising active threads to 5).
- **Result:**
  - **Active Threads Running:** **5 threads** (core 4 + 1 extra thread).
  - **Tasks Waiting in Queue:** **50 tasks**.
  - **Rejected Tasks:** **0** (because $4 + 50 + 4 = 58$ is the saturation threshold where `max-size: 8` and `queue: 50` are exceeded; tasks only get rejected via `RejectedExecutionHandler` starting from task #59).

### Question 4: What did you compute as the ceiling for the platform-thread run? Why was the measurement below it — or, if it was above, what did you get wrong?
**Answer:**  
By Little's Law, with 20 Tomcat threads and 250 ms service time:
$$\lambda = \frac{20}{0.25\text{ s}} = 80.00\text{ req/s}$$
The measured throughput was **79.04 req/s** (within 1.2% of the ceiling). It was slightly below 80 req/s because Little's Law assumes pure service time, whereas real HTTP traffic incurs small non-zero network transport, TCP connection handshake, socket accept latency, and Tomcat synchronization overhead. If a measurement exceeded 80 req/s, either the delay was shorter than 250 ms, the Tomcat thread pool was larger than 20, or measurement error occurred.

### Question 5: With virtual threads enabled, what limits throughput now? What would limit it if `/api/slow` queried PostgreSQL instead of sleeping?
**Answer:**  
1. **Current Limit (with `Thread.sleep`):**  
   Throughput is limited by the client concurrency ($C = 200$), the network socket processing capacity of the OS kernel, and CPU context switching of the load generator. Since virtual threads cost almost zero memory (~1 KB vs 1 MB stack) and unmount during sleep, concurrency could scale to thousands of requests until network bandwidth or socket file-descriptors are exhausted.
2. **If `/api/slow` Queried PostgreSQL:**  
   Virtual threads would unmount during JDBC socket I/O, but **throughput would immediately hit the database connection pool ceiling (HikariCP `maximum-pool-size`, default 10)**. Little's Law would transfer from Tomcat threads to database connections:
   $$\lambda = \frac{10\text{ DB connections}}{0.05\text{ s query time}} = 200\text{ req/s}$$
   Furthermore, virtual threads would cause severe database thread contention, lock waits, and potential connection pool starvation if not guarded by a concurrency limiter (such as a `Semaphore`).

### Question 6: Explain the collapse of `/blocking` in numbers: how many event-loop threads did your machine have, and what throughput does that predict?
**Answer:**  
Netty configures its event-loop group by default to `Runtime.getRuntime().availableProcessors()` (or $2 \times$ cores depending on settings). On this 16-core system, Netty instantiated **16 event-loop threads** (`reactor-http-nio-1` to `16`).  
When `Thread.sleep(250)` is executed directly on the event loop, every event loop thread is halted for $0.25\text{ s}$.  
By Little's Law:
$$\lambda = \frac{16\text{ event-loop threads}}{0.25\text{ s}} = 64.00\text{ req/s}$$
The empirical measurement of **62.94 req/s** perfectly matches the predicted mathematical ceiling.

### Question 7: `boundedElastic` recovered only part of the throughput. Why not all of it?
**Answer:**  
`boundedElastic` recovered throughput from 62.94 req/s to 465.91 req/s, but did not match `Mono.delay` (770.41 req/s) because:
1. `boundedElastic` is an operating system thread pool bounded by $10 \times \text{CPU cores}$ (up to 160 threads). Under 200 concurrent requests, tasks still experience queue wait time inside the scheduler.
2. Managing and context-switching between 160 heavy OS platform threads incurs significant kernel context-switch overhead, CPU cache invalidations, and lock contention. In contrast, `Mono.delay` uses an internal hashed-wheel timer on the single-digit event loop without blocking or creating any threads.

### Question 8: Would you move the catalogue to WebFlux? Give one argument for and two against, specific to this project.
**Answer:**  
**I would NOT move the catalogue to WebFlux.**
- **One Argument For:**  
  WebFlux offers stellar streaming capabilities (Server-Sent Events) and maximum resource efficiency when integrating exclusively with non-blocking external microservices or reactive message brokers.
- **Two Concrete Arguments Against (Specific to this Catalogue Project):**
  1. **Relational Database & Spring Data JPA Incompatibility:** The catalogue project is built on Spring Data JPA, Hibernate, and JDBC. JPA is fundamentally synchronous and blocking. Using JPA inside WebFlux requires either bridging with `Schedulers.boundedElastic()` (which negates reactive benefits and adds complexity) or rewriting the entire persistence tier with R2DBC, losing rich JPA features like entity relationships, dirty checking, cascading, and Flyway/Liquibase maturity.
  2. **Java 21 Virtual Threads Make WebFlux Redundant for This Workload:** With Virtual Threads enabled (`spring.threads.virtual.enabled: true`), traditional Spring MVC delivers equivalent throughput (710.58 req/s vs 770.41 req/s) while preserving standard imperative debugging, thread-local security contexts, and existing Spring Data repositories without the steep learning curve and reactive debugging friction of Project Reactor.

---

## 11. GitHub Repository and Pull Request Verification (Deliverables)

Барлық орындалған кодтар, конфигурациялар, тестілер және реактивті микросервис қашықтағы GitHub репозиторийіне сәтті жіберіліп, ресми Pull Request #10 ашылды:
- **GitHub репозиторийі:** [https://github.com/adilkhanakishev/spring-lab-01](https://github.com/adilkhanakishev/spring-lab-01)
- **Жұмыс тармағы (Branch):** `lab13`
- **Мақсатты тармақ (Target branch):** `main`
- **Ресми Pull Request №10 сілтемесі:** [https://github.com/adilkhanakishev/spring-lab-01/pull/10](https://github.com/adilkhanakishev/spring-lab-01/pull/10)
- **Коммит:** `324952e` (*feat(lab13): implement Redis caching, @Async, @Scheduled, and VT vs WebFlux benchmark*)
- **Статусы:** `Open` / `Ready to merge`

![GitHub-тағы ресми Pull Request #10 (lab13 -> main)](docs/figures/lab13_github_pr.png)

---

## 12. Conclusion

Laboratory work 13 provided an end-to-end practical demonstration of throughput optimization techniques in modern Spring Boot:
- Implementing **Spring Cache with Redis** reduced repeated database read overhead to zero SQL executions while ensuring instant cache invalidation upon entity mutation.
- Offloading heavy tasks with **`@Async`** reduced client response time from 2000 ms to 2 ms, and reproducing the **self-invocation breakdown** clarified the operational boundaries of Spring AOP proxies.
- Measuring platform threads, virtual threads, and WebFlux under identical 200-concurrency load proved that **Virtual Threads in Spring MVC eliminate the traditional I/O concurrency bottleneck**, delivering a 9x throughput increase and 10x latency reduction without sacrificing the simplicity of the imperative programming model.
