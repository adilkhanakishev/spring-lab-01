package kz.iitu.springlab.task;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.ArgumentCaptor;
import org.mockito.InjectMocks;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.PageImpl;
import org.springframework.data.domain.PageRequest;
import org.springframework.data.domain.Pageable;

import java.time.LocalDateTime;
import java.util.List;
import java.util.Optional;

import static org.junit.jupiter.api.Assertions.*;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.*;

@ExtendWith(MockitoExtension.class)
@DisplayName("TaskService Unit Tests with Mockito")
class TaskServiceTest {

    @Mock
    private TaskRepository taskRepository;

    @InjectMocks
    private TaskService taskService;

    private Task sampleTask;

    @BeforeEach
    void setUp() {
        sampleTask = new Task(1L, "Write Unit Tests", false, LocalDateTime.now());
    }

    @Test
    @DisplayName("createTask: successfully persists task with default status and returns DTO")
    void createTask_Success() {
        // Arrange
        CreateTaskRequest request = new CreateTaskRequest("Write Unit Tests", false);
        when(taskRepository.save(any(Task.class))).thenAnswer(invocation -> {
            Task taskToSave = invocation.getArgument(0);
            return new Task(100L, taskToSave.getTitle(), taskToSave.isCompleted(), LocalDateTime.now());
        });

        // Act
        TaskResponseDto result = taskService.createTask(request);

        // Assert
        assertNotNull(result, "Resulting DTO should not be null");
        assertEquals(100L, result.id());
        assertEquals("Write Unit Tests", result.title());
        assertFalse(result.completed(), "Default completed status should be false");
        assertNotNull(result.createdAt(), "CreatedAt timestamp must be present");

        // Verify Mockito interactions
        ArgumentCaptor<Task> taskCaptor = ArgumentCaptor.forClass(Task.class);
        verify(taskRepository, times(1)).save(taskCaptor.capture());
        Task capturedTask = taskCaptor.getValue();
        assertEquals("Write Unit Tests", capturedTask.getTitle());
        assertFalse(capturedTask.isCompleted());
    }

    @Test
    @DisplayName("createTask: throws InvalidTaskException when request is null")
    void createTask_NullRequest_ThrowsException() {
        InvalidTaskException ex = assertThrows(InvalidTaskException.class, () -> taskService.createTask(null));
        assertEquals("Task request cannot be null", ex.getMessage());
        verify(taskRepository, never()).save(any());
    }

    @Test
    @DisplayName("createTask: throws InvalidTaskException when title is blank or empty")
    void createTask_BlankTitle_ThrowsException() {
        CreateTaskRequest blankRequest = new CreateTaskRequest("   ");
        InvalidTaskException ex = assertThrows(InvalidTaskException.class, () -> taskService.createTask(blankRequest));
        assertEquals("Task title must not be blank", ex.getMessage());

        CreateTaskRequest nullTitleRequest = new CreateTaskRequest(null);
        assertThrows(InvalidTaskException.class, () -> taskService.createTask(nullTitleRequest));

        verify(taskRepository, never()).save(any());
    }

    @Test
    @DisplayName("getTaskById: returns existing task DTO and verifies findById interaction")
    void getTaskById_WhenExists_ReturnsDto() {
        // Arrange
        when(taskRepository.findById(1L)).thenReturn(Optional.of(sampleTask));

        // Act
        TaskResponseDto result = taskService.getTaskById(1L);

        // Assert
        assertNotNull(result);
        assertEquals(1L, result.id());
        assertEquals("Write Unit Tests", result.title());
        assertFalse(result.completed());

        // Verify Mockito stubbing interaction
        verify(taskRepository, times(1)).findById(1L);
    }

    @Test
    @DisplayName("getTaskById: throws TaskNotFoundException when repository returns Optional.empty()")
    void getTaskById_WhenNotFound_ThrowsException() {
        // Arrange
        when(taskRepository.findById(999L)).thenReturn(Optional.empty());

        // Act & Assert
        TaskNotFoundException ex = assertThrows(TaskNotFoundException.class, () -> taskService.getTaskById(999L));
        assertTrue(ex.getMessage().contains("999"));

        verify(taskRepository, times(1)).findById(999L);
    }

    @Test
    @DisplayName("getTaskById: throws InvalidTaskException when id is null")
    void getTaskById_NullId_ThrowsException() {
        assertThrows(InvalidTaskException.class, () -> taskService.getTaskById(null));
        verify(taskRepository, never()).findById(any());
    }

    @Test
    @DisplayName("getAllTasks: returns list of all tasks mapped to DTOs")
    void getAllTasks_ReturnsList() {
        // Arrange
        Task task2 = new Task(2L, "Configure JaCoCo", true, LocalDateTime.now());
        when(taskRepository.findAll()).thenReturn(List.of(sampleTask, task2));

        // Act
        List<TaskResponseDto> result = taskService.getAllTasks();

        // Assert
        assertEquals(2, result.size());
        assertEquals("Write Unit Tests", result.get(0).title());
        assertEquals("Configure JaCoCo", result.get(1).title());
        verify(taskRepository, times(1)).findAll();
    }

    @Test
    @DisplayName("getTasksPaged: returns Page of task DTOs with pagination metadata")
    void getTasksPaged_ReturnsPage() {
        // Arrange
        Pageable pageable = PageRequest.of(0, 10);
        Page<Task> taskPage = new PageImpl<>(List.of(sampleTask), pageable, 1);
        when(taskRepository.findAll(pageable)).thenReturn(taskPage);

        // Act
        Page<TaskResponseDto> result = taskService.getTasksPaged(pageable);

        // Assert
        assertNotNull(result);
        assertEquals(1, result.getTotalElements());
        assertEquals(1, result.getContent().size());
        assertEquals("Write Unit Tests", result.getContent().get(0).title());
        verify(taskRepository, times(1)).findAll(pageable);
    }

