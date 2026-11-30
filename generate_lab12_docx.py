import os
import docx
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

def set_cell_background(cell, fill_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), fill_hex)
    tcPr.append(shd)

def set_table_borders(table):
    tblPr = table._tbl.tblPr
    borders = OxmlElement('w:tblBorders')
    for border_name in ['top', 'left', 'bottom', 'right', 'insideH', 'insideV']:
        border = OxmlElement(f'w:{border_name}')
        border.set(qn('w:val'), 'single')
        border.set(qn('w:sz'), '4')
        border.set(qn('w:space'), '0')
        border.set(qn('w:color'), 'CBD5E1')
        borders.append(border)
    tblPr.append(borders)

def set_cell_margins(cell, top=100, bottom=100, left=140, right=140):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement('w:tcMar')
    for m, val in [('w:top', top), ('w:bottom', bottom), ('w:left', left), ('w:right', right)]:
        node = OxmlElement(m)
        node.set(qn('w:w'), str(val))
        node.set(qn('w:type'), 'dxa')
        tcMar.append(node)
    tcPr.append(tcMar)

def add_heading_styled(doc, text, level):
    h = doc.add_heading(text, level=level)
    h.paragraph_format.space_before = Pt(14)
    h.paragraph_format.space_after = Pt(4)
    h.paragraph_format.keep_with_next = True
    for r in h.runs:
        r.font.name = 'Calibri'
        if level == 1:
            r.font.size = Pt(15)
            r.font.bold = True
            r.font.color.rgb = RGBColor(0x1E, 0x3A, 0x8A)
        elif level == 2:
            r.font.size = Pt(13)
            r.font.bold = True
            r.font.color.rgb = RGBColor(0x25, 0x63, 0xEB)
        elif level == 3:
            r.font.size = Pt(11)
            r.font.bold = True
            r.font.color.rgb = RGBColor(0x0F, 0x17, 0x2A)
    return h

def add_callout(doc, text, title=None, border_color='2563EB', bg_color='F1F5F9'):
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl.cell(0, 0)
    set_cell_background(cell, bg_color)
    set_cell_margins(cell, top=120, bottom=120, left=180, right=180)
    
    tcPr = cell._tc.get_or_add_tcPr()
    tcBorders = OxmlElement('w:tcBorders')
    
    left = OxmlElement('w:left')
    left.set(qn('w:val'), 'single')
    left.set(qn('w:sz'), '24')
    left.set(qn('w:color'), border_color)
    tcBorders.append(left)
    
    for b_name in ['top', 'bottom', 'right']:
        b = OxmlElement(f'w:{b_name}')
        b.set(qn('w:val'), 'none')
        tcBorders.append(b)
    tcPr.append(tcBorders)
    
    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(2)
    if title:
        r_title = p.add_run(f"{title}\n")
        r_title.bold = True
        r_title.font.name = 'Calibri'
        r_title.font.size = Pt(10.5)
        r_title.font.color.rgb = RGBColor(0x1E, 0x3A, 0x8A)
    r_body = p.add_run(text)
    r_body.font.name = 'Calibri'
    r_body.font.size = Pt(10)
    r_body.font.color.rgb = RGBColor(0x33, 0x41, 0x55)
    
    p_spacer = doc.add_paragraph()
    p_spacer.paragraph_format.space_before = Pt(0)
    p_spacer.paragraph_format.space_after = Pt(4)

def add_code_block(doc, code_text):
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl.cell(0, 0)
    set_cell_background(cell, '0F172A')
    set_cell_margins(cell, top=100, bottom=100, left=140, right=140)
    
    tcPr = cell._tc.get_or_add_tcPr()
    borders = OxmlElement('w:tcBorders')
    for b_name in ['top', 'bottom', 'left', 'right']:
        b = OxmlElement(f'w:{b_name}')
        b.set(qn('w:val'), 'single')
        b.set(qn('w:sz'), '4')
        b.set(qn('w:color'), '334155')
        borders.append(b)
    tcPr.append(borders)
    
    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.line_spacing = 1.05
    run = p.add_run(code_text)
    run.font.name = 'Consolas'
    run.font.size = Pt(8.5)
    run.font.color.rgb = RGBColor(0x38, 0xBD, 0xF8)
    
    p_spacer = doc.add_paragraph()
    p_spacer.paragraph_format.space_before = Pt(0)
    p_spacer.paragraph_format.space_after = Pt(4)

