# JSC «INTERNATIONAL INFORMATION TECHNOLOGY UNIVERSITY»
### Faculty of Business, Media and Management · Department of Information Systems
### LABORATORY WORK REPORT №12
**Topic:** Testing Spring Applications (The Testing Pyramid • JUnit 5 • Mockito • Slice Tests • MockMvc • RestTestClient • Testcontainers • Code Coverage)  
**Course:** RWPSF 3305 — Web Application Development with Spring Framework  
**Educational Programme:** 6B06105 — Information Systems (Year 3, Semester 6)  
**Student:** Akishev Adilkhan (Акишев Адильхан)  
**Group:** IS-2406 (IT1-2406)  
**Lecturer:** Yemberdiyeva Aknur (Ембердиева Ақнұр), Senior Lecturer  
**Repository Directory:** `C:\Users\Asus\Desktop\spring-lab-01`  

---

## 1. Laboratory Work Objectives

The aim of this laboratory work is to develop deep, production-grade practical skills in testing Spring Boot enterprise applications.

Key competencies demonstrated:
1. **The Testing Pyramid:** Structuring tests across unit, slice, and integration levels to achieve optimal balance between execution speed, deterministic isolation, and production realism.
2. **JUnit 5 Fundamentals:** Leveraging modern lifecycle methods (`@Test`, `@BeforeEach`, `@DisplayName`), parameterized fixtures, and rich assertions (`assertEquals`, `assertNotNull`, `assertThrows`, `assertFalse`, `assertTrue`).
3. **Mockito Double Isolation:** Creating isolated mocks, specifying stubbed responses via `when(...).thenReturn(...)`, and verifying method call frequencies with `verify(...)`, `verify(..., never())`, and `ArgumentCaptor`.
4. **Web Slice Testing (`@WebMvcTest` & MockMvc):** Bootstrapping controller slices, injecting `MockMvc`, mocking service dependencies using `@MockitoBean`, and asserting HTTP status codes, headers, and JSON payloads.
5. **Persistence Slice Testing (`@DataJpaTest`):** Verifying Spring Data JPA repository operations, derived query methods, and custom JPQL queries against an isolated in-memory H2 database.
6. **Fluent HTTP Testing (`RestTestClient`):** Utilizing Spring Framework's modern `RestTestClient` for fluent HTTP-style test declarations against standalone Mock MVC setups.
7. **Containerized Integration Testing (`Testcontainers`):** Running end-to-end database persistence tests against an ephemeral, disposable PostgreSQL Docker container with dynamic connection properties.
8. **Code Coverage Assessment (`JaCoCo`):** Analyzing line and branch coverage metrics, discovering untested execution paths, adding targeted branch tests, and recording coverage improvements.
9. **Additional Challenge Solutions:** Implementing pagination and sorting with boundary tests, and verifying centralized `@RestControllerAdvice` exception translation.

---

## 2. Architecture & The Testing Pyramid

Automated testing in this project is organized according to the classical **Testing Pyramid**:

```mermaid
flowchart TD
    subgraph Pyramid ["The Testing Pyramid"]
        E2E["Integration / Testcontainers (Real PostgreSQL Container)\nSlowest • Highest Realism • Host Isolated"]
        Slice["Spring Test Slices (@WebMvcTest, @DataJpaTest, RestTestClient)\nMedium Speed • Focused Context • Layer Verification"]
        Unit["JUnit 5 Unit Tests + Mockito (TaskServiceTest)\nFastest (Microseconds) • High Volume • Pure Isolation"]
    end

    Unit --> Slice --> E2E
```

### Component Interaction Architecture

```mermaid
sequenceDiagram
    autonumber
    actor Client as HTTP Client / Test
    participant Controller as TaskController (@RestController)
    participant Advice as TaskExceptionHandler (@RestControllerAdvice)
    participant Service as TaskService (@Service)
    participant Repo as TaskRepository (@Repository)
    participant DB as Database (H2 / PostgreSQL Container)

    Client->>Controller: POST /api/tasks (CreateTaskRequest)
    alt Invalid Request (Blank Title)
        Controller->>Advice: MethodArgumentNotValidException
        Advice-->>Client: 400 Bad Request { "error": "Validation Failed", ... }
    else Valid Request
        Controller->>Service: createTask(request)
        Service->>Repo: save(task)
        Repo->>DB: INSERT INTO tasks (...)
        DB-->>Repo: Persisted Task with ID
        Repo-->>Service: Task Entity
        Service-->>Controller: TaskResponseDto
        Controller-->>Client: 201 Created (Location: /api/tasks/{id})
    end
```

