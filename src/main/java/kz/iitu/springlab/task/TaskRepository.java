package kz.iitu.springlab.task;

import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.stereotype.Repository;

import java.util.List;
import java.util.Optional;

@Repository
public interface TaskRepository extends JpaRepository<Task, Long> {

    List<Task> findByCompleted(boolean completed);

    List<Task> findByTitleContainingIgnoreCase(String keyword);

    Optional<Task> findByTitle(String title);

    long countByCompleted(boolean completed);

    @Query("SELECT t FROM Task t WHERE t.completed = true ORDER BY t.createdAt DESC")
    List<Task> findCompletedTasksRecentFirst();
}
