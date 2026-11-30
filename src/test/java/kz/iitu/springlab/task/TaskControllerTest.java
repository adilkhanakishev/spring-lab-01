package kz.iitu.springlab.task;

import com.fasterxml.jackson.databind.ObjectMapper;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.webmvc.test.autoconfigure.AutoConfigureMockMvc;
import org.springframework.boot.webmvc.test.autoconfigure.WebMvcTest;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.PageImpl;
import org.springframework.data.domain.PageRequest;
import org.springframework.http.MediaType;
import org.springframework.test.context.bean.override.mockito.MockitoBean;
import org.springframework.test.web.servlet.MockMvc;

import java.time.LocalDateTime;
import java.util.List;

import static org.hamcrest.Matchers.*;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.ArgumentMatchers.eq;
import static org.mockito.Mockito.*;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.*;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.*;

@WebMvcTest(controllers = TaskController.class)
@AutoConfigureMockMvc(addFilters = false)
@DisplayName("Web Slice Test - TaskController with MockMvc")
class TaskControllerTest {

    @Autowired
    private MockMvc mockMvc;

    private final ObjectMapper objectMapper = new ObjectMapper().findAndRegisterModules();

    @MockitoBean
    private TaskService taskService;

    @Test
    @DisplayName("GET /api/tasks: returns HTTP 200 with JSON list of all tasks")
    void listTasks_ReturnsAllTasks() throws Exception {
        TaskResponseDto task1 = new TaskResponseDto(1L, "Write Docs", false, LocalDateTime.now());
        TaskResponseDto task2 = new TaskResponseDto(2L, "Run Tests", true, LocalDateTime.now());
        when(taskService.getAllTasks()).thenReturn(List.of(task1, task2));

        mockMvc.perform(get("/api/tasks")
                        .contentType(MediaType.APPLICATION_JSON))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$", hasSize(2)))
                .andExpect(jsonPath("$[0].id", is(1)))
                .andExpect(jsonPath("$[0].title", is("Write Docs")))
                .andExpect(jsonPath("$[0].completed", is(false)))
                .andExpect(jsonPath("$[1].id", is(2)))
                .andExpect(jsonPath("$[1].title", is("Run Tests")))
                .andExpect(jsonPath("$[1].completed", is(true)));

        verify(taskService, times(1)).getAllTasks();
    }

