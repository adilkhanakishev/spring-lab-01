package kz.iitu.springlab.task;

import jakarta.validation.Valid;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;
import org.springframework.data.domain.Sort;
import org.springframework.data.web.PageableDefault;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.net.URI;
import java.util.List;

@RestController
@RequestMapping("/api/tasks")
public class TaskController {

    private final TaskService taskService;

    public TaskController(TaskService taskService) {
        this.taskService = taskService;
    }

    @PostMapping
    public ResponseEntity<TaskResponseDto> createTask(@Valid @RequestBody CreateTaskRequest request) {
        TaskResponseDto created = taskService.createTask(request);
        URI location = URI.create("/api/tasks/" + created.id());
        return ResponseEntity.created(location).body(created);
    }

    @GetMapping("/{id}")
    public ResponseEntity<TaskResponseDto> getTaskById(@PathVariable Long id) {
        TaskResponseDto task = taskService.getTaskById(id);
        return ResponseEntity.ok(task);
    }

    @GetMapping
    public ResponseEntity<?> listTasks(
            @RequestParam(required = false) Boolean completed,
            @RequestParam(required = false) String search,
            @RequestParam(required = false) Integer page,
            @RequestParam(required = false) Integer size,
            @PageableDefault(size = 20, sort = "id", direction = Sort.Direction.ASC) Pageable pageable
    ) {
        // If pagination parameters were explicitly specified, return paged response
        if (page != null || size != null) {
            Page<TaskResponseDto> pagedResult = taskService.getTasksPaged(pageable);
            return ResponseEntity.ok(pagedResult);
        }

        if (completed != null) {
            List<TaskResponseDto> filtered = taskService.getTasksByStatus(completed);
            return ResponseEntity.ok(filtered);
        }

        if (search != null && !search.isBlank()) {
            List<TaskResponseDto> searchResults = taskService.searchByTitle(search);
            return ResponseEntity.ok(searchResults);
        }

        List<TaskResponseDto> all = taskService.getAllTasks();
        return ResponseEntity.ok(all);
    }

    @GetMapping("/paged")
    public ResponseEntity<Page<TaskResponseDto>> listTasksPaged(
            @PageableDefault(size = 10, sort = "createdAt", direction = Sort.Direction.DESC) Pageable pageable
    ) {
        Page<TaskResponseDto> page = taskService.getTasksPaged(pageable);
        return ResponseEntity.ok(page);
    }

    @PatchMapping("/{id}/status")
    public ResponseEntity<TaskResponseDto> updateTaskStatus(
            @PathVariable Long id,
            @RequestBody UpdateTaskStatusRequest request
    ) {
        TaskResponseDto updated = taskService.updateTaskStatus(id, request.completed());
        return ResponseEntity.ok(updated);
    }

    @PutMapping("/{id}/status")
    public ResponseEntity<TaskResponseDto> updateTaskStatusPut(
            @PathVariable Long id,
            @RequestBody UpdateTaskStatusRequest request
    ) {
        TaskResponseDto updated = taskService.updateTaskStatus(id, request.completed());
        return ResponseEntity.ok(updated);
    }

    @DeleteMapping("/{id}")
    public ResponseEntity<Void> deleteTask(@PathVariable Long id) {
        taskService.deleteTask(id);
        return ResponseEntity.noContent().build();
    }
}