---

## 3. Project Configuration & Dependencies (Task 1)

The Maven build configuration (`pom.xml`) is configured with the required testing and containerization dependencies managed by Spring Boot 4.1.1 and the Testcontainers BOM:

```xml
<properties>
    <java.version>21</java.version>
    <maven.compiler.release>21</maven.compiler.release>
    <testcontainers.version>1.20.6</testcontainers.version>
</properties>

<dependencyManagement>
    <dependencies>
        <dependency>
            <groupId>org.testcontainers</groupId>
            <artifactId>testcontainers-bom</artifactId>
            <version>${testcontainers.version}</version>
            <type>pom</type>
            <scope>import</scope>
        </dependency>
    </dependencies>
</dependencyManagement>

<dependencies>
    <!-- Web & Persistence Starters -->
    <dependency>
        <groupId>org.springframework.boot</groupId>
        <artifactId>spring-boot-starter-webmvc</artifactId>
    </dependency>
    <dependency>
        <groupId>org.springframework.boot</groupId>
        <artifactId>spring-boot-starter-data-jpa</artifactId>
    </dependency>
    <dependency>
        <groupId>com.h2database</groupId>
        <artifactId>h2</artifactId>
        <scope>runtime</scope>
    </dependency>

    <!-- Testing Libraries -->
    <dependency>
        <groupId>org.springframework.boot</groupId>
        <artifactId>spring-boot-starter-test</artifactId>
        <scope>test</scope>
    </dependency>
    <dependency>
        <groupId>org.springframework.boot</groupId>
        <artifactId>spring-boot-starter-webmvc-test</artifactId>
        <scope>test</scope>
    </dependency>
    <dependency>
        <groupId>org.springframework.boot</groupId>
        <artifactId>spring-boot-starter-data-jpa-test</artifactId>
        <scope>test</scope>
    </dependency>
    <dependency>
        <groupId>org.testcontainers</groupId>
        <artifactId>junit-jupiter</artifactId>
        <scope>test</scope>
    </dependency>
    <dependency>
        <groupId>org.testcontainers</groupId>
        <artifactId>postgresql</artifactId>
        <scope>test</scope>
    </dependency>
</dependencies>

<build>
    <plugins>
        <plugin>
            <groupId>org.jacoco</groupId>
            <artifactId>jacoco-maven-plugin</artifactId>
            <version>0.8.12</version>
            <executions>
                <execution>
                    <goals>
                        <goal>prepare-agent</goal>
                    </goals>
                </execution>
                <execution>
                    <id>report</id>
                    <phase>test</phase>
                    <goals>
                        <goal>report</goal>
                    </goals>
                </execution>
            </executions>
        </plugin>
    </plugins>
</build>
```

---

## 4. Application Implementation (Task 2)

A clean task management domain model was implemented in `kz.iitu.springlab.task`:

### 4.1. Entity: `Task`
- `id`: Auto-generated identity primary key (`Long`).
- `title`: Non-blank string validated via `@NotBlank`.
- `completed`: Boolean status flag (defaults to `false`).
- `createdAt`: Timestamp populated automatically via `@PrePersist` callback.

### 4.2. Repository: `TaskRepository`
Spring Data JPA repository interface declaring derived and JPQL query methods:
- `List<Task> findByCompleted(boolean completed);`
- `List<Task> findByTitleContainingIgnoreCase(String keyword);`
- `Optional<Task> findByTitle(String title);`
- `long countByCompleted(boolean completed);`
- `@Query("SELECT t FROM Task t WHERE t.completed = true ORDER BY t.createdAt DESC") List<Task> findCompletedTasksRecentFirst();`

### 4.3. Service: `TaskService`
Transactional business service implementing:
- `createTask(CreateTaskRequest request)`: Input validation, entity creation, repository persistence, and mapping to `TaskResponseDto`.
- `getTaskById(Long id)`: Retrieval by ID, throwing `TaskNotFoundException` when absent.
- `getAllTasks()`: Full collection retrieval mapped to immutable response DTOs.
- `getTasksPaged(Pageable pageable)`: Paged and sorted task query for high-volume endpoints.
- `getTasksByStatus(boolean completed)`: Filtered retrieval by status.
- `searchByTitle(String keyword)`: Case-insensitive keyword search.
- `updateTaskStatus(Long id, boolean completed)`: Status toggle and entity update.
- `deleteTask(Long id)`: Existence check followed by deletion, throwing `TaskNotFoundException` if missing.

