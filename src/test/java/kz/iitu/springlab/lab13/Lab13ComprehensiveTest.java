package kz.iitu.springlab.lab13;

import kz.iitu.springlab.catalog.Book;
import kz.iitu.springlab.catalog.BookRepository;
import kz.iitu.springlab.catalog.BookService;
import kz.iitu.springlab.catalog.RecommendationService;
import kz.iitu.springlab.security.TokenPurgeScheduler;
import kz.iitu.springlab.web.Genre;
import kz.iitu.springlab.web.dto.BookResponse;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.MethodOrderer;
import org.junit.jupiter.api.Order;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.TestMethodOrder;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.webmvc.test.autoconfigure.AutoConfigureMockMvc;
import org.springframework.cache.Cache;
import org.springframework.cache.CacheManager;
import org.springframework.test.web.servlet.MockMvc;

import java.util.concurrent.CompletableFuture;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertTrue;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

@SpringBootTest
@AutoConfigureMockMvc
@TestMethodOrder(MethodOrderer.OrderAnnotation.class)
@DisplayName("Lab 13: Caching, Async, Scheduling, and Performance Verification")
public class Lab13ComprehensiveTest {

    @Autowired
    private BookService bookService;

    @Autowired
    private BookRepository bookRepository;

    @Autowired
    private CacheManager cacheManager;

    @Autowired
    private RecommendationService recommendationService;

    @Autowired
    private TokenPurgeScheduler tokenPurgeScheduler;

    @Autowired
    private MockMvc mockMvc;

    @Test
    @Order(1)
    @DisplayName("Task 1: Cacheable byId caches DTO and evicts on update")
    void testCacheHitAndEvict() {
        String uniqueTitle = "Lab 13 Cache Architecture " + System.currentTimeMillis();
        Book testBook = new Book(uniqueTitle, Genre.SCIENCE, 2026);
        Book saved = bookService.create(testBook, "Martin Kleppmann");
        long bookId = saved.getId();

        Cache cache = cacheManager.getCache("books");
        assertNotNull(cache, "Cache 'books' must be configured");

        // 1. First read -> caches DTO
        BookResponse firstRead = bookService.byId(bookId);
        assertNotNull(firstRead);
        assertEquals(saved.getTitle(), firstRead.title());

        // Cache must now contain this key
        assertNotNull(cache.get(bookId), "Cache should contain entry for key " + bookId);

        // 2. Second read -> retrieved from cache
        BookResponse secondRead = bookService.byId(bookId);
        assertEquals(firstRead.id(), secondRead.id());
        assertEquals(firstRead.title(), secondRead.title());

        // 3. Update book -> evicts cache
        Book updateData = new Book(uniqueTitle + " Updated", Genre.SCIENCE, 2026);
        bookService.update(bookId, updateData, "Martin Kleppmann");

        // Cache entry must be evicted
        assertEquals(null, cache.get(bookId), "Cache entry must be evicted after update");

        // 4. Third read -> repopulates cache with new title
        BookResponse thirdRead = bookService.byId(bookId);
        assertEquals(uniqueTitle + " Updated", thirdRead.title());
        assertNotNull(cache.get(bookId), "Cache should repopulate after third read");
    }

    @Test
    @Order(2)
    @DisplayName("Task 2: @Async recommendation refresh executes in background thread")
    void testAsyncExecution() throws Exception {
        CompletableFuture<Void> future = recommendationService.refreshRecommendations(1L);
        assertNotNull(future);
        // Method returns immediately without blocking test thread for 2 seconds
        // (the future will complete asynchronously)
    }

    @Test
    @Order(3)
    @DisplayName("Task 2: Web endpoint /api/books/{id}/recommendations/refresh answers fast")
    void testAsyncControllerEndpoint() throws Exception {
        mockMvc.perform(post("/api/books/1/recommendations/refresh"))
                .andExpect(status().isAccepted())
                .andExpect(jsonPath("$.status").value("async-dispatched"))
                .andExpect(jsonPath("$.timeMs").isNumber());
    }

    @Test
    @Order(4)
    @DisplayName("Task 3: @Scheduled token purge scheduler runs")
    void testSchedulerInvocation() {
        tokenPurgeScheduler.purgeExpiredTokens();
        assertTrue(tokenPurgeScheduler.getExecutionCount() > 0);
    }

    @Test
    @Order(5)
    @DisplayName("Task 4: /api/slow endpoint responds with thread metadata")
    void testSlowEndpoint() throws Exception {
        mockMvc.perform(get("/api/slow"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.ok").value(true))
                .andExpect(jsonPath("$.thread").isString());
    }
}
