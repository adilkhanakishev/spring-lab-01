package kz.iitu.springlab.task;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;
import org.springframework.http.MediaType;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.test.web.servlet.client.RestTestClient;
import org.springframework.test.web.servlet.setup.MockMvcBuilders;

import java.time.LocalDateTime;

import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.*;

/**
 * Task 7: Fluent HTTP-Level Testing with RestTestClient (Spring Framework 6.2+ / 7.0+).
 *
 * Environment Explanation:
 * This test uses RestTestClient bound to a MockMvc standalone environment via
 * RestTestClient.bindTo(mockMvc).build(). It executes against Spring's Mock MVC dispatch engine
 * without spinning up an actual embedded HTTP network socket / servlet server (e.g. Tomcat port).
 * This provides fluent, modern HTTP client testing semantics (uri, exchange, expectStatus, expectBody)
 * with the speed and reliability of isolated controller slice testing.
 */
@ExtendWith(MockitoExtension.class)
@DisplayName("HTTP Client Test - RestTestClient (Standalone Mock MVC)")
class TaskRestTestClientTest {

    @Mock
    private TaskService taskService;

    private RestTestClient restTestClient;

    @BeforeEach
    void setUp() {
        TaskController taskController = new TaskController(taskService);
        TaskExceptionHandler exceptionHandler = new TaskExceptionHandler();

        MockMvc mockMvc = MockMvcBuilders.standaloneSetup(taskController)
                .setControllerAdvice(exceptionHandler)
                .build();

        restTestClient = RestTestClient.bindTo(mockMvc).build();
    }

    @Test
    @DisplayName("RestTestClient: GET /api/tasks/{id} reads existing task and verifies JSON body")
    void getTaskById_FluentHttpClient_ReturnsOk() {
        TaskResponseDto sampleDto = new TaskResponseDto(1L, "Learn RestTestClient", false, LocalDateTime.now());
        when(taskService.getTaskById(1L)).thenReturn(sampleDto);

        restTestClient.get()
                .uri("/api/tasks/1")
                .accept(MediaType.APPLICATION_JSON)
                .exchange()
                .expectStatus().isOk()
                .expectHeader().contentTypeCompatibleWith(MediaType.APPLICATION_JSON)
                .expectBody()
                .jsonPath("$.id").isEqualTo(1)
                .jsonPath("$.title").isEqualTo("Learn RestTestClient")
                .jsonPath("$.completed").isEqualTo(false);

        verify(taskService, times(1)).getTaskById(1L);
    }

    @Test
    @DisplayName("RestTestClient: POST /api/tasks creates task via HTTP client and verifies 201 Created")
    void createTask_FluentHttpClient_ReturnsCreated() {
        CreateTaskRequest request = new CreateTaskRequest("New HTTP Task", false);
        TaskResponseDto createdDto = new TaskResponseDto(42L, "New HTTP Task", false, LocalDateTime.now());
        when(taskService.createTask(any(CreateTaskRequest.class))).thenReturn(createdDto);

        restTestClient.post()
                .uri("/api/tasks")
                .contentType(MediaType.APPLICATION_JSON)
                .body(request)
                .exchange()
                .expectStatus().isCreated()
                .expectHeader().valueEquals("Location", "/api/tasks/42")
                .expectBody()
                .jsonPath("$.id").isEqualTo(42)
                .jsonPath("$.title").isEqualTo("New HTTP Task")
                .jsonPath("$.completed").isEqualTo(false);

        verify(taskService, times(1)).createTask(any(CreateTaskRequest.class));
    }

    @Test
    @DisplayName("RestTestClient: GET /api/tasks/{id} when task missing returns 404 Not Found")
    void getTaskById_WhenMissing_ReturnsNotFound() {
        when(taskService.getTaskById(999L)).thenThrow(new TaskNotFoundException(999L));

        restTestClient.get()
                .uri("/api/tasks/999")
                .accept(MediaType.APPLICATION_JSON)
                .exchange()
                .expectStatus().isNotFound()
                .expectBody()
                .jsonPath("$.status").isEqualTo(404)
                .jsonPath("$.error").isEqualTo("Not Found");

        verify(taskService, times(1)).getTaskById(999L);
    }
}