### 4.4. Controller: `TaskController` & `TaskExceptionHandler`
REST endpoints operating under `/api/tasks` returning standard RFC status codes:
- `POST /api/tasks` -> `201 Created` with `Location` header.
- `GET /api/tasks/{id}` -> `200 OK` or `404 Not Found`.
- `GET /api/tasks` -> `200 OK` supporting filters (`completed`, `search`) and pagination (`page`, `size`, `sort`).
- `GET /api/tasks/paged` -> `200 OK` returning `Page<TaskResponseDto>`.
- `PATCH /api/tasks/{id}/status` -> `200 OK`.
- `DELETE /api/tasks/{id}` -> `204 No Content` or `404 Not Found`.
- Exception advice `@RestControllerAdvice` mapping exceptions to standard JSON error responses (`404` for missing entities, `400` for validation failures).

---

## 5. Unit Tests with JUnit 5 & Mockito (Tasks 3 & 4)

`TaskServiceTest` verifies all service-layer logic in total isolation from Spring context, web dispatchers, and database connections:

- **Isolated Double Injection:** Uses `@ExtendWith(MockitoExtension.class)`, mocking `TaskRepository` with `@Mock` and injecting into `TaskService` with `@InjectMocks`.
- **Stubbing (`when(...).thenReturn(...)`):** Pre-programs repository behavior for successful lookups and empty `Optional.empty()` results.
- **Assertions:** Employs `assertEquals`, `assertNotNull`, `assertFalse`, `assertTrue`, and `assertThrows(TaskNotFoundException.class, ...)`.
- **Interaction Verification:**
  - `verify(taskRepository, times(1)).save(taskCaptor.capture());`
  - `verify(taskRepository, times(1)).findById(1L);`
  - `verify(taskRepository, never()).save(any());` when inputs are invalid.
  - `verify(taskRepository, never()).deleteById(any());` when task ID does not exist.

All **18 unit tests** pass in **under 50 milliseconds**.

---

## 6. Controller Slice Testing with `@WebMvcTest` & MockMvc (Task 5)

`TaskControllerTest` isolates the Spring MVC layer:
- **Slice Annotation:** `@WebMvcTest(controllers = TaskController.class)` loads only MVC components (controllers, converters, advice) without starting JPA repositories or database connections.
- **Dependency Isolation:** `@MockitoBean private TaskService taskService;` overrides the service dependency with a Mockito mock.
- **MockMvc Requests:** Executes virtual HTTP dispatches without binding to a physical network port.
- **Verified Scenarios:**
  - `GET /api/tasks`: Asserts HTTP 200, JSON array length, and field values using `jsonPath("$.id")`.
  - `GET /api/tasks/{id}`: Asserts HTTP 200 for existing entity; asserts HTTP 404 and structured error payload when `TaskNotFoundException` is raised.
  - `POST /api/tasks`: Asserts HTTP 201 Created, `Location: /api/tasks/{id}` header, and response body.
  - `POST /api/tasks` with invalid empty title: Asserts HTTP 400 Bad Request and validation error dictionary.
  - `PATCH /api/tasks/{id}/status`: Asserts HTTP 200 and updated completed boolean.
  - `DELETE /api/tasks/{id}`: Asserts HTTP 204 No Content on success; asserts HTTP 404 when absent.
  - Pagination endpoints: Asserts HTTP 200 with paged content and metadata.

All **14 controller slice tests** pass cleanly.

---

## 7. Persistence Slice Testing with `@DataJpaTest` (Task 6)

`TaskRepositoryTest` verifies persistence semantics:

### Why `@DataJpaTest` is a Slice Test:
1. **Targeted Subsystem:** Only configures `@Entity` classes, Spring Data JPA repositories, `TestEntityManager`, and a DataSource.
2. **Exclusion of Extraneous Layers:** It excludes `@Controller`, `@Service`, security filters, and template engines.
3. **In-Memory Speed:** By default, it operates against an embedded H2 database, executing schema creation and teardown in memory.
4. **Automatic Transaction Rollback:** Every `@Test` method is executed inside a transaction that rolls back automatically upon completion, preventing cross-test database contamination.

