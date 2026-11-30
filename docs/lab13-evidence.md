# Laboratory Work 13 Evidence: Performance & Architecture Benchmarks

**Discipline:** Web Application Development with Spring Framework (RWPSF 3305)  
**Student:** Akishev Adilkhan (Акишев Адильхан)  
**Group:** IS-2406 (IT1-2406)  
**Variant:** 2  
- **Cached read and store:** `BookService.byId` · Redis (TTL: 10m, key: `books::<id>`)
- **@Async task:** Recommendation refresh (`RecommendationService.refreshRecommendations`)
- **@Scheduled job:** Expired security token purge (`fixedDelay = 60s`, thread prefix: `sched-`)
- **Load test parameters:** Delay = 250 ms · Tomcat pool = 20 · Concurrency = 200

---

## 1. Computed Throughput Ceiling (Little's Law)

According to **Little's Law**:
$$L = \lambda \times W \implies \lambda = \frac{L}{W}$$

Where:
- $L$ is the average number of requests actively in service (bounded by the worker thread pool size).
- $W$ is the average residence / service time (delay = $250\text{ ms} = 0.25\text{ s}$).
- $\lambda$ is the throughput ceiling in requests per second.

For **Spring MVC with Platform Threads (Tomcat pool of 20)**:
$$\lambda_{\text{ceiling}} = \frac{20\text{ threads}}{0.25\text{ s}} = 80.00\text{ req/s}$$

Under concurrency $C = 200$:
- At any instant, at most 20 requests are processed by Tomcat's OS thread pool.
- The remaining 180 requests must wait in Tomcat's connection / accept queue.
- Predicted average total response time:
  $$W_{\text{total}} \approx \frac{C}{\lambda} = \frac{200}{80} = 2.50\text{ s} = 2500\text{ ms}$$

---

## 2. Benchmark Measurement Results

All runs were measured under identical test conditions using the official `oha` load generator (`oha.exe` v1.17.0):
- **Warm-up:** `oha -n 500 -c 50 <URL>` (discarded)
- **Measurement:** `oha -n 2000 -c 200 <URL>`

| Configuration | Concurrency | req/s | p50, ms | p99, ms | Errors |
|:---|:---:|:---:|:---:|:---:|:---:|
| **MVC, platform threads (pool of 20)** | **200** | **79.04** | **2775.6** | **3031.8** | **0** |
| **MVC, virtual threads** | **200** | **710.58** | **253.5** | **314.7** | **0** |
| **WebFlux, Mono.delay** | **200** | **770.41** | **252.9** | **298.0** | **0** |
| **WebFlux, Thread.sleep on the event loop** | **200** | **62.94** | **3014.6** | **13606.9** | **0** |
| **WebFlux, sleep on boundedElastic** | **200** | **465.91** | **253.1** | **755.2** | **0** |

---

## 3. Five Explanatory Deductions (Little's Law & Architecture)

1. **Platform Thread Ceiling Agreement:**  
   The measured throughput of **79.04 req/s** for Tomcat's platform thread pool of 20 closely matches the theoretical ceiling of **80.00 req/s** calculated from Little's Law ($20 / 0.25\text{ s} = 80\text{ req/s}$, an accuracy of 98.8%). The slight shortfall is accounted for by HTTP TCP handshake latency and Tomcat accept-queue synchronization overhead.

2. **Queueing Latency Exploded Under Platform Threads:**  
   Because only 20 threads were available to serve 200 concurrent clients, 180 requests waited in line on every wave. This drove median latency ($p50$) to **2775.6 ms** (~2.78 s) and $p99$ to **3031.8 ms**, exactly mirroring the queuing formula $W_{\text{total}} \approx 200 / 79.04 \approx 2.53\text{ s}$.

3. **Virtual Threads Breakthrough:**  
   Enabling `spring.threads.virtual.enabled: true` decouples the concurrency ceiling from Tomcat's 20 OS platform threads. Virtual threads are mounted onto underlying carrier threads from `ForkJoinPool` only while executing CPU instructions; during `Thread.sleep(250)`, the virtual thread unmounts and yields its carrier thread. With all 200 in-flight requests running concurrently, throughput soared 9x to **710.58 req/s**, and $p50$ latency collapsed to **253.5 ms** (virtually equal to the raw 250 ms delay).

