package kz.iitu.springlab.task;

import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.List;

@Service
@Transactional
public class TaskService {

    private final TaskRepository taskRepository;

    public TaskService(TaskRepository taskRepository) {
        this.taskRepository = taskRepository;
    }

    public TaskResponseDto createTask(CreateTaskRequest request) {
        if (request == null) {
            throw new InvalidTaskException("Task request cannot be null");
        }
        if (request.title() == null || request.title().trim().isEmpty()) {
            throw new InvalidTaskException("Task title must not be blank");
        }

        Task task = new Task(request.title().trim());
        task.setCompleted(request.isCompletedOrDefault());

        Task savedTask = taskRepository.save(task);
        return TaskResponseDto.fromEntity(savedTask);
    }

    @Transactional(readOnly = true)
    public TaskResponseDto getTaskById(Long id) {
        if (id == null) {
            throw new InvalidTaskException("Task ID must not be null");
        }
        Task task = taskRepository.findById(id)
                .orElseThrow(() -> new TaskNotFoundException(id));
        return TaskResponseDto.fromEntity(task);
    }

    @Transactional(readOnly = true)
    public List<TaskResponseDto> getAllTasks() {
        return taskRepository.findAll().stream()
                .map(TaskResponseDto::fromEntity)
                .toList();
    }

    @Transactional(readOnly = true)
    public Page<TaskResponseDto> getTasksPaged(Pageable pageable) {
        if (pageable == null) {
            throw new InvalidTaskException("Pageable parameter must not be null");
        }
        return taskRepository.findAll(pageable)
                .map(TaskResponseDto::fromEntity);
    }

    @Transactional(readOnly = true)
    public List<TaskResponseDto> getTasksByStatus(boolean completed) {
        return taskRepository.findByCompleted(completed).stream()
                .map(TaskResponseDto::fromEntity)
                .toList();
    }

    @Transactional(readOnly = true)
    public List<TaskResponseDto> searchByTitle(String keyword) {
        if (keyword == null || keyword.trim().isEmpty()) {
            return getAllTasks();
        }
        return taskRepository.findByTitleContainingIgnoreCase(keyword.trim()).stream()
                .map(TaskResponseDto::fromEntity)
                .toList();
    }

    public TaskResponseDto updateTaskStatus(Long id, boolean completed) {
        if (id == null) {
            throw new InvalidTaskException("Task ID must not be null");
        }
        Task task = taskRepository.findById(id)
                .orElseThrow(() -> new TaskNotFoundException(id));

        task.setCompleted(completed);
        Task updatedTask = taskRepository.save(task);
        return TaskResponseDto.fromEntity(updatedTask);
    }

    public void deleteTask(Long id) {
        if (id == null) {
            throw new InvalidTaskException("Task ID must not be null");
        }
        if (!taskRepository.existsById(id)) {
            throw new TaskNotFoundException(id);
        }
        taskRepository.deleteById(id);
    }
}