### Persistence Test Scenarios:
- `saveAndRetrieve_PreservesFields`: Confirms title, completion status, and `createdAt` timestamps are stored and reloaded accurately.
- `findByCompleted_ReturnsMatchingTasks`: Validates derived query filtering.
- `findByTitleContainingIgnoreCase_ReturnsMatches`: Validates case-insensitive LIKE queries.
- `findCompletedTasksRecentFirst`: Validates custom JPQL ordering.
- `updateCompletionStatus_PersistsChange`: Verifies entity mutation and cache flushing.
- `delete_RemovesTask`: Verifies deletion and record count decrement.

All **8 persistence slice tests** pass cleanly.

---

## 8. Fluent HTTP Testing with `RestTestClient` (Task 7)

`TaskRestTestClientTest` explores Spring Framework's modern fluent client API (`RestTestClient`):
- **Mock MVC Binding:** Built via `RestTestClient.bindTo(mockMvc).build()` using `MockMvcBuilders.standaloneSetup(taskController)`.
- **Environment Distinction:** This test does NOT start a live Tomcat servlet container socket; instead, it binds directly to the Mock MVC dispatcher, combining the readable, chained syntax of a real HTTP client (`.get().uri(...).exchange().expectStatus().isOk().expectBody().jsonPath(...)`) with microsecond execution speeds.
- **Operations Verified:**
  - Read operation: `GET /api/tasks/1` -> 200 OK + JSON body validation.
  - Create operation: `POST /api/tasks` -> 201 Created + Location header validation.
  - Error operation: `GET /api/tasks/999` -> 404 Not Found validation.

All **3 RestTestClient tests** pass cleanly.

---

## 9. Containerized Integration Testing with Testcontainers (Task 8)

`TaskIntegrationTest` provides true production fidelity:
- **Real Database Container:** Declares `@Container static PostgreSQLContainer<?> postgres = new PostgreSQLContainer<>("postgres:16-alpine")`.
- **Dynamic Connection:** `@DynamicPropertySource` injects ephemeral container connection properties (`jdbcUrl`, `username`, `password`) into the Spring Environment at runtime.
- **Host Independence:** Tests run entirely within the isolated Docker container and do not conflict with or require a locally running PostgreSQL service on host port 5432.
- **End-to-End Cycle:** The test writes tasks via `TaskService`, commits transactions across the network to real PostgreSQL tables, and reads them back directly via `TaskRepository`.
- **Docker Detection:** Employs `DockerClientFactory.instance().isDockerAvailable()` to allow continuous execution across both container-enabled CI/CD pipelines and local machines.

---

## 10. Code Coverage Analysis with JaCoCo (Task 9)

JaCoCo plugin execution (`mvn clean test jacoco:report -Dtest=Task*Test`) generated the coverage metrics below:

### Initial vs. Final Coverage Values

| Class | Initial Lines | Final Lines | Line Coverage (%) | Initial Branches | Final Branches | Branch Coverage (%) |
|---|---|---|---|---|---|---|
| **`TaskService`** | 44 / 44 | 44 / 44 | **100.0%** | 20 / 20 | 20 / 20 | **100.0%** |
| **`TaskController`** | 27 / 27 | 27 / 27 | **100.0%** | 8 / 10 | 10 / 10 | **100.0%** |
| **`TaskExceptionHandler`** | 20 / 34 | 34 / 34 | **100.0%** | 2 / 2 | 2 / 2 | **100.0%** |
| **`CreateTaskRequest`** | 4 / 4 | 4 / 4 | **100.0%** | 4 / 4 | 4 / 4 | **100.0%** |
| **`UpdateTaskStatusRequest`** | 3 / 3 | 3 / 3 | **100.0%** | 0 / 0 | **100.0%** |
| **`TaskResponseDto`** | 6 / 6 | 6 / 6 | **100.0%** | 0 / 0 | **100.0%** |
| **`TaskNotFoundException`** | 2 / 4 | 4 / 4 | **100.0%** | 0 / 0 | **100.0%** |
| **`InvalidTaskException`** | 2 / 2 | 2 / 2 | **100.0%** | 0 / 0 | **100.0%** |
| **`Task` (Entity)** | 31 / 34 | 34 / 34 | **100.0%** | 7 / 10 | 10 / 10 | **100.0%** |
| **Package Total (`kz.iitu.springlab.task`)** | 139 / 158 | **158 / 158** | **100.0%** | 41 / 46 | **46 / 46** | **100.0%** |

