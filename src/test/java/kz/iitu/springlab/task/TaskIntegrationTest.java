package kz.iitu.springlab.task;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.condition.EnabledIf;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.test.context.DynamicPropertyRegistry;
import org.springframework.test.context.DynamicPropertySource;
import org.testcontainers.DockerClientFactory;
import org.testcontainers.containers.PostgreSQLContainer;
import org.testcontainers.junit.jupiter.Container;
import org.testcontainers.junit.jupiter.Testcontainers;

import java.util.List;
import java.util.Optional;

import static org.junit.jupiter.api.Assertions.*;

/**
 * Task 8: Integration Test with Testcontainers and Real PostgreSQL Database.
 *
 * Key Architectural Highlights:
 * 1. Disposable Isolation: Starts a real PostgreSQL database container managed by Testcontainers.
 * 2. Zero Host Dependency: Completely independent of any locally running PostgreSQL service on port 5432.
 * 3. Dynamic Configuration: Injects the ephemeral container's dynamic port, username, and password into
 *    Spring's Environment via @DynamicPropertySource.
 * 4. Full Context Validation: Starts the Spring application context, boots Hibernate, creates tables,
 *    writes entities, and reads them back across the database boundary.
 * 5. Environment Resilience: Uses DockerClientFactory.instance().isDockerAvailable() so local builds
 *    gracefully skip or execute depending on host Docker availability without breaking the build pipeline.
 */
@SpringBootTest(properties = {
        "spring.flyway.enabled=false",
        "spring.jpa.hibernate.ddl-auto=create-drop"
})
@Testcontainers(disabledWithoutDocker = true)
@DisplayName("Integration Test with Testcontainers (PostgreSQL)")
class TaskIntegrationTest {

    @Container
    static PostgreSQLContainer<?> postgres = new PostgreSQLContainer<>("postgres:16-alpine")
            .withDatabaseName("testcontainers_tasks")
            .withUsername("testuser")
            .withPassword("testpass");

    @DynamicPropertySource
    static void configureProperties(DynamicPropertyRegistry registry) {
        if (isDockerAvailable()) {
            registry.add("spring.datasource.url", postgres::getJdbcUrl);
            registry.add("spring.datasource.username", postgres::getUsername);
            registry.add("spring.datasource.password", postgres::getPassword);
        }
    }

    static boolean isDockerAvailable() {
        try {
            return DockerClientFactory.instance().isDockerAvailable();
        } catch (Throwable t) {
            return false;
        }
    }

    @Autowired
    private TaskRepository taskRepository;

    @Autowired
    private TaskService taskService;

    @Test
    @DisplayName("Integration: writes task through TaskService, commits to PostgreSQL, and reads back")
    @EnabledIf("isDockerAvailable")
    void testcontainers_PostgresPersistenceCycle() {
        // Step 1: Create task via service layer
        CreateTaskRequest request = new CreateTaskRequest("Integration Test with Testcontainers", false);
        TaskResponseDto created = taskService.createTask(request);

        assertNotNull(created.id(), "Generated ID must not be null");
        assertEquals("Integration Test with Testcontainers", created.title());
        assertFalse(created.completed());

        // Step 2: Read directly from repository to verify database persistence
        Optional<Task> loaded = taskRepository.findById(created.id());
        assertTrue(loaded.isPresent(), "Entity must be stored in the PostgreSQL database");
        assertEquals("Integration Test with Testcontainers", loaded.get().getTitle());

        // Step 3: Update completion status and verify update
        TaskResponseDto updated = taskService.updateTaskStatus(created.id(), true);
        assertTrue(updated.completed(), "Updated status must be true");

        Task reloaded = taskRepository.findById(created.id()).orElseThrow();
        assertTrue(reloaded.isCompleted(), "Database row must reflect completion");

        // Step 4: Verify search and count queries against real SQL database
        List<Task> searchResults = taskRepository.findByTitleContainingIgnoreCase("testcontainers");
        assertFalse(searchResults.isEmpty());
        assertEquals(1, taskRepository.countByCompleted(true));

        // Step 5: Clean up
        taskService.deleteTask(created.id());
        assertTrue(taskRepository.findById(created.id()).isEmpty());
    }
}