    @Test
    @DisplayName("getTasksPaged: throws InvalidTaskException when pageable is null")
    void getTasksPaged_NullPageable_ThrowsException() {
        assertThrows(InvalidTaskException.class, () -> taskService.getTasksPaged(null));
        verify(taskRepository, never()).findAll(any(Pageable.class));
    }

    @Test
    @DisplayName("getTasksByStatus: returns tasks matching completion status")
    void getTasksByStatus_ReturnsMatchingTasks() {
        // Arrange
        when(taskRepository.findByCompleted(true)).thenReturn(List.of());
        when(taskRepository.findByCompleted(false)).thenReturn(List.of(sampleTask));

        // Act
        List<TaskResponseDto> completedTasks = taskService.getTasksByStatus(true);
        List<TaskResponseDto> pendingTasks = taskService.getTasksByStatus(false);

        // Assert
        assertTrue(completedTasks.isEmpty());
        assertEquals(1, pendingTasks.size());
        assertEquals("Write Unit Tests", pendingTasks.get(0).title());

        verify(taskRepository, times(1)).findByCompleted(true);
        verify(taskRepository, times(1)).findByCompleted(false);
    }

    @Test
    @DisplayName("searchByTitle: returns matching tasks by title keyword")
    void searchByTitle_ReturnsFilteredTasks() {
        // Arrange
        when(taskRepository.findByTitleContainingIgnoreCase("unit")).thenReturn(List.of(sampleTask));

        // Act
        List<TaskResponseDto> result = taskService.searchByTitle("unit");

        // Assert
        assertEquals(1, result.size());
        assertEquals("Write Unit Tests", result.get(0).title());
        verify(taskRepository, times(1)).findByTitleContainingIgnoreCase("unit");
    }

    @Test
    @DisplayName("searchByTitle: returns all tasks when keyword is null or blank")
    void searchByTitle_BlankKeyword_ReturnsAllTasks() {
        when(taskRepository.findAll()).thenReturn(List.of(sampleTask));

        List<TaskResponseDto> nullResult = taskService.searchByTitle(null);
        List<TaskResponseDto> blankResult = taskService.searchByTitle("   ");

        assertEquals(1, nullResult.size());
        assertEquals(1, blankResult.size());
        verify(taskRepository, times(2)).findAll();
        verify(taskRepository, never()).findByTitleContainingIgnoreCase(any());
    }

    @Test
    @DisplayName("updateTaskStatus: updates completion flag, saves to repository and returns updated DTO")
    void updateTaskStatus_WhenExists_Success() {
        // Arrange
        when(taskRepository.findById(1L)).thenReturn(Optional.of(sampleTask));
        when(taskRepository.save(any(Task.class))).thenAnswer(inv -> inv.getArgument(0));

        // Act
        TaskResponseDto result = taskService.updateTaskStatus(1L, true);

        // Assert
        assertTrue(result.completed(), "Completed status should be updated to true");
        verify(taskRepository, times(1)).findById(1L);
        verify(taskRepository, times(1)).save(sampleTask);
    }

    @Test
    @DisplayName("updateTaskStatus: throws TaskNotFoundException when task does not exist")
    void updateTaskStatus_WhenNotFound_ThrowsException() {
        // Arrange
        when(taskRepository.findById(404L)).thenReturn(Optional.empty());

        // Act & Assert
        assertThrows(TaskNotFoundException.class, () -> taskService.updateTaskStatus(404L, true));
        verify(taskRepository, times(1)).findById(404L);
        verify(taskRepository, never()).save(any());
    }

    @Test
    @DisplayName("updateTaskStatus: throws InvalidTaskException when id is null")
    void updateTaskStatus_NullId_ThrowsException() {
        assertThrows(InvalidTaskException.class, () -> taskService.updateTaskStatus(null, true));
        verify(taskRepository, never()).findById(any());
        verify(taskRepository, never()).save(any());
    }

    @Test
    @DisplayName("deleteTask: deletes task when id exists in repository")
    void deleteTask_WhenExists_Success() {
        // Arrange
        when(taskRepository.existsById(1L)).thenReturn(true);
        doNothing().when(taskRepository).deleteById(1L);

        // Act
        taskService.deleteTask(1L);

        // Assert & Verify
        verify(taskRepository, times(1)).existsById(1L);
        verify(taskRepository, times(1)).deleteById(1L);
    }

    @Test
    @DisplayName("deleteTask: throws TaskNotFoundException when task does not exist")
    void deleteTask_WhenNotFound_ThrowsException() {
        // Arrange
        when(taskRepository.existsById(999L)).thenReturn(false);

        // Act & Assert
        assertThrows(TaskNotFoundException.class, () -> taskService.deleteTask(999L));
        verify(taskRepository, times(1)).existsById(999L);
        verify(taskRepository, never()).deleteById(any());
    }

    @Test
    @DisplayName("deleteTask: throws InvalidTaskException when id is null")
    void deleteTask_NullId_ThrowsException() {
        assertThrows(InvalidTaskException.class, () -> taskService.deleteTask(null));
        verify(taskRepository, never()).existsById(any());
        verify(taskRepository, never()).deleteById(any());
    }
}