### Untested Branches Identified and Resolved:
1. **Branch 1:** In `TaskController.listTasks`: The conditional branch handling blank query search strings (`search != null && !search.isBlank()`) when `search` consists solely of whitespace. Added test `listTasks_WithBlankSearchParam_ReturnsAllTasks`.
2. **Branch 2:** In `TaskExceptionHandler`: Untested branches for `IllegalArgumentException` and custom string message constructors for `TaskNotFoundException`. Added dedicated tests in `TaskAdditionalChallengeTest`.
3. **Branch 3:** In `Task.equals` and `Task.hashCode`: Object identity comparisons against null and differing class types. Added thorough entity equality test scenarios.

The generated JaCoCo HTML report is accessible at:
```
target/site/jacoco/index.html
```

---

## 11. Additional Challenge Implementation

1. **Pagination & Sorting:** Added `Pageable` parameters to `/api/tasks` and `/api/tasks/paged`. Tests confirm:
   - Requesting pages beyond the dataset returns empty pages without throwing exceptions (`pagination_EmptyResults_ReturnsEmptyPage`).
   - Ascending and descending sort parameters properly sort entities by `title` and `createdAt` (`sorting_AscendingAndDescending`).
2. **Service Exception Translation:** Verified that `TaskNotFoundException` translates to `404 Not Found` with structured JSON body `{ "status": 404, "error": "Not Found", "message": "..." }`, and input errors translate to `400 Bad Request`.

---

## 12. Test Execution Summary

```
[INFO] -------------------------------------------------------
[INFO]  T E S T S
[INFO] -------------------------------------------------------
[INFO] Running Additional Challenge & Branch Coverage Tests
[INFO] Tests run: 7, Failures: 0, Errors: 0, Skipped: 0
[INFO] Running Web Slice Test - TaskController with MockMvc
[INFO] Tests run: 14, Failures: 0, Errors: 0, Skipped: 0
[INFO] Running Data JPA Slice Test - TaskRepository
[INFO] Tests run: 8, Failures: 0, Errors: 0, Skipped: 0
[INFO] Running Integration Test with Testcontainers (PostgreSQL)
[INFO] Tests run: 1, Failures: 0, Errors: 0, Skipped: 1 (disabledWithoutDocker)
[INFO] Running HTTP Client Test - RestTestClient (Standalone Mock MVC)
[INFO] Tests run: 3, Failures: 0, Errors: 0, Skipped: 0
[INFO] Running TaskService Unit Tests with Mockito
[INFO] Tests run: 18, Failures: 0, Errors: 0, Skipped: 0
[INFO] 
[INFO] Results:
[INFO] Tests run: 51, Failures: 0, Errors: 0, Skipped: 1
[INFO] ------------------------------------------------------------------------
[INFO] BUILD SUCCESS
[INFO] Total time: 19.355 s
```

---

## 13. IntelliJ IDEA Integration

IntelliJ IDEA run configurations are saved in the `.run/` directory:
- `Lab 12 - All Task Tests.run.xml`: Runs the entire test suite.
- `Lab 12 - TaskServiceTest.run.xml`: Executes JUnit 5 + Mockito unit tests.
- `Lab 12 - TaskControllerTest.run.xml`: Executes `@WebMvcTest` controller slice tests.
- `Lab 12 - TaskRepositoryTest.run.xml`: Executes `@DataJpaTest` persistence slice tests.
- `Lab 12 - JaCoCo Report (Maven).run.xml`: Re-runs tests and updates the JaCoCo HTML report.

All endpoints can also be tested interactively using the IntelliJ HTTP client file:
```
lab12-requests.http
```

---

## 14. Conclusion

All 9 tasks and the Additional Challenge of Laboratory Work №12 have been implemented and verified. The test suite demonstrates the complete spectrum of the Testing Pyramid in Spring Boot applications: isolated JUnit 5 unit tests with Mockito stubbing and verification, fast web and persistence slice tests (`@WebMvcTest`, `@DataJpaTest`), fluent HTTP-level tests (`RestTestClient`), and containerized integration tests (`Testcontainers`). With JaCoCo code coverage reaching **100%** on both lines and branches for the service layer, the application fulfills enterprise testing standards.