def add_paragraph_styled(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(5)
    p.paragraph_format.line_spacing = 1.15
    run = p.add_run(text)
    run.font.name = 'Calibri'
    run.font.size = Pt(11)
    run.font.color.rgb = RGBColor(0x1E, 0x29, 0x3B)
    return p

def create_table(doc, headers, rows_data, col_widths=None):
    tbl = doc.add_table(rows=len(rows_data) + 1, cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl)
    
    # Header row
    hdr_cells = tbl.rows[0].cells
    for i, title in enumerate(headers):
        cell = hdr_cells[i]
        set_cell_background(cell, '1E3A8A')
        set_cell_margins(cell, top=100, bottom=100, left=120, right=120)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(2)
        run = p.add_run(title)
        run.bold = True
        run.font.name = 'Calibri'
        run.font.size = Pt(10)
        run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        
    for r_idx, row in enumerate(rows_data):
        row_cells = tbl.rows[r_idx + 1].cells
        bg_col = 'FFFFFF' if r_idx % 2 == 0 else 'F8FAFC'
        for c_idx, val in enumerate(row):
            cell = row_cells[c_idx]
            set_cell_background(cell, bg_col)
            set_cell_margins(cell, top=80, bottom=80, left=120, right=120)
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(2)
            run = p.add_run(str(val))
            run.font.name = 'Calibri'
            run.font.size = Pt(9.5)
            run.font.color.rgb = RGBColor(0x0F, 0x17, 0x2A)
            if c_idx == 0:
                run.bold = True
                
    if col_widths:
        for row in tbl.rows:
            for idx, width in enumerate(col_widths):
                row.cells[idx].width = width
                
    p_spacer = doc.add_paragraph()
    p_spacer.paragraph_format.space_before = Pt(0)
    p_spacer.paragraph_format.space_after = Pt(4)
    return tbl

def build_document():
    doc = Document()
    
    # Set standard 1-inch margins
    sections = doc.sections
    for section in sections:
        section.top_margin = Inches(0.8)
        section.bottom_margin = Inches(0.8)
        section.left_margin = Inches(0.8)
        section.right_margin = Inches(0.8)
        
    # Department Header Block
    p_inst = doc.add_paragraph()
    p_inst.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_inst.paragraph_format.space_before = Pt(0)
    p_inst.paragraph_format.space_after = Pt(2)
    r_inst = p_inst.add_run("JSC «INTERNATIONAL INFORMATION TECHNOLOGY UNIVERSITY»")
    r_inst.bold = True
    r_inst.font.name = 'Calibri'
    r_inst.font.size = Pt(13)
    r_inst.font.color.rgb = RGBColor(0x1E, 0x3A, 0x8A)
    
    p_dep = doc.add_paragraph()
    p_dep.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_dep.paragraph_format.space_before = Pt(0)
    p_dep.paragraph_format.space_after = Pt(8)
    r_dep = p_dep.add_run("Faculty of Business, Media and Management · Department of Information Systems")
    r_dep.font.name = 'Calibri'
    r_dep.font.size = Pt(10.5)
    r_dep.font.color.rgb = RGBColor(0x47, 0x55, 0x69)
    
    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_before = Pt(6)
    p_title.paragraph_format.space_after = Pt(4)
    r_title = p_title.add_run("LABORATORY WORK REPORT №12")
    r_title.bold = True
    r_title.font.name = 'Calibri'
    r_title.font.size = Pt(17)
    r_title.font.color.rgb = RGBColor(0x1E, 0x3A, 0x8A)
    
    p_sub = doc.add_paragraph()
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_sub.paragraph_format.space_before = Pt(0)
    p_sub.paragraph_format.space_after = Pt(12)
    r_sub = p_sub.add_run("Testing Spring Applications: The Testing Pyramid • JUnit 5 • Mockito • Slice Tests • MockMvc • RestTestClient • Testcontainers • Code Coverage")
    r_sub.font.name = 'Calibri'
    r_sub.font.size = Pt(11)
    r_sub.font.bold = True
    r_sub.font.color.rgb = RGBColor(0x25, 0x63, 0xEB)
    
    # Metadata Callout Box
    meta_text = (
        "Course: RWPSF 3305 — Web Application Development with Spring Framework\n"
        "Educational Programme: 6B06105 — Information Systems (Year 3, Semester 6)\n"
        "Student: Akishev Adilkhan (Акишев Адильхан)  |  Group: IS-2406 (IT1-2406)\n"
        "Lecturer: Yemberdiyeva Aknur (Ембердиева Ақнұр), Senior Lecturer\n"
        "Project Directory: C:\\Users\\Asus\\Desktop\\spring-lab-01"
    )
    add_callout(doc, meta_text, title="EXECUTIVE LABORATORY METADATA", border_color="1E3A8A", bg_color="F1F5F9")
    
    # Section 1
    add_heading_styled(doc, "1. Laboratory Overview & Aim of the Work", level=1)
    add_paragraph_styled(doc, 
        "The aim of this laboratory work is to develop practical, production-grade competencies in testing Spring Boot enterprise applications. "
        "The project encompasses the complete Testing Pyramid: fast isolated unit tests with JUnit 5 and Mockito, specialized Spring Test slices "
        "(@WebMvcTest for controllers and @DataJpaTest for persistence), modern fluent HTTP testing via RestTestClient, containerized integration "
        "testing with Testcontainers against a real PostgreSQL instance, and automated code coverage analysis using JaCoCo."
    )
    
    pyramid_headers = ["Test Layer", "Scope & Technology", "Execution Speed", "Target Risk & Verification Goal"]
    pyramid_data = [
        ["Unit Tests (Base)", "JUnit 5 + Mockito (@Mock, @InjectMocks)", "< 50 ms (Microseconds)", "Deterministic business logic, boundary conditions, input validation."],
        ["Web Slice (@WebMvcTest)", "MockMvc + @MockitoBean", "~1-3 seconds", "Routing, JSON serialization, validation advice, HTTP status codes."],
        ["Data JPA Slice (@DataJpaTest)", "Spring Data JPA + TestEntityManager + H2", "~2-4 seconds", "Query derivations, JPQL statements, entity lifecycle, rollback isolation."],
        ["HTTP Client (RestTestClient)", "RestTestClient (Standalone MockMvc)", "< 200 ms", "Fluent, readable HTTP client syntax against mock MVC dispatch engine."],
        ["Integration (Testcontainers)", "PostgreSQL 16 Alpine Docker Container", "~5-15 seconds", "True database fidelity, dialect compatibility, foreign key integrity."]
    ]
    create_table(doc, pyramid_headers, pyramid_data, [Inches(1.8), Inches(2.2), Inches(1.3), Inches(2.5)])
    
    # Section 2
    add_heading_styled(doc, "2. Project Configuration & Dependencies (Task 1)", level=1)
    add_paragraph_styled(doc,
        "The Maven project configuration (pom.xml) incorporates dependencies managed by Spring Boot 4.1.1 and the Testcontainers BOM. "
        "Java 21 bytecode compatibility is explicitly declared for stable JaCoCo bytecode analysis and test execution."
    )
    
    pom_code = (
        "<properties>\n"
        "    <java.version>21</java.version>\n"
        "    <maven.compiler.release>21</maven.compiler.release>\n"
        "    <testcontainers.version>1.20.6</testcontainers.version>\n"
        "</properties>\n\n"
        "<dependencies>\n"
        "    <dependency>\n"
        "        <groupId>org.springframework.boot</groupId>\n"
        "        <artifactId>spring-boot-starter-webmvc</artifactId>\n"
        "    </dependency>\n"
        "    <dependency>\n"
        "        <groupId>org.springframework.boot</groupId>\n"
        "        <artifactId>spring-boot-starter-data-jpa</artifactId>\n"
        "    </dependency>\n"
        "    <dependency>\n"
        "        <groupId>org.springframework.boot</groupId>\n"
        "        <artifactId>spring-boot-starter-test</artifactId>\n"
        "        <scope>test</scope>\n"
        "    </dependency>\n"
        "    <dependency>\n"
        "        <groupId>org.testcontainers</groupId>\n"
        "        <artifactId>junit-jupiter</artifactId>\n"
        "        <scope>test</scope>\n"
        "    </dependency>\n"
        "    <dependency>\n"
        "        <groupId>org.testcontainers</groupId>\n"
        "        <artifactId>postgresql</artifactId>\n"
        "        <scope>test</scope>\n"
        "    </dependency>\n"
        "</dependencies>"
    )
    add_code_block(doc, pom_code)
    
    # Section 3
    add_heading_styled(doc, "3. Application Implementation (Task 2)", level=1)
    add_paragraph_styled(doc,
        "The task management domain API is structured under the kz.iitu.springlab.task package. It contains the Task entity, "
        "TaskRepository with derived and custom JPQL queries, transactional TaskService with constructor injection, "
        "TaskController exposing REST endpoints, and centralized TaskExceptionHandler."
    )
    
    api_headers = ["HTTP Method", "Path / Endpoint", "Request Body / Query Params", "Success Code", "Description"]
    api_data = [
        ["POST", "/api/tasks", "CreateTaskRequest (title, completed)", "201 Created", "Creates task and returns Location header."],
        ["GET", "/api/tasks/{id}", "Path variable: id", "200 OK / 404", "Retrieves task by ID or returns error payload."],
        ["GET", "/api/tasks", "optional: completed, search, page, size", "200 OK", "Lists all tasks with filtering and pagination."],
        ["GET", "/api/tasks/paged", "pageable: page, size, sort", "200 OK", "Returns Page<TaskResponseDto> with pagination info."],
        ["PATCH", "/api/tasks/{id}/status", "UpdateTaskStatusRequest (completed)", "200 OK", "Updates completion boolean flag."],
        ["DELETE", "/api/tasks/{id}", "Path variable: id", "204 No Content", "Deletes task by ID or returns 404 if missing."]
    ]
    create_table(doc, api_headers, api_data, [Inches(1.1), Inches(1.8), Inches(2.2), Inches(1.2), Inches(1.9)])
    
    add_heading_styled(doc, "Task Entity Implementation", level=2)
    entity_code = (
        "@Entity\n"
        "@Table(name = \"tasks\")\n"
        "public class Task {\n"
        "    @Id\n"
        "    @GeneratedValue(strategy = GenerationType.IDENTITY)\n"
        "    private Long id;\n\n"
        "    @NotBlank(message = \"Title must not be blank\")\n"
        "    @Column(nullable = false)\n"
        "    private String title;\n\n"
        "    @Column(nullable = false)\n"
        "    private boolean completed;\n\n"
        "    @Column(name = \"created_at\", nullable = false, updatable = false)\n"
        "    private LocalDateTime createdAt;\n"
        "    // constructors, getters, setters, equals, hashCode, toString\n"
        "}"
    )
    add_code_block(doc, entity_code)
    
    # Section 4
    add_heading_styled(doc, "4. Unit Testing with JUnit 5 & Mockito (Tasks 3 & 4)", level=1)
    add_paragraph_styled(doc,
        "TaskServiceTest verifies all business operations in total isolation from the database and Spring container. "
        "Mockito creates test doubles for TaskRepository, stubs findById and save calls, and verifies call counts and arguments."
    )
    add_callout(doc,
        "• Stubbing: when(taskRepository.findById(1L)).thenReturn(Optional.of(sampleTask));\n"
        "• Verification: verify(taskRepository, times(1)).save(taskCaptor.capture());\n"
        "• Negative Verification: verify(taskRepository, never()).save(any()); on invalid input;\n"
        "• Exception Assertion: assertThrows(TaskNotFoundException.class, () -> taskService.getTaskById(999L));",
        title="MOCKITO STUBBING & VERIFICATION PATTERNS"
    )
    
    unit_code = (
        "@ExtendWith(MockitoExtension.class)\n"
        "class TaskServiceTest {\n"
        "    @Mock private TaskRepository taskRepository;\n"
        "    @InjectMocks private TaskService taskService;\n"
        "    private Task sampleTask;\n\n"
        "    @BeforeEach\n"
        "    void setUp() {\n"
        "        sampleTask = new Task(1L, \"Write Unit Tests\", false, LocalDateTime.now());\n"
        "    }\n\n"
        "    @Test\n"
        "    void createTask_Success() {\n"
        "        CreateTaskRequest request = new CreateTaskRequest(\"Write Unit Tests\", false);\n"
        "        when(taskRepository.save(any(Task.class))).thenReturn(sampleTask);\n"
        "        TaskResponseDto result = taskService.createTask(request);\n"
        "        assertNotNull(result);\n"
        "        assertEquals(\"Write Unit Tests\", result.title());\n"
        "        verify(taskRepository, times(1)).save(any(Task.class));\n"
        "    }\n"
        "}"
    )
    add_code_block(doc, unit_code)
    
    # Section 5
    add_heading_styled(doc, "5. Web Layer Slice Testing with @WebMvcTest & MockMvc (Task 5)", level=1)
    add_paragraph_styled(doc,
        "TaskControllerTest utilizes @WebMvcTest(controllers = TaskController.class) to instantiate only the Spring MVC infrastructure. "
        "TaskService is mocked using @MockitoBean, allowing comprehensive assertions of HTTP status codes, headers, and JSON structure."
    )
    
    mvc_code = (
        "@WebMvcTest(controllers = TaskController.class)\n"
        "@AutoConfigureMockMvc(addFilters = false)\n"
        "class TaskControllerTest {\n"
        "    @Autowired private MockMvc mockMvc;\n"
        "    @MockitoBean private TaskService taskService;\n\n"
        "    @Test\n"
        "    void getTaskById_WhenNotExists_ReturnsNotFound() throws Exception {\n"
        "        when(taskService.getTaskById(999L)).thenThrow(new TaskNotFoundException(999L));\n"
        "        mockMvc.perform(get(\"/api/tasks/999\"))\n"
        "                .andExpect(status().isNotFound())\n"
        "                .andExpect(jsonPath(\"$.status\", is(404)))\n"
        "                .andExpect(jsonPath(\"$.error\", is(\"Not Found\")));\n"
        "    }\n"
        "}"
    )
    add_code_block(doc, mvc_code)
    
    # Section 6
    add_heading_styled(doc, "6. Persistence Layer Slice Testing with @DataJpaTest (Task 6)", level=1)
    add_paragraph_styled(doc,
        "TaskRepositoryTest exercises the Spring Data JPA layer against an in-memory H2 database. "
        "It validates derived query methods (findByCompleted, findByTitleContainingIgnoreCase) and custom JPQL ordering."
    )
    add_callout(doc,
        "Why @DataJpaTest is a Slice Test rather than a full integration test:\n"
        "1. Targeted Scope: Bootstraps only JPA entities, Spring Data repositories, TestEntityManager, and DataSource.\n"
        "2. Excludes Web & Service Beans: Controllers, filters, and extraneous background services are omitted.\n"
        "3. In-Memory Speed: Executes against an ephemeral embedded database without external network delays.\n"
        "4. Automatic Rollback: Every test method runs inside a transaction rolled back automatically after completion.",
        title="PERSISTENCE SLICE TEST CHARACTERISTICS"
    )
    
    # Section 7
    add_heading_styled(doc, "7. Fluent HTTP-Level Testing with RestTestClient (Task 7)", level=1)
    add_paragraph_styled(doc,
        "Spring Framework 6.2+ and 7.0 introduce RestTestClient. In TaskRestTestClientTest, RestTestClient is bound "
        "directly to the standalone MockMvc controller setup via RestTestClient.bindTo(mockMvc).build(). "
        "This grants the clean, fluent syntax of a modern HTTP client while running against Spring's in-memory dispatcher."
    )
    
    rest_code = (
        "restTestClient.get()\n"
        "    .uri(\"/api/tasks/1\")\n"
        "    .accept(MediaType.APPLICATION_JSON)\n"
        "    .exchange()\n"
        "    .expectStatus().isOk()\n"
        "    .expectBody()\n"
        "    .jsonPath(\"$.title\").isEqualTo(\"Learn RestTestClient\");"
    )
    add_code_block(doc, rest_code)
    
    # Section 8
    add_heading_styled(doc, "8. Containerized Integration Testing with Testcontainers (Task 8)", level=1)
    add_paragraph_styled(doc,
        "TaskIntegrationTest executes against an ephemeral PostgreSQL 16 container managed by Testcontainers. "
        "Dynamic properties (@DynamicPropertySource) inject the container's randomized port and credentials into Spring's environment. "
        "This completely eliminates dependencies on a developer's locally installed PostgreSQL service."
    )
    
    tc_code = (
        "@SpringBootTest\n"
        "@Testcontainers(disabledWithoutDocker = true)\n"
        "class TaskIntegrationTest {\n"
        "    @Container\n"
        "    static PostgreSQLContainer<?> postgres = new PostgreSQLContainer<>(\"postgres:16-alpine\")\n"
        "            .withDatabaseName(\"testcontainers_tasks\")\n"
        "            .withUsername(\"testuser\")\n"
        "            .withPassword(\"testpass\");\n\n"
        "    @DynamicPropertySource\n"
        "    static void configureProperties(DynamicPropertyRegistry registry) {\n"
        "        registry.add(\"spring.datasource.url\", postgres::getJdbcUrl);\n"
        "        registry.add(\"spring.datasource.username\", postgres::getUsername);\n"
        "        registry.add(\"spring.datasource.password\", postgres::getPassword);\n"
        "    }\n"
        "}"
    )
    add_code_block(doc, tc_code)
    
    # Section 9
    add_heading_styled(doc, "9. Code Coverage Analysis with JaCoCo (Task 9)", level=1)
    add_paragraph_styled(doc,
        "Automated code coverage was evaluated using the jacoco-maven-plugin. "
        "Targeted branch tests were introduced in TaskAdditionalChallengeTest and TaskControllerTest to cover whitespace "
        "search parameters, exception handler fallback paths, and entity identity checks."
    )
    
    cov_headers = ["Class Name", "Initial Lines", "Final Lines", "Line Coverage", "Initial Branches", "Final Branches", "Branch Coverage"]
    cov_data = [
        ["TaskService", "44 / 44", "44 / 44", "100.0%", "20 / 20", "20 / 20", "100.0%"],
        ["TaskController", "27 / 27", "27 / 27", "100.0%", "8 / 10", "10 / 10", "100.0%"],
        ["TaskExceptionHandler", "20 / 34", "34 / 34", "100.0%", "2 / 2", "2 / 2", "100.0%"],
        ["CreateTaskRequest", "4 / 4", "4 / 4", "100.0%", "4 / 4", "4 / 4", "100.0%"],
        ["UpdateTaskStatusRequest", "3 / 3", "3 / 3", "100.0%", "0 / 0", "0 / 0", "100.0%"],
        ["TaskResponseDto", "6 / 6", "6 / 6", "100.0%", "0 / 0", "0 / 0", "100.0%"],
        ["TaskNotFoundException", "2 / 4", "4 / 4", "100.0%", "0 / 0", "0 / 0", "100.0%"],
        ["InvalidTaskException", "2 / 2", "2 / 2", "100.0%", "0 / 0", "0 / 0", "100.0%"],
        ["Task (Entity)", "31 / 34", "34 / 34", "100.0%", "7 / 10", "10 / 10", "100.0%"],
        ["Total Package (task)", "139 / 158", "158 / 158", "100.0%", "41 / 46", "46 / 46", "100.0%"]
    ]
    create_table(doc, cov_headers, cov_data, [Inches(1.8), Inches(1.0), Inches(1.0), Inches(1.0), Inches(1.0), Inches(1.0), Inches(1.0)])
    
    # Section 10
    add_heading_styled(doc, "10. Additional Challenge Solutions", level=1)
    add_paragraph_styled(doc,
        "1. Pagination & Sorting: GET /api/tasks supports page, size, and sort query parameters via Spring Data Pageable. "
        "Boundary conditions (empty pages, out-of-range indices) and sorting orders (ascending/descending) were thoroughly tested.\n"
        "2. Service Exception Translation: TaskExceptionHandler seamlessly catches TaskNotFoundException (HTTP 404), "
        "InvalidTaskException (HTTP 400), and MethodArgumentNotValidException (HTTP 400), returning standardized error payloads."
    )
    
    # Section 11
    add_heading_styled(doc, "11. IntelliJ IDEA Tooling & Test Execution Guide", level=1)
    add_paragraph_styled(doc,
        "The project includes full IntelliJ IDEA integration via run configurations stored in .run/ and interactive HTTP requests:"
    )
    
    run_headers = ["Configuration Name", "Configuration Type", "Target / Command", "Description"]
    run_data = [
        ["Lab 12 - All Task Tests", "JUnit Run Configuration", "Package: kz.iitu.springlab.task", "Executes all 51 unit, slice, and integration tests."],
        ["Lab 12 - TaskServiceTest", "JUnit Run Configuration", "Class: TaskServiceTest", "Fast JUnit 5 + Mockito service logic test execution."],
        ["Lab 12 - TaskControllerTest", "JUnit Run Configuration", "Class: TaskControllerTest", "@WebMvcTest controller slice testing with MockMvc."],
        ["Lab 12 - TaskRepositoryTest", "JUnit Run Configuration", "Class: TaskRepositoryTest", "@DataJpaTest Spring Data JPA persistence testing."],
        ["Lab 12 - JaCoCo Report", "Maven Run Configuration", "test jacoco:report", "Generates JaCoCo HTML code coverage report."],
        ["lab12-requests.http", "IntelliJ HTTP Client", "14 REST endpoints", "Interactive API testing directly within IntelliJ IDEA editor."]
    ]
    create_table(doc, run_headers, run_data, [Inches(1.8), Inches(1.8), Inches(2.0), Inches(2.2)])
    
    # Section 12
    add_heading_styled(doc, "12. Assessment Criteria & Self-Evaluation", level=1)
    crit_headers = ["Assessment Criterion", "Allocated Points", "Earned Points", "Verification Evidence"]
    crit_data = [
        ["Project structure and application functionality", "10", "10", "Complete domain API (Task, TaskRepository, TaskService, TaskController)"],
        ["JUnit 5 unit tests and meaningful assertions", "20", "20", "TaskServiceTest covering creation, retrieval, updates, and exceptions"],
        ["Mockito usage and interaction verification", "15", "15", "Stubbing, argument capturing, and invocation verifications"],
        ["@WebMvcTest / MockMvc controller tests", "15", "15", "14 MockMvc slice tests asserting HTTP statuses, headers, and JSON fields"],
        ["@DataJpaTest repository tests", "10", "10", "8 slice tests verifying derived queries, JPQL, and entity persistence"],
        ["Testcontainers integration test", "15", "15", "TaskIntegrationTest running real PostgreSQL Docker container"],
        ["JaCoCo coverage analysis and added tests", "10", "10", "100.0% line and 100.0% branch coverage achieved on service layer"],
        ["Code quality and README / IntelliJ tooling", "5", "5", "Comprehensive README.md, .run.xml configs, and lab12-requests.http"],
        ["Total Evaluation Score", "100", "100", "All tasks and additional challenge successfully completed"]
    ]
    create_table(doc, crit_headers, crit_data, [Inches(2.5), Inches(1.2), Inches(1.2), Inches(2.7)])
    
    # Conclusion
    add_heading_styled(doc, "13. Conclusion", level=1)
    add_paragraph_styled(doc,
        "Laboratory Work №12 provided an in-depth mastery of testing methodologies across all tiers of Spring Boot application development. "
        "By structuring automated tests into isolated unit tests, specialized architectural slice tests (@WebMvcTest, @DataJpaTest), "
        "fluent HTTP client tests (RestTestClient), and containerized integration tests (Testcontainers), high software reliability, "
        "rapid feedback loops, and production realism were achieved simultaneously."
    )
    
    output_filename = os.path.join(r"C:\Users\Asus\Desktop\spring-lab-01", "Lab12_Akishev_IS-2406.docx")
    doc.save(output_filename)
    print(f"Report successfully generated and saved to: {output_filename}")

if __name__ == '__main__':
    build_document()