4. **Event Loop Catastrophe in WebFlux:**  
   In `SlowReactiveController`, pasting blocking `Thread.sleep(250)` directly into `/blocking` froze Netty's event loop worker threads. On this 16-core machine, Netty allocates 16 event-loop threads (`reactor-http-nio-*`). When 16 threads are blocked for 0.25 s each, Little's Law predicts a hard ceiling of $16 / 0.25 = 64.00\text{ req/s}$. The measured **62.94 req/s** reflects this exact mathematical limit, with $p99$ latency deteriorating to **13606.9 ms** (~13.6 seconds).

5. **Why `boundedElastic` Recovered Only Part of the Throughput:**  
   Routing the blocking call to `Schedulers.boundedElastic()` in `/blocking-fixed` freed Netty's event loop to accept inbound connections and recovered throughput from 62.94 req/s to **465.91 req/s**. However, it fell short of non-blocking `Mono.delay` (770.41 req/s) and Virtual Threads (710.58 req/s) because `boundedElastic` is an OS-thread pool with a finite maximum size ($10 \times \text{CPU cores}$); under 200 concurrency, tasks queue inside the scheduler, and OS thread context switching adds significant CPU scheduling penalties.

---

## 4. Response Thread Echo Inspection

| Configuration | Endpoint | Thread Field in JSON Response | Thread Nature |
|:---|:---|:---|:---|
| MVC Platform | `GET http://localhost:8080/api/slow` | `Thread[#65,http-nio-8080-exec-1,5,main]` | Heavy OS kernel thread |
| MVC Virtual | `GET http://localhost:8080/api/slow` | `VirtualThread[#74,tomcat-handler-0]/runnable@ForkJoinPool-1-worker-1` | Lightweight user-mode virtual thread |
| WebFlux Non-blocking | `GET http://localhost:8081/slow` | `parallel-1` | Reactor non-blocking timer scheduler |
| WebFlux Blocking | `GET http://localhost:8081/blocking` | `reactor-http-nio-3` | Netty event-loop thread (erroneously blocked) |
| WebFlux boundedElastic | `GET http://localhost:8081/blocking-fixed` | `boundedElastic-1` | Reactor bounded elastic thread pool worker |

---

## 5. Cache Verification Evidence (Task 1)

1. **First Read (`GET /api/books/1`):**  
   - Cache Miss. Hibernate issues SQL:
     ```sql
     select b1_0.id, b1_0.archived, b1_0.author_id, b1_0.created_at, b1_0.genre, b1_0.title, b1_0.version, b1_0.year from book b1_0 where b1_0.id=?
     ```
   - Returned DTO cached in Redis key `books::1`.
2. **Second Read (`GET /api/books/1`):**  
   - Cache Hit. Zero SQL logged in application console. Response served from Redis memory in 2 ms.
3. **Update Operation (`PUT /api/books/1`):**  
   - Executes `@CacheEvict(key = "#id")`.
   - Redis key `books::1` is evicted (`redis-cli keys "*"` returns empty).
4. **Third Read (`GET /api/books/1`):**  
   - Cache Miss. Hibernate logs SQL `select ... where b1_0.id=?` again.
   - Entry repopulated in Redis with updated values.
5. **Actuator & Redis-cli Inspection:**  
   - `redis-cli keys "books*"` $\to$ `books::1`
   - `redis-cli ttl "books::1"` $\to$ `588` (from 600s TTL configured via `time-to-live: 10m`)

---

## 6. Asynchronous Task & Self-Invocation Evidence (Task 2)

- **Async Endpoint (`POST /api/books/1/recommendations/refresh`):**  
  - Caller HTTP thread: `http-nio-8080-exec-2`
  - Worker thread: `async-1`
  - Response time: **2 ms** (returns immediately without waiting for 2000 ms calculation).
- **Self-Invocation Broken Endpoint (`POST /api/books/1/recommendations/refresh-self`):**  
  - Caller HTTP thread: `http-nio-8080-exec-6`
  - Worker thread: `http-nio-8080-exec-6` (same thread!)
  - Response time: **2002 ms**
  - **Why:** In Spring AOP, `@Async` is implemented via a dynamic proxy. When a method is called on `this` from within the same class, the call bypasses the Spring CGLIB proxy and executes synchronously on the caller thread.
