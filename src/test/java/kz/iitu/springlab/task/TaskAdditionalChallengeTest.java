package kz.iitu.springlab.task;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.InjectMocks;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;
import org.springframework.data.domain.*;

import java.time.LocalDateTime;
import java.util.Collections;
import java.util.List;
import java.util.Optional;

import static org.junit.jupiter.api.Assertions.*;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.*;

@ExtendWith(MockitoExtension.class)
@DisplayName("Additional Challenge & Branch Coverage Tests")
class TaskAdditionalChallengeTest {

    @Mock
    private TaskRepository taskRepository;

    @InjectMocks
    private TaskService taskService;

    private Task t1;
    private Task t2;
    private Task t3;

    @BeforeEach
    void setUp() {
        t1 = new Task(1L, "Alpha Task", false, LocalDateTime.now().minusDays(2));
        t2 = new Task(2L, "Beta Task", true, LocalDateTime.now().minusDays(1));
        t3 = new Task(3L, "Gamma Task", false, LocalDateTime.now());
    }

    @Test
    @DisplayName("Pagination: handles empty result page gracefully")
    void pagination_EmptyResults_ReturnsEmptyPage() {
        Pageable pageable = PageRequest.of(10, 5, Sort.by("title").ascending());
        when(taskRepository.findAll(pageable)).thenReturn(new PageImpl<>(Collections.emptyList(), pageable, 0));

        Page<TaskResponseDto> result = taskService.getTasksPaged(pageable);

        assertNotNull(result);
        assertEquals(0, result.getTotalElements());
        assertTrue(result.getContent().isEmpty());
        verify(taskRepository, times(1)).findAll(pageable);
    }

    @Test
    @DisplayName("Sorting: sorts tasks ascending and descending")
    void sorting_AscendingAndDescending() {
        Pageable pageAsc = PageRequest.of(0, 3, Sort.by("title").ascending());
        when(taskRepository.findAll(pageAsc)).thenReturn(new PageImpl<>(List.of(t1, t2, t3), pageAsc, 3));

        Page<TaskResponseDto> resultAsc = taskService.getTasksPaged(pageAsc);
        assertEquals("Alpha Task", resultAsc.getContent().get(0).title());
        assertEquals("Gamma Task", resultAsc.getContent().get(2).title());

        Pageable pageDesc = PageRequest.of(0, 3, Sort.by("title").descending());
        when(taskRepository.findAll(pageDesc)).thenReturn(new PageImpl<>(List.of(t3, t2, t1), pageDesc, 3));

        Page<TaskResponseDto> resultDesc = taskService.getTasksPaged(pageDesc);
        assertEquals("Gamma Task", resultDesc.getContent().get(0).title());
        assertEquals("Alpha Task", resultDesc.getContent().get(2).title());
    }

    @Test
    @DisplayName("Branch coverage: updateTaskStatus toggles between true and false")
    void updateTaskStatus_ToggleTrueAndFalse() {
        when(taskRepository.findById(2L)).thenReturn(Optional.of(t2));
        when(taskRepository.save(any(Task.class))).thenAnswer(i -> i.getArgument(0));

        // t2 is initially completed (true) -> set to false
        TaskResponseDto toggledFalse = taskService.updateTaskStatus(2L, false);
        assertFalse(toggledFalse.completed());

        // set back to true
        TaskResponseDto toggledTrue = taskService.updateTaskStatus(2L, true);
        assertTrue(toggledTrue.completed());
    }

    @Test
    @DisplayName("Branch coverage: searchByTitle whitespace only returns all tasks")
    void searchByTitle_WhitespaceKeyword_CallsFindAll() {
        when(taskRepository.findAll()).thenReturn(List.of(t1, t2, t3));

        List<TaskResponseDto> results = taskService.searchByTitle("   \t  ");
        assertEquals(3, results.size());
        verify(taskRepository, times(1)).findAll();
    }

    @Test
    @DisplayName("Exception handlers and constructors coverage")
    void exceptionHandlersAndConstructors_Coverage() {
        TaskNotFoundException ex1 = new TaskNotFoundException("Custom not found message");
        assertEquals("Custom not found message", ex1.getMessage());

        TaskNotFoundException ex2 = new TaskNotFoundException(555L);
        assertTrue(ex2.getMessage().contains("555"));

        TaskExceptionHandler handler = new TaskExceptionHandler();
        var mockReq = new org.springframework.mock.web.MockHttpServletRequest();
        mockReq.setRequestURI("/api/tasks/error");

        var respNotFound = handler.handleTaskNotFound(ex2, mockReq);
        assertEquals(404, respNotFound.getStatusCode().value());

        var respInvalid = handler.handleInvalidTask(new InvalidTaskException("Invalid data"), mockReq);
        assertEquals(400, respInvalid.getStatusCode().value());

        var respIllegal = handler.handleIllegalArgument(new IllegalArgumentException("Illegal argument"), mockReq);
        assertEquals(400, respIllegal.getStatusCode().value());
    }

    @Test
    @DisplayName("Entity equality and methods coverage: equals, hashCode, toString, onCreate")
    void taskEntityMethods_Coverage() {
        Task emptyTask = new Task();
        emptyTask.onCreate();
        assertNotNull(emptyTask.getCreatedAt());
        assertFalse(emptyTask.isCompleted());

        Task taskA = new Task(10L, "Task A", false, LocalDateTime.now());
        Task taskB = new Task(10L, "Task A", false, LocalDateTime.now());
        Task taskC = new Task(20L, "Task C", true, LocalDateTime.now());

        assertEquals(taskA, taskB);
        assertNotEquals(taskA, taskC);
        assertNotEquals(taskA, null);
        assertNotEquals(taskA, "Some String");
        assertEquals(taskA.hashCode(), taskB.hashCode());
        assertTrue(taskA.toString().contains("Task A"));

        taskA.setId(11L);
        assertEquals(11L, taskA.getId());
        taskA.setCreatedAt(LocalDateTime.MIN);
        assertEquals(LocalDateTime.MIN, taskA.getCreatedAt());
    }

    @Test
    @DisplayName("CreateTaskRequest & UpdateTaskStatusRequest helper methods coverage")
    void requestRecords_Coverage() {
        CreateTaskRequest req1 = new CreateTaskRequest("Test", null);
        assertFalse(req1.isCompletedOrDefault());

        CreateTaskRequest req2 = new CreateTaskRequest("Test", true);
        assertTrue(req2.isCompletedOrDefault());

        CreateTaskRequest req3 = new CreateTaskRequest("Single arg");
        assertEquals("Single arg", req3.title());
        assertFalse(req3.isCompletedOrDefault());

        UpdateTaskStatusRequest updateReq = new UpdateTaskStatusRequest(true);
        assertTrue(updateReq.completed());
    }
}
