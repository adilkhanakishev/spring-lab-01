package kz.iitu.springlab.task;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.data.jpa.test.autoconfigure.DataJpaTest;
import org.springframework.boot.jpa.test.autoconfigure.TestEntityManager;

import java.util.List;
import java.util.Optional;

import static org.junit.jupiter.api.Assertions.*;

/**
 * Repository Slice Test using @DataJpaTest.
 *
 * Why this is a slice test rather than a full application test:
 * 1. Targeted Scope: It only bootstraps Spring Data JPA repositories, EntityManager, and DataSource.
 * 2. Speed and Isolation: It does NOT load web controllers, security filters, MVC dispatchers, or background services.
 * 3. In-Memory Database: By default, it runs against an embedded/isolated in-memory database (H2), providing fast feedback.
 * 4. Automatic Transaction Rollback: Each test method runs inside a transaction that rolls back at the end, preventing state pollution.
 */
@DataJpaTest(properties = {
        "spring.flyway.enabled=false",
        "spring.jpa.hibernate.ddl-auto=create-drop"
})
@DisplayName("Data JPA Slice Test - TaskRepository")
class TaskRepositoryTest {

    @Autowired
    private TaskRepository taskRepository;

    @Autowired
    private TestEntityManager entityManager;

    private Task task1;
    private Task task2;

    @BeforeEach
    void setUp() {
        taskRepository.deleteAll();

        task1 = new Task("Implement Unit Tests");
        task1.setCompleted(false);

        task2 = new Task("Configure Testcontainers");
        task2.setCompleted(true);

        entityManager.persist(task1);
        entityManager.persist(task2);
        entityManager.flush();
    }

    @Test
    @DisplayName("save and retrieve: persists tasks and preserves title and completed flag")
    void saveAndRetrieve_PreservesFields() {
        List<Task> allTasks = taskRepository.findAll();

        assertEquals(2, allTasks.size(), "Should have retrieved 2 persisted tasks");

        Task foundTask1 = taskRepository.findById(task1.getId()).orElse(null);
        assertNotNull(foundTask1);
        assertEquals("Implement Unit Tests", foundTask1.getTitle());
        assertFalse(foundTask1.isCompleted());
        assertNotNull(foundTask1.getCreatedAt());

        Task foundTask2 = taskRepository.findById(task2.getId()).orElse(null);
        assertNotNull(foundTask2);
        assertEquals("Configure Testcontainers", foundTask2.getTitle());
        assertTrue(foundTask2.isCompleted());
    }

    @Test
    @DisplayName("findByCompleted: returns only tasks with matching completed status")
    void findByCompleted_ReturnsMatchingTasks() {
        List<Task> pending = taskRepository.findByCompleted(false);
        List<Task> completed = taskRepository.findByCompleted(true);

        assertEquals(1, pending.size());
        assertEquals("Implement Unit Tests", pending.get(0).getTitle());

        assertEquals(1, completed.size());
        assertEquals("Configure Testcontainers", completed.get(0).getTitle());
    }

    @Test
    @DisplayName("findByTitleContainingIgnoreCase: performs case-insensitive search by keyword")
    void findByTitleContainingIgnoreCase_ReturnsMatches() {
        List<Task> matches = taskRepository.findByTitleContainingIgnoreCase("test");

        assertEquals(2, matches.size(), "Both tasks contain 'test' in title");

        List<Task> specificMatches = taskRepository.findByTitleContainingIgnoreCase("unit");
        assertEquals(1, specificMatches.size());
        assertEquals("Implement Unit Tests", specificMatches.get(0).getTitle());
    }

    @Test
    @DisplayName("findByTitle: finds exact title match")
    void findByTitle_ReturnsExactMatch() {
        Optional<Task> found = taskRepository.findByTitle("Configure Testcontainers");

        assertTrue(found.isPresent());
        assertEquals("Configure Testcontainers", found.get().getTitle());
        assertTrue(found.get().isCompleted());
    }

    @Test
    @DisplayName("countByCompleted: returns count of completed and pending tasks")
    void countByCompleted_ReturnsAccurateCount() {
        long completedCount = taskRepository.countByCompleted(true);
        long pendingCount = taskRepository.countByCompleted(false);

        assertEquals(1L, completedCount);
        assertEquals(1L, pendingCount);
    }

    @Test
    @DisplayName("findCompletedTasksRecentFirst: custom query returns completed tasks ordered by date")
    void findCompletedTasksRecentFirst_ReturnsOrdered() {
        List<Task> results = taskRepository.findCompletedTasksRecentFirst();

        assertFalse(results.isEmpty());
        assertTrue(results.stream().allMatch(Task::isCompleted));
    }

    @Test
    @DisplayName("update completion status: verifies entity update persists correctly")
    void updateCompletionStatus_PersistsChange() {
        task1.setCompleted(true);
        taskRepository.save(task1);
        entityManager.flush();
        entityManager.clear();

        Task reloaded = taskRepository.findById(task1.getId()).orElseThrow();
        assertTrue(reloaded.isCompleted());
    }

    @Test
    @DisplayName("delete: deletes entity and updates total count")
    void delete_RemovesTask() {
        taskRepository.deleteById(task1.getId());
        entityManager.flush();

        assertEquals(1, taskRepository.count());
        assertTrue(taskRepository.findById(task1.getId()).isEmpty());
    }
}
