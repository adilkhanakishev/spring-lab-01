# Spring Boot Task Management Application — Testing Lab 12

**Author:** Akishev Adilkhan (Акишев Адильхан)  
**Group:** IS-2406 (IT1-2406)  
**Institution:** International Information Technology University (IITU)  
**Course:** RWPSF 3305 — Web Application Development with Spring Framework  

---

## 1. Project Overview

This project implements a task-management REST API (`/api/tasks`) built with Spring Boot, Spring Data JPA, and Hibernate, along with a comprehensive automated test suite demonstrating the **Testing Pyramid**:
- **Unit Tests with JUnit 5 & Mockito**: Isolated service tests verifying business logic, argument validations, and repository interactions.
- **Web Slice Tests with `@WebMvcTest` & MockMvc**: Targeted testing of the HTTP/MVC controller layer, JSON serialization, HTTP status codes, and validation advice.
- **Persistence Slice Tests with `@DataJpaTest`**: High-performance tests verifying Spring Data JPA query derivations, entity lifecycle, and custom queries.
- **Fluent HTTP Tests with `RestTestClient`**: Modern HTTP client testing against MockMvc standalone setups without starting full servlet containers.
- **Integration Tests with Testcontainers**: PostgreSQL containerized integration testing verifying real SQL database persistence.
- **Code Coverage with JaCoCo**: Automated reporting demonstrating 100% line coverage and 100% branch coverage on the service layer.
- **Additional Challenge**: Pagination (`Pageable`), sorting, and centralized `@RestControllerAdvice` error handling.

---

## 2. Running Automated Tests

### 2.1. Run All Lab 12 Task Tests
To run all unit, slice, HTTP, and integration tests for the task package:
```bash
mvn test -Dtest=Task*Test
```

### 2.2. Run Specific Test Layers

1. **Unit Tests (TaskService with Mockito):**
   ```bash
   mvn test -Dtest=TaskServiceTest
   ```

2. **Web Layer Slice Test (TaskController with MockMvc):**
   ```bash
   mvn test -Dtest=TaskControllerTest
   ```

3. **Data JPA Slice Test (TaskRepository with H2):**
   ```bash
   mvn test -Dtest=TaskRepositoryTest
   ```

4. **HTTP Client Test (RestTestClient):**
   ```bash
   mvn test -Dtest=TaskRestTestClientTest
   ```

5. **Integration Test (Testcontainers with PostgreSQL):**
   ```bash
   mvn test -Dtest=TaskIntegrationTest
   ```

6. **Additional Challenge & Branch Coverage Tests:**
   ```bash
   mvn test -Dtest=TaskAdditionalChallengeTest
   ```

---

## 3. Generating Code Coverage Reports (JaCoCo)

Run the test suite and trigger the JaCoCo report goal:
```bash
mvn clean test jacoco:report -Dtest=Task*Test
```

The HTML report will be generated at:
```
target/site/jacoco/index.html
```
Open `target/site/jacoco/index.html` in any web browser to view the interactive statement, branch, line, and method coverage breakdown.

---

## 4. IntelliJ IDEA Run Configurations

Pre-configured IntelliJ IDEA Run Configurations are provided in the `.run/` directory:
- **`Lab 12 - All Task Tests`**: Runs all test classes in `kz.iitu.springlab.task`.
- **`Lab 12 - TaskServiceTest`**: Runs the JUnit 5 + Mockito service test suite.
- **`Lab 12 - TaskControllerTest`**: Runs the `@WebMvcTest` MockMvc controller test suite.
- **`Lab 12 - TaskRepositoryTest`**: Runs the `@DataJpaTest` persistence test suite.
- **`Lab 12 - JaCoCo Report (Maven)`**: Executes `test jacoco:report` directly from IntelliJ IDEA.

To run: Open the Run Configurations dropdown in IntelliJ IDEA's toolbar and click the **Run** or **Debug** button.

---

## 5. Manual Testing via HTTP Client

An IntelliJ IDEA HTTP Client file is available at:
```
lab12-requests.http
```
You can execute requests directly against `http://localhost:8080/api/tasks` using IntelliJ's built-in HTTP client editor.