    @Test
    @DisplayName("GET /api/tasks?completed=true: returns filtered tasks by completion status")
    void listTasks_WithCompletedParam_ReturnsFiltered() throws Exception {
        TaskResponseDto completedTask = new TaskResponseDto(2L, "Run Tests", true, LocalDateTime.now());
        when(taskService.getTasksByStatus(true)).thenReturn(List.of(completedTask));

        mockMvc.perform(get("/api/tasks").param("completed", "true"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$", hasSize(1)))
                .andExpect(jsonPath("$[0].completed", is(true)));

        verify(taskService, times(1)).getTasksByStatus(true);
    }

    @Test
    @DisplayName("GET /api/tasks?search=Docs: returns tasks matching search query")
    void listTasks_WithSearchParam_ReturnsMatching() throws Exception {
        TaskResponseDto task = new TaskResponseDto(1L, "Write Docs", false, LocalDateTime.now());
        when(taskService.searchByTitle("Docs")).thenReturn(List.of(task));

        mockMvc.perform(get("/api/tasks").param("search", "Docs"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$", hasSize(1)))
                .andExpect(jsonPath("$[0].title", is("Write Docs")));

        verify(taskService, times(1)).searchByTitle("Docs");
    }

    @Test
    @DisplayName("GET /api/tasks?search=  (blank search param) returns all tasks")
    void listTasks_WithBlankSearchParam_ReturnsAllTasks() throws Exception {
        TaskResponseDto task = new TaskResponseDto(1L, "Write Docs", false, LocalDateTime.now());
        when(taskService.getAllTasks()).thenReturn(List.of(task));

        mockMvc.perform(get("/api/tasks").param("search", "   "))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$", hasSize(1)));

        verify(taskService, times(1)).getAllTasks();
    }

    @Test
    @DisplayName("GET /api/tasks?page=0&size=5: returns paged tasks data")
    void listTasks_WithPaginationParams_ReturnsPage() throws Exception {
        TaskResponseDto task = new TaskResponseDto(1L, "Write Docs", false, LocalDateTime.now());
        Page<TaskResponseDto> page = new PageImpl<>(List.of(task), PageRequest.of(0, 5), 1);
        when(taskService.getTasksPaged(any())).thenReturn(page);

        mockMvc.perform(get("/api/tasks")
                        .param("page", "0")
                        .param("size", "5"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.content", hasSize(1)))
                .andExpect(jsonPath("$.totalElements", is(1)));

        verify(taskService, times(1)).getTasksPaged(any());
    }

    @Test
    @DisplayName("GET /api/tasks/paged: returns paged endpoint results")
    void listTasksPaged_Endpoint_ReturnsPage() throws Exception {
        TaskResponseDto task = new TaskResponseDto(1L, "Write Docs", false, LocalDateTime.now());
        Page<TaskResponseDto> page = new PageImpl<>(List.of(task), PageRequest.of(0, 10), 1);
        when(taskService.getTasksPaged(any())).thenReturn(page);

        mockMvc.perform(get("/api/tasks/paged"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.content", hasSize(1)));

        verify(taskService, times(1)).getTasksPaged(any());
    }

    @Test
    @DisplayName("GET /api/tasks/{id}: when task exists, returns HTTP 200 and task details")
    void getTaskById_WhenExists_ReturnsTask() throws Exception {
        TaskResponseDto task = new TaskResponseDto(1L, "Write Docs", false, LocalDateTime.now());
        when(taskService.getTaskById(1L)).thenReturn(task);

        mockMvc.perform(get("/api/tasks/1"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.id", is(1)))
                .andExpect(jsonPath("$.title", is("Write Docs")))
                .andExpect(jsonPath("$.completed", is(false)));

        verify(taskService, times(1)).getTaskById(1L);
    }

    @Test
    @DisplayName("GET /api/tasks/{id}: when task does not exist, returns HTTP 404 Not Found")
    void getTaskById_WhenNotExists_ReturnsNotFound() throws Exception {
        when(taskService.getTaskById(999L)).thenThrow(new TaskNotFoundException(999L));

        mockMvc.perform(get("/api/tasks/999"))
                .andExpect(status().isNotFound())
                .andExpect(jsonPath("$.status", is(404)))
                .andExpect(jsonPath("$.error", is("Not Found")))
                .andExpect(jsonPath("$.message", containsString("999")));

        verify(taskService, times(1)).getTaskById(999L);
    }

    @Test
    @DisplayName("POST /api/tasks: with valid body, returns HTTP 201 Created and Location header")
    void createTask_WhenValid_ReturnsCreated() throws Exception {
        CreateTaskRequest request = new CreateTaskRequest("New Task", false);
        TaskResponseDto created = new TaskResponseDto(10L, "New Task", false, LocalDateTime.now());
        when(taskService.createTask(any(CreateTaskRequest.class))).thenReturn(created);

        mockMvc.perform(post("/api/tasks")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(objectMapper.writeValueAsString(request)))
                .andExpect(status().isCreated())
                .andExpect(header().string("Location", "/api/tasks/10"))
                .andExpect(jsonPath("$.id", is(10)))
                .andExpect(jsonPath("$.title", is("New Task")))
                .andExpect(jsonPath("$.completed", is(false)));

        verify(taskService, times(1)).createTask(any(CreateTaskRequest.class));
    }

    @Test
    @DisplayName("POST /api/tasks: with blank title, returns HTTP 400 Bad Request")
    void createTask_WhenBlankTitle_ReturnsBadRequest() throws Exception {
        CreateTaskRequest invalidRequest = new CreateTaskRequest("");

        mockMvc.perform(post("/api/tasks")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(objectMapper.writeValueAsString(invalidRequest)))
                .andExpect(status().isBadRequest())
                .andExpect(jsonPath("$.status", is(400)))
                .andExpect(jsonPath("$.error", is("Validation Failed")));

        verify(taskService, never()).createTask(any());
    }

    @Test
    @DisplayName("PATCH /api/tasks/{id}/status: updates task status and returns HTTP 200")
    void updateTaskStatus_ReturnsOk() throws Exception {
        UpdateTaskStatusRequest request = new UpdateTaskStatusRequest(true);
        TaskResponseDto updated = new TaskResponseDto(1L, "Write Docs", true, LocalDateTime.now());
        when(taskService.updateTaskStatus(eq(1L), eq(true))).thenReturn(updated);

        mockMvc.perform(patch("/api/tasks/1/status")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(objectMapper.writeValueAsString(request)))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.id", is(1)))
                .andExpect(jsonPath("$.completed", is(true)));

        verify(taskService, times(1)).updateTaskStatus(1L, true);
    }

    @Test
    @DisplayName("PUT /api/tasks/{id}/status: updates task status via PUT and returns HTTP 200")
    void updateTaskStatusPut_ReturnsOk() throws Exception {
        UpdateTaskStatusRequest request = new UpdateTaskStatusRequest(true);
        TaskResponseDto updated = new TaskResponseDto(1L, "Write Docs", true, LocalDateTime.now());
        when(taskService.updateTaskStatus(eq(1L), eq(true))).thenReturn(updated);

        mockMvc.perform(put("/api/tasks/1/status")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(objectMapper.writeValueAsString(request)))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.id", is(1)))
                .andExpect(jsonPath("$.completed", is(true)));

        verify(taskService, times(1)).updateTaskStatus(1L, true);
    }

    @Test
    @DisplayName("DELETE /api/tasks/{id}: when exists, returns HTTP 204 No Content")
    void deleteTask_WhenExists_ReturnsNoContent() throws Exception {
        doNothing().when(taskService).deleteTask(1L);

        mockMvc.perform(delete("/api/tasks/1"))
                .andExpect(status().isNoContent());

        verify(taskService, times(1)).deleteTask(1L);
    }

    @Test
    @DisplayName("DELETE /api/tasks/{id}: when not exists, returns HTTP 404 Not Found")
    void deleteTask_WhenNotFound_ReturnsNotFound() throws Exception {
        doThrow(new TaskNotFoundException(999L)).when(taskService).deleteTask(999L);

        mockMvc.perform(delete("/api/tasks/999"))
                .andExpect(status().isNotFound())
                .andExpect(jsonPath("$.status", is(404)))
                .andExpect(jsonPath("$.message", containsString("999")));

        verify(taskService, times(1)).deleteTask(999L);
    }
}
