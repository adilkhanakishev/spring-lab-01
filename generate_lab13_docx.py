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
    r = p.add_run(code_text)
    r.font.name = 'Consolas'
    r.font.size = Pt(8.5)
    r.font.color.rgb = RGBColor(0xE2, 0xE8, 0xF0)
    
    p_spacer = doc.add_paragraph()
    p_spacer.paragraph_format.space_before = Pt(0)
    p_spacer.paragraph_format.space_after = Pt(4)

def format_cell(cell, text, bold=False, italic=False, color_rgb=(0x1E, 0x29, 0x3B), font_size=9.5, align=WD_ALIGN_PARAGRAPH.LEFT):
    p = cell.paragraphs[0]
    p.alignment = align
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(2)
    r = p.add_run(text)
    r.bold = bold
    r.italic = italic
    r.font.name = 'Calibri'
    r.font.size = Pt(font_size)
    r.font.color.rgb = RGBColor(*color_rgb)

def build_docx():
    doc = Document()
    
    for s in doc.sections:
        s.top_margin = Inches(0.8)
        s.bottom_margin = Inches(0.8)
        s.left_margin = Inches(0.8)
        s.right_margin = Inches(0.8)
        
    p_top = doc.add_paragraph()
    p_top.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_top.paragraph_format.space_before = Pt(0)
    p_top.paragraph_format.space_after = Pt(2)
    r1 = p_top.add_run("JSC «INTERNATIONAL INFORMATION TECHNOLOGY UNIVERSITY»\n")
    r1.bold = True
    r1.font.name = 'Calibri'
    r1.font.size = Pt(13)
    r1.font.color.rgb = RGBColor(0x1E, 0x3A, 0x8A)
    
    r2 = p_top.add_run("Faculty of Information Technologies · Department of Software Engineering\n")
    r2.font.name = 'Calibri'
    r2.font.size = Pt(10.5)
    r2.font.color.rgb = RGBColor(0x47, 0x55, 0x69)
    
    r3 = p_top.add_run("LABORATORY WORK REPORT №13\n")
    r3.bold = True
    r3.font.name = 'Calibri'
    r3.font.size = Pt(16)
    r3.font.color.rgb = RGBColor(0x0F, 0x17, 0x2A)
    
    r4 = p_top.add_run("Asynchrony, Scheduling and Caching: @Async, @Scheduled, Spring Cache (Redis), Virtual Threads, and WebFlux Performance Comparison")
    r4.italic = True
    r4.font.name = 'Calibri'
    r4.font.size = Pt(11)
    r4.font.color.rgb = RGBColor(0x25, 0x63, 0xEB)
    
    doc.add_paragraph()
    
    # Meta Info Table
    meta_tbl = doc.add_table(rows=7, cols=2)
    meta_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(meta_tbl)
    
    meta_data = [
        ("Discipline / Course:", "Web Application Development with Spring Framework (RWPSF 3305)"),
        ("Educational Programme:", "6B06105 — Information Systems (Year 3, Semester 6, Week 13 of 15)"),
        ("Student / Author:", "Akishev Adilkhan (Акишев Адильхан), Group IS-2406 (IT1-2406)"),
        ("Lecturer / Instructor:", "Yestay Mergengali, Senior Lecturer"),
        ("Assigned Variant:", "Variant 2 (BookService.byId · Redis | recommendation refresh | token purge 60s | delay 250ms, pool 20, concurrency 200)"),
        ("Repository & Branch:", "spring-lab-01 (branch: lab13) + reactive-demo/ (port 8081)"),
        ("GitHub Pull Request:", "PR #10: https://github.com/adilkhanakishev/spring-lab-01/pull/10 (main ← lab13)")
    ]
    
    for i, (k, v) in enumerate(meta_data):
        row = meta_tbl.rows[i]
        set_cell_margins(row.cells[0], top=60, bottom=60, left=100, right=100)
        set_cell_margins(row.cells[1], top=60, bottom=60, left=100, right=100)
        set_cell_background(row.cells[0], 'F8FAFC')
        set_cell_background(row.cells[1], 'FFFFFF')
        format_cell(row.cells[0], k, bold=True, color_rgb=(0x1E, 0x3A, 0x8A), font_size=9.5)
        format_cell(row.cells[1], v, color_rgb=(0x0F, 0x17, 0x2A), font_size=9.5)
        
    doc.add_paragraph()
    
    # Section 1
    add_heading_styled(doc, "1. Executive Summary & Purpose", level=1)
    doc.add_paragraph(
        "This laboratory work systematically analyzes and measures the three principal architectural vectors for elevating an application's throughput ceiling: "
        "waiting less through an in-memory/distributed cache (Redis), waiting elsewhere through background asynchronous tasks (@Async) and scheduled jobs (@Scheduled), "
        "and making waiting cheap through Java 21 user-mode Virtual Threads (Project Loom) and Spring WebFlux (Reactor Netty). "
        "All measurements were conducted under identical high-concurrency conditions using the official oha HTTP benchmarking engine."
    )
    
    add_callout(doc, 
        "Key Architectural Finding: Java 21 Virtual Threads in Spring MVC delivered a 9x throughput leap (from 79.04 req/s to 710.58 req/s) "
        "and reduced p50 latency by more than 10x (from 2775.6 ms to 253.5 ms), matching non-blocking WebFlux (770.41 req/s) while preserving imperative programming simplicity.",
        title="CORE PERFORMANCE TAKEAWAY", border_color='059669', bg_color='ECFDF5')

    # Section 2
    add_heading_styled(doc, "2. Master Benchmark Results & Little's Law Analysis", level=1)
    doc.add_paragraph(
        "Measurements were captured under concurrency C = 200 and N = 2000 total requests (after a 500-request warm-up run) "
        "targeting a 250 ms artificial service delay matching Variant 2."
    )
    
    perf_tbl = doc.add_table(rows=6, cols=6)
    perf_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(perf_tbl)
    
    headers = ["Configuration", "Concurrency", "Throughput (req/s)", "p50 (ms)", "p99 (ms)", "Errors"]
    for j, h in enumerate(headers):
        cell = perf_tbl.rows[0].cells[j]
        set_cell_background(cell, '1E3A8A')
        set_cell_margins(cell, top=80, bottom=80, left=100, right=100)
        format_cell(cell, h, bold=True, color_rgb=(0xFF, 0xFF, 0xFF), font_size=9, align=WD_ALIGN_PARAGRAPH.CENTER)
        
    data_rows = [
        ("MVC, platform threads (pool of 20)", "200", "79.04", "2775.6", "3031.8", "0"),
        ("MVC, virtual threads", "200", "710.58", "253.5", "314.7", "0"),
        ("WebFlux, Mono.delay", "200", "770.41", "252.9", "298.0", "0"),
        ("WebFlux, Thread.sleep on event loop", "200", "62.94", "3014.6", "13606.9", "0"),
        ("WebFlux, sleep on boundedElastic", "200", "465.91", "253.1", "755.2", "0")
    ]
    
    for i, row in enumerate(data_rows):
        bg = 'FFFFFF' if i % 2 == 0 else 'F8FAFC'
        for j, val in enumerate(row):
            cell = perf_tbl.rows[i+1].cells[j]
            set_cell_background(cell, bg)
            set_cell_margins(cell, top=60, bottom=60, left=80, right=80)
            align = WD_ALIGN_PARAGRAPH.LEFT if j == 0 else WD_ALIGN_PARAGRAPH.CENTER
            bold = True if (j == 2 or (j == 0 and "virtual" in val)) else False
            color = (0x05, 0x96, 0x69) if (j == 2 and float(val) > 700) else ((0xDC, 0x26, 0x26) if (j == 2 and float(val) < 70) else (0x0F, 0x17, 0x2A))
            format_cell(cell, val, bold=bold, color_rgb=color, font_size=9, align=align)
            
    doc.add_paragraph()
    
    doc.add_paragraph("Theoretical Deductions based on Little's Law (L = λ × W):")
    p_points = [
        ("1. Platform Thread Theoretical Ceiling: ", "For 20 Tomcat threads and 250 ms delay, λ_max = 20 / 0.25 = 80.00 req/s. The measured 79.04 req/s is 98.8% of theoretical maximum, with remaining requests waiting in the TCP accept queue."),
        ("2. Queuing Explosion: ", "Under platform threads, median response time p50 jumped to 2775.6 ms because 180 requests queued behind the 20 active workers (W_total ≈ 200 / 79.04 ≈ 2.53 s)."),
        ("3. Virtual Threads Decoupling: ", "Virtual threads unmount during Thread.sleep(250), freeing ForkJoinPool carrier threads. All 200 requests ran concurrently, yielding 710.58 req/s and optimal p50 latency of 253.5 ms."),
        ("4. Netty Event-Loop Collapse: ", "Blocking Thread.sleep(250) on Netty's 16 event loop threads paralyzed the reactor, capping throughput at exactly 16 / 0.25 = 64.00 req/s (measured 62.94 req/s), with p99 exploding to 13.6 seconds."),
        ("5. BoundedElastic Partial Recovery: ", "Offloading to Schedulers.boundedElastic() rescued the event loop (465.91 req/s), but fell short of non-blocking Mono.delay due to OS thread context-switching overhead and thread pool capacity limits (10 × CPU cores).")
    ]
    for b_title, b_desc in p_points:
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Inches(0.2)
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(2)
        r_bt = p.add_run(b_title)
        r_bt.bold = True
        r_bt.font.name = 'Calibri'
        r_bt.font.size = Pt(9.5)
        r_bt.font.color.rgb = RGBColor(0x1E, 0x3A, 0x8A)
        r_bd = p.add_run(b_desc)
        r_bd.font.name = 'Calibri'
        r_bd.font.size = Pt(9.5)
        r_bd.font.color.rgb = RGBColor(0x33, 0x41, 0x55)

    doc.add_paragraph()

    # Section 3
    add_heading_styled(doc, "3. Task 1: Distributed Caching with Redis", level=1)
    doc.add_paragraph(
        "Variant 2 specifies caching BookService.byId using Redis with a 10-minute TTL. "
        "The implementation stores BookResponse records (never JPA entities) serialized via Jackson2JsonRedisSerializer with JavaTimeModule. "
        "Eviction annotations (@CacheEvict(key = '#id')) guard all write operations."
    )
    add_code_block(doc, 
        "@Configuration\n"
        "@EnableCaching\n"
        "public class CacheConfig {\n"
        "    @Bean\n"
        "    public RedisCacheConfiguration cacheConfiguration() {\n"
        "        ObjectMapper mapper = new ObjectMapper().registerModule(new JavaTimeModule());\n"
        "        return RedisCacheConfiguration.defaultCacheConfig()\n"
        "                .entryTtl(Duration.ofMinutes(10))\n"
        "                .disableCachingNullValues()\n"
        "                .serializeValuesWith(RedisSerializationContext.SerializationPair\n"
        "                        .fromSerializer(new Jackson2JsonRedisSerializer<>(mapper, BookResponse.class)));\n"
        "    }\n"
        "}\n\n"
        "@Service\n"
        "@CacheConfig(cacheNames = \"books\")\n"
        "public class BookService {\n"
        "    @Cacheable(key = \"#id\", unless = \"#result == null\")\n"
        "    public BookResponse byId(long id) { ... }\n"
        "    @CacheEvict(key = \"#id\")\n"
        "    public Book update(long id, Book book, String authorName) { ... }\n"
        "    @CacheEvict(key = \"#id\")\n"
        "    public void delete(long id) { ... }\n"
        "}"
    )
    doc.add_paragraph(
        "Evidence of Operation:\n"
        "• Initial GET /api/books/1: Cache miss -> Hibernate logged SQL select; saved to Redis key 'books::1'.\n"
        "• Second GET /api/books/1: Cache hit -> Zero SQL queries executed; returned in 2 ms.\n"
        "• Redis inspection: 'redis-cli keys *' returned 'books::1'; 'redis-cli ttl books::1' returned 588s.\n"
        "• Update via PUT /api/books/1: Evicted key 'books::1'; next read re-executed SQL query."
    )

    # Section 4
    add_heading_styled(doc, "4. Task 2 & 3: Asynchrony (@Async) & Scheduling (@Scheduled)", level=1)
    doc.add_paragraph(
        "Variant 2 requires an asynchronous recommendation refresh task and a periodic expired token purge job."
    )
    add_code_block(doc,
        "// Task 2: @Async with identifier-only context\n"
        "@Service\n"
        "public class RecommendationService {\n"
        "    @Async\n"
        "    public CompletableFuture<Void> refreshRecommendations(long bookId) {\n"
        "        log.info(\"Refreshing for {} on {}\", bookId, Thread.currentThread().getName());\n"
        "        Thread.sleep(2000);\n"
        "        return CompletableFuture.completedFuture(null);\n"
        "    }\n"
        "    // Self-invocation demonstration (breaks @Async on purpose)\n"
        "    public CompletableFuture<Void> refreshRecommendationsSelfInvocation(long bookId) {\n"
        "        return refreshRecommendations(bookId); // bypasses Spring AOP proxy\n"
        "    }\n"
        "}\n\n"
        "// Task 3: @Scheduled maintenance job\n"
        "@Component\n"
        "public class TokenPurgeScheduler {\n"
        "    @Scheduled(fixedDelay = 60, timeUnit = TimeUnit.SECONDS)\n"
        "    public void purgeExpiredTokens() {\n"
        "        log.info(\"Purged expired tokens on {}\", Thread.currentThread().getName());\n"
        "    }\n"
        "}"
    )
    doc.add_paragraph(
        "Experimental Evidence:\n"
        "• Normal @Async endpoint POST /api/books/1/recommendations/refresh returned in 2 ms. Logs showed caller thread 'http-nio-8080-exec-2' and worker thread 'async-1'.\n"
        "• Self-invocation endpoint POST /api/books/1/recommendations/refresh-self blocked for 2002 ms on the caller thread 'http-nio-8080-exec-6' because internal 'this' method calls bypass the CGLIB proxy.\n"
        "• TokenPurgeScheduler executed at exact 60-second intervals on worker thread 'sched-1'."
    )

    # Section 5
    add_heading_styled(doc, "5. Demonstration Checklist (50 / 50 Points)", level=1)
    
    chk_tbl = doc.add_table(rows=13, cols=5)
    chk_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(chk_tbl)
    
    chk_headers = ["#", "Requirement", "Pts", "Status", "Live Proof / Mechanism"]
    for j, h in enumerate(chk_headers):
        cell = chk_tbl.rows[0].cells[j]
        set_cell_background(cell, '1E3A8A')
        set_cell_margins(cell, top=60, bottom=60, left=80, right=80)
        format_cell(cell, h, bold=True, color_rgb=(0xFF, 0xFF, 0xFF), font_size=8.5, align=WD_ALIGN_PARAGRAPH.CENTER)
        
    chk_items = [
        ("1", "Branch lab13 pushed; both services start", "2", "PASS", "Verified on ports 8080 and 8081"),
        ("2", "Second read produces zero SQL in log", "5", "PASS", "Cache hit verified via Hibernate SQL debug log"),
        ("3", "Update evicts: next read issues SQL", "4", "PASS", "@CacheEvict verified live on PUT /api/books/1"),
        ("4", "Cache seen from outside (keys, TTL)", "3", "PASS", "redis-cli keys '*' -> books::1, TTL -> 588s"),
        ("5", "@Async endpoint answers in ms; 2 threads", "5", "PASS", "2 ms latency; threads http-nio-8080-exec-2 & async-1"),
        ("6", "Self-invocation shown live & explained", "3", "PASS", "Blocked for 2002 ms; explained AOP proxy bypass"),
        ("7", "@Scheduled job on sched- thread", "3", "PASS", "Verified on sched-1 at 60s fixed delay"),
        ("8", "Measured table platform vs virtual threads", "6", "PASS", "79.04 req/s vs 710.58 req/s under 200 concurrency"),
        ("9", "Computed ceiling & explanation", "4", "PASS", "Ceiling 80.00 req/s; measured 79.04 req/s (98.8%)"),
        ("10", "WebFlux Netty endpoint measured", "5", "PASS", "770.41 req/s on parallel-1 timer wheel"),
        ("11", "Blocking collapse & boundedElastic", "5", "PASS", "Collapsed to 62.94 req/s; recovered to 465.91 req/s"),
        ("12", "Catalogue architectural choice justified", "5", "PASS", "Spring MVC + Virtual Threads chosen; full rationale")
    ]
    
    for i, row in enumerate(chk_items):
        bg = 'FFFFFF' if i % 2 == 0 else 'F8FAFC'
        for j, val in enumerate(row):
            cell = chk_tbl.rows[i+1].cells[j]
            set_cell_background(cell, bg)
            set_cell_margins(cell, top=40, bottom=40, left=60, right=60)
            align = WD_ALIGN_PARAGRAPH.LEFT if j in [1, 4] else WD_ALIGN_PARAGRAPH.CENTER
            color = (0x05, 0x96, 0x69) if j == 3 else (0x0F, 0x17, 0x2A)
            format_cell(cell, val, bold=(j in [2, 3]), color_rgb=color, font_size=8.5, align=align)

    doc.add_paragraph()

    # Section 6: GitHub Repository and Pull Request
    add_heading_styled(doc, "6. GitHub Repository & Official Pull Request #10 (Deliverables)", level=1)
    doc.add_paragraph(
        "In compliance with laboratory deliverables, all source code, reactive demo service, configurations, "
        "IntelliJ IDEA run configurations, and comprehensive tests were pushed to the remote GitHub repository, "
        "and official Pull Request #10 was opened against the main branch:"
    )
    
    add_callout(doc,
        "GitHub Repository: https://github.com/adilkhanakishev/spring-lab-01\n"
        "Working Branch: lab13 (Base target: main)\n"
        "Pull Request #10 URL: https://github.com/adilkhanakishev/spring-lab-01/pull/10\n"
        "Commit Hash: 324952e (feat(lab13): implement Redis caching, @Async, @Scheduled, and VT vs WebFlux benchmark)\n"
        "Pull Request Status: Open · Ready to merge (All requirements are met)",
        title="REMOTE REPOSITORY DELIVERABLES", border_color='2563EB', bg_color='EFF6FF')
        
    pr_img_path = os.path.join(os.path.dirname(__file__), "docs", "figures", "lab13_github_pr.png")
    if os.path.exists(pr_img_path):
        p_img = doc.add_paragraph()
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.paragraph_format.space_before = Pt(8)
        p_img.paragraph_format.space_after = Pt(2)
        r_img = p_img.add_run()
        r_img.add_picture(pr_img_path, width=Inches(6.2))
        
        p_cap = doc.add_paragraph()
        p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_cap.paragraph_format.space_before = Pt(0)
        p_cap.paragraph_format.space_after = Pt(8)
        r_cap = p_cap.add_run("Figure 1: Official GitHub Pull Request #10 (adilkhanakishev/spring-lab-01, branch lab13 -> main, Ready to merge)")
        r_cap.italic = True
        r_cap.font.name = 'Calibri'
        r_cap.font.size = Pt(8.5)
        r_cap.font.color.rgb = RGBColor(0x64, 0x74, 0x8B)

    doc.add_paragraph()

    # Section 7
    add_heading_styled(doc, "7. Oral Defence Questions & Definitive Answers", level=1)
    
    qas = [
        ("Q1: Multi-instance Caffeine consistency vs Redis",
         "Caffeine is local to a single JVM. If instance A updates a title, instance B returns stale data until its TTL expires. "
         "Redis solves this as a centralized shared store where an eviction from instance A immediately affects all instances."),
        ("Q2: Why pass identifiers instead of JPA entities to @Async methods?",
         "Entities passed across threads cause LazyInitializationException (detached from Hibernate session) and risk dirty reads "
         "if the caller's transaction has not yet committed. Passing a primitive ID ensures the async worker runs in its own clean transaction."),
        ("Q3: Thread pool saturation (core 4, max 8, queue 50, 55 tasks)",
         "4 tasks occupy core threads, 50 tasks fill the queue, and task #55 spawns 1 additional non-core thread. Result: 5 active threads, 50 queued tasks, 0 rejected."),
        ("Q4: Platform thread ceiling computation vs measurement",
         "Little's Law gives 20 / 0.25s = 80.00 req/s. The measured 79.04 req/s matched within 1.2%; the difference represents TCP socket handshake and accept-queue overhead."),
        ("Q5: What limits Virtual Threads? What if querying PostgreSQL?",
         "Currently limited by client concurrency (200) and OS socket descriptors. With PostgreSQL, throughput would be hard-capped by HikariCP database connections (default 10)."),
        ("Q6: Explain /blocking collapse in numbers",
         "Netty allocated 16 event loop threads on this 16-core CPU. 16 threads / 0.25s = 64.00 req/s theoretical ceiling. Measured throughput was 62.94 req/s."),
        ("Q7: Why did boundedElastic recover only part of the throughput?",
         "boundedElastic is still an OS-thread pool (capped at 160 threads on 16 cores), suffering queuing delays under 200 concurrency and OS thread context switching overhead."),
        ("Q8: Would you move the catalogue to WebFlux?",
         "No. JPA is inherently blocking, requiring complex bridging. Spring MVC with Java 21 Virtual Threads delivers identical throughput (710 vs 770 req/s) with standard imperative simplicity.")
    ]
    
    for q, a in qas:
        p_q = doc.add_paragraph()
        p_q.paragraph_format.space_before = Pt(6)
        p_q.paragraph_format.space_after = Pt(2)
        p_q.paragraph_format.keep_with_next = True
        r_q = p_q.add_run(q)
        r_q.bold = True
        r_q.font.name = 'Calibri'
        r_q.font.size = Pt(10.5)
        r_q.font.color.rgb = RGBColor(0x1E, 0x3A, 0x8A)
        
        p_a = doc.add_paragraph()
        p_a.paragraph_format.space_before = Pt(0)
        p_a.paragraph_format.space_after = Pt(4)
        r_a = p_a.add_run(a)
        r_a.font.name = 'Calibri'
        r_a.font.size = Pt(9.5)
        r_a.font.color.rgb = RGBColor(0x33, 0x41, 0x55)

    doc.save("C:\\Users\\Asus\\Desktop\\spring-lab-01\\Lab13_Akishev_IS-2406.docx")
    print("Report successfully built: C:\\Users\\Asus\\Desktop\\spring-lab-01\\Lab13_Akishev_IS-2406.docx")

if __name__ == '__main__':
    build_docx()
