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
    r.font.color.rgb = RGBColor(0xF8, 0xFA, 0xFC)
    
    p_spacer = doc.add_paragraph()
    p_spacer.paragraph_format.space_before = Pt(0)
    p_spacer.paragraph_format.space_after = Pt(4)

def format_row(row, is_header=False, is_alt=False):
    for cell in row.cells:
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        set_cell_margins(cell, top=80, bottom=80, left=120, right=120)
        if is_header:
            set_cell_background(cell, '1E293B')
            for p in cell.paragraphs:
                p.paragraph_format.space_before = Pt(2)
                p.paragraph_format.space_after = Pt(2)
                for r in p.runs:
                    r.font.bold = True
                    r.font.name = 'Calibri'
                    r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
                    r.font.size = Pt(9.5)
        else:
            bg = 'F8FAFC' if is_alt else 'FFFFFF'
            set_cell_background(cell, bg)
            for p in cell.paragraphs:
                p.paragraph_format.space_before = Pt(2)
                p.paragraph_format.space_after = Pt(2)
                for r in p.runs:
                    r.font.name = 'Calibri'
                    r.font.color.rgb = RGBColor(0x1E, 0x29, 0x3B)
                    r.font.size = Pt(9.5)

def generate_report_docx():
    doc = Document()
    base_dir = r"C:\Users\Asus\Desktop\spring-lab-01"
    
    # Page Margins
    for s in doc.sections:
        s.top_margin = Inches(0.75)
        s.bottom_margin = Inches(0.75)
        s.left_margin = Inches(0.75)
        s.right_margin = Inches(0.75)
        
    normal = doc.styles['Normal']
    normal.font.name = 'Calibri'
    normal.font.size = Pt(10)
    normal.font.color.rgb = RGBColor(0x1E, 0x29, 0x3B)
    normal.paragraph_format.line_spacing = 1.15
    normal.paragraph_format.space_after = Pt(5)

    # Header / Title Block
    p_inst = doc.add_paragraph()
    p_inst.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_inst.paragraph_format.space_after = Pt(2)
    r1 = p_inst.add_run("JSC «INTERNATIONAL INFORMATION TECHNOLOGY UNIVERSITY»\n")
    r1.font.bold = True
    r1.font.size = Pt(12)
    r1.font.color.rgb = RGBColor(0x0F, 0x17, 0x2A)
    r2 = p_inst.add_run("Faculty of Business, Media and Management · Department of Information Systems\n")
    r2.font.size = Pt(10)
    r2.font.color.rgb = RGBColor(0x47, 0x55, 0x69)

    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_before = Pt(4)
    p_title.paragraph_format.space_after = Pt(12)
    r3 = p_title.add_run("LABORATORY WORK REPORT: TOKEN-BASED AND FEDERATED SECURITY\n")
    r3.font.bold = True
    r3.font.size = Pt(14)
    r3.font.color.rgb = RGBColor(0x1E, 0x3A, 0x8A)
    r4 = p_title.add_run("JWT • OAuth 2.1 • OpenID Connect • RBAC • ABAC")
    r4.font.bold = True
    r4.font.size = Pt(11)
    r4.font.color.rgb = RGBColor(0x25, 0x63, 0xEB)

    # Metadata Box
    meta_box = doc.add_table(rows=1, cols=1)
    meta_box.alignment = WD_TABLE_ALIGNMENT.CENTER
    c = meta_box.cell(0, 0)
    set_cell_background(c, 'F8FAFC')
    set_cell_margins(c, top=80, bottom=80, left=120, right=120)
    p_m = c.paragraphs[0]
    p_m.paragraph_format.space_before = Pt(2)
    p_m.paragraph_format.space_after = Pt(2)
    meta_text = (
        "Course: RWPSF 3305 — Web Application Development with Spring Framework\n"
        "Educational Programme: 6B06105 — Information Systems (Year 3, Semester 6)\n"
        "Student: Akishev Adilkhan (Акишев Адильхан)  |  Group: IS-2406 (IT1-2406)\n"
        "Lecturer: Yemberdiyeva Aknur (Ембердиева Ақнұр), Senior Lecturer\n"
        "Repository / Working Directory: C:\\Users\\Asus\\Desktop\\spring-lab-01"
    )
    r_m = p_m.add_run(meta_text)
    r_m.font.name = 'Calibri'
    r_m.font.size = Pt(9.5)
    r_m.font.color.rgb = RGBColor(0x33, 0x41, 0x55)
    
    p_sp = doc.add_paragraph()
    p_sp.paragraph_format.space_after = Pt(6)

    # 1. Overview
    add_heading_styled(doc, "1. Laboratory Overview & Learning Objectives", level=1)
    p = doc.add_paragraph(
        "This laboratory work investigates modern token-based identity and delegated authorization mechanisms "
        "powering distributed web services. The work covers cryptographic structure of JSON Web Tokens (JWT), "
        "strict validation rules for Resource Servers, the OAuth 2.1 Authorization Code Flow with PKCE, "
        "federated identity via OpenID Connect (OIDC), and authorization enforcement using Role-Based Access Control (RBAC) "
        "and Attribute-Based Access Control (ABAC)."
    )

    # 2. Architecture Diagram
    add_heading_styled(doc, "2. Architecture: OAuth 2.1 & OpenID Connect Flow", level=1)
    p = doc.add_paragraph(
        "Figure 1 illustrates the end-to-end authorization and authentication flow between the Client application, "
        "the Authorization Server (Identity Provider), and the Resource Server (Finance API), showing the generation of PKCE parameters, "
        "the code exchange, and subsequent API resource access with bearer token validation."
    )
    
    img_path = os.path.join(base_dir, "docs", "figures", "oauth_oidc_flow.png")
    if os.path.exists(img_path):
        p_img = doc.add_paragraph()
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.paragraph_format.space_before = Pt(6)
        p_img.paragraph_format.space_after = Pt(2)
        run_pic = p_img.add_run()
        run_pic.add_picture(img_path, width=Inches(6.2))
        
        p_cap = doc.add_paragraph()
        p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_cap.paragraph_format.space_after = Pt(10)
        r_cap = p_cap.add_run("Figure 1. OAuth 2.1 Authorization Code Flow with PKCE & Token-Based Resource Access")
        r_cap.font.size = Pt(9)
        r_cap.font.italic = True
        r_cap.font.color.rgb = RGBColor(0x64, 0x74, 0x8B)

    # 3. Task A
    add_heading_styled(doc, "3. Task A — Inspect a Sample JWT", level=1)
    doc.add_paragraph("Given the decoded JSON representation of an illustrative teaching token:")
    
    add_code_block(doc, 'Header:\n{\n  "alg": "RS256",\n  "typ": "JWT",\n  "kid": "training-key-01"\n}\n\nPayload:\n{\n  "iss": "https://identity.example.edu",\n  "sub": "user-1042",\n  "aud": "https://api.example.edu",\n  "iat": 1794301200,\n  "exp": 1794304800,\n  "scope": "invoices:read profile",\n  "roles": ["finance-analyst"],\n  "department": "finance"\n}')

    add_heading_styled(doc, "Task A Questions and Analysis:", level=2)
    
    q1 = doc.add_paragraph()
    r = q1.add_run("1. What are the three parts of a compact signed JWT?\n")
    r.bold = True
    q1.add_run(
        "A compact signed JWT consists of three Base64URL-encoded segments separated by periods (dots): Header.Payload.Signature.\n"
        "• Header: Algorithm (alg), token type (typ), and key identifier (kid).\n"
        "• Payload: Claims containing identity attributes, audience, and validity periods.\n"
        "• Signature: Cryptographic hash/signature verifying token integrity and issuer authenticity."
    )
    
    q2 = doc.add_paragraph()
    r = q2.add_run("2. Which claim identifies the issuer? Which identifies the subject?\n")
    r.bold = True
    q2.add_run("• Issuer: The 'iss' claim identifies the issuing authority ('https://identity.example.edu').\n• Subject: The 'sub' claim identifies the authenticated user/principal ('user-1042').")

    q3 = doc.add_paragraph()
    r = q3.add_run("3. What is the intended audience of this token?\n")
    r.bold = True
    q3.add_run("• Audience: The 'aud' claim specifies the target Resource Server ('https://api.example.edu'). Only this API is authorized to accept and process this token.")

    q4 = doc.add_paragraph()
    r = q4.add_run("4. What permissions are represented by the scope claim?\n")
    r.bold = True
    q4.add_run("• The 'scope' claim contains space-separated OAuth delegated permissions: 'invoices:read' (authorization to read invoice data) and 'profile' (access to standard user identity attributes).")

    q5 = doc.add_paragraph()
    r = q5.add_run("5. Which information is a role, and which is an attribute?\n")
    r.bold = True
    q5.add_run(
        "• Role: 'roles': ['finance-analyst'] is a role definition used in Role-Based Access Control (RBAC).\n"
        "• Attribute: 'department': 'finance' is a user/subject attribute used in Attribute-Based Access Control (ABAC)."
    )

    q6 = doc.add_paragraph()
    r = q6.add_run("6. Why can this sample not be accepted as proof of identity or access?\n")
    r.bold = True
    q6.add_run(
        "This sample token is unsigned (lacks a third cryptographic signature segment). Without a cryptographic signature "
        "verified against the Identity Provider's public key (JWKS), anyone could tamper with or forge claims. "
        "Consequently, the token offers zero authenticity and zero integrity guarantees."
    )

    # 4. Task B
    add_heading_styled(doc, "4. Task B — Token Validation Checklist", level=1)
    doc.add_paragraph("Table 1 summarizes mandatory verification checks performed by a production Resource Server:")
    
    t_b = doc.add_table(rows=7, cols=4)
    t_b.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(t_b)
    headers_b = ["Check", "Scenario", "Expected Result", "Security Justification"]
    for i, h in enumerate(headers_b):
        t_b.cell(0, i).paragraphs[0].text = h
    format_row(t_b.rows[0], is_header=True)
    
    data_b = [
        ("Signature", "Signature cannot be verified with trusted key", "Reject (401)", "Integrity breach or token forged by untrusted source"),
        ("Issuer (iss)", "Issuer differs from configured provider", "Reject (401)", "Untrusted Identity Provider (IdP)"),
        ("Audience (aud)", "Token intended for another API", "Reject (403)", "Token substitution / replay attack across API boundaries"),
        ("Expiry (exp)", "Current time is later than exp", "Reject (401)", "Expired token; caller must refresh credentials"),
        ("Scope", "Token lacks invoices:read for read request", "Deny (403)", "Insufficient delegated permissions"),
        ("Token Purpose", "ID Token presented to API as access token", "Reject (401)", "ID Token is for Client consumption, not Resource Server")
    ]
    for row_idx, d in enumerate(data_b, start=1):
        for col_idx, val in enumerate(d):
            t_b.cell(row_idx, col_idx).paragraphs[0].text = val
        format_row(t_b.rows[row_idx], is_alt=(row_idx % 2 == 1))

    add_callout(
        doc,
        "Base64URL is strictly an encoding scheme designed for safe transit across ASCII-based HTTP headers, not an encryption or verification mechanism. "
        "Anyone can decode, tamper with, and re-encode a Base64URL string without restriction. "
        "Authenticity requires validating the cryptographic signature using the trusted issuer's public key (JWKS) to ensure that the header and payload have not been altered. "
        "Therefore, successful decoding proves only syntactic formatting, not authenticity, integrity, or trust.",
        title="Why Base64URL Decoding Does Not Establish Token Authenticity (3-5 Sentences):",
        border_color='EF4444',
        bg_color='FEF2F2'
    )

    # 5. Task C
    add_heading_styled(doc, "5. Task C — OAuth 2.1 and OpenID Connect Flow", level=1)
    doc.add_paragraph("The chronological order of events in the Authorization Code Flow with PKCE is presented in Table 2:")

    t_c = doc.add_table(rows=7, cols=2)
    t_c.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(t_c)
    t_c.cell(0, 0).paragraphs[0].text = "Order #"
    t_c.cell(0, 1).paragraphs[0].text = "Event Description in OAuth 2.1 / OIDC Flow"
    format_row(t_c.rows[0], is_header=True)
    
    order_data = [
        ("Step 1", "The client creates a code_verifier and derives a code_challenge."),
        ("Step 2", "The client redirects the user to the authorization endpoint with state, redirect URI, scopes, and code_challenge."),
        ("Step 3", "The user authenticates and grants the requested consent."),
        ("Step 4", "The authorization server redirects to the registered redirect URI with an authorization code."),
        ("Step 5", "The client exchanges the authorization code and its PKCE code_verifier at the token endpoint."),
        ("Step 6", "The authorization server returns tokens to the client.")
    ]
    for r_idx, (st, desc) in enumerate(order_data, start=1):
        t_c.cell(r_idx, 0).paragraphs[0].text = st
        t_c.cell(r_idx, 1).paragraphs[0].text = desc
        format_row(t_c.rows[r_idx], is_alt=(r_idx % 2 == 1))

    add_heading_styled(doc, "Short-Answer Questions:", level=2)
    
    qc1 = doc.add_paragraph()
    qc1.add_run("1. What problem does PKCE help mitigate?\n").bold = True
    qc1.add_run(
        "PKCE (Proof Key for Code Exchange, RFC 7636) prevents authorization code injection and interception attacks on public clients "
        "(such as Single Page Applications and mobile apps) that cannot securely hold a client secret. "
        "Even if an attacker intercepts the authorization code from the redirect URI, they cannot exchange it for tokens without the "
        "cryptographic 'code_verifier' possessed only by the legitimate client."
    )
    
    qc2 = doc.add_paragraph()
    qc2.add_run("2. What is the purpose of the state parameter?\n").bold = True
    qc2.add_run(
        "The 'state' parameter protects against Cross-Site Request Forgery (CSRF) in redirection flows. "
        "The client binds an unguessable token to the browser session and verifies that the identical state is returned "
        "by the authorization server alongside the authorization code."
    )

    qc3 = doc.add_paragraph()
    qc3.add_run("3. What is the main difference between an OAuth access token and an OIDC ID Token?\n").bold = True
    qc3.add_run(
        "• Access Token: Intended for the Resource Server (API). Represents delegated authorization scopes and permits access to protected endpoints.\n"
        "• ID Token: Intended strictly for the Client Application. A signed JWT containing identity assertions (sub, email, auth_time) used to establish a client-side user session."
    )

    qc4 = doc.add_paragraph()
    qc4.add_run("4. Which component issues tokens? Which component validates/enforces access to an API?\n").bold = True
    qc4.add_run(
        "• Token Issuer: Authorization Server (Identity Provider / IdP).\n"
        "• Access Enforcement: Resource Server (API Gateway / Backend Service)."
    )

    # 6. Task D
    add_heading_styled(doc, "6. Task D — Role-Based Access Control (RBAC) Exercise", level=1)
    doc.add_paragraph("Given permissions: viewer (invoices:read), finance-analyst (invoices:read, reports:read), billing-admin (invoices:read, invoices:update, users:manage):")

    t_d = doc.add_table(rows=5, cols=5)
    t_d.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(t_d)
    headers_d = ["User", "Assigned Role", "Requested Action", "Decision", "Justification / Matched Role Permission"]
    for i, h in enumerate(headers_d):
        t_d.cell(0, i).paragraphs[0].text = h
    format_row(t_d.rows[0], is_header=True)
    
    data_d = [
        ("Alex", "viewer", "invoices:read", "ALLOW", "Role 'viewer' includes 'invoices:read'"),
        ("Alex", "viewer", "invoices:update", "DENY", "Role 'viewer' lacks 'invoices:update' privilege"),
        ("Sam", "finance-analyst", "reports:read", "ALLOW", "Role 'finance-analyst' includes 'reports:read'"),
        ("Riley", "billing-admin", "users:manage", "ALLOW", "Role 'billing-admin' includes 'users:manage'")
    ]
    for r_idx, d in enumerate(data_d, start=1):
        for c_idx, val in enumerate(d):
            t_d.cell(r_idx, c_idx).paragraphs[0].text = val
        format_row(t_d.rows[r_idx], is_alt=(r_idx % 2 == 1))

    add_callout(
        doc,
        "• Advantage: Simple administration and intuitive auditing. Permissions are logically grouped into business roles rather than mapped per individual user.\n"
        "• Limitation: Coarse granularity and risk of 'role explosion'. RBAC cannot evaluate contextual conditions (e.g. data ownership, office hours, or device security); enforcing fine-grained rules requires generating an unmanageable proliferation of bespoke roles.",
        title="RBAC Trade-Off Analysis:",
        border_color='10B981',
        bg_color='ECFDF5'
    )

    # 7. Task E
    add_heading_styled(doc, "7. Task E — Attribute-Based Access Control (ABAC) Exercise", level=1)
    doc.add_paragraph("Policy: A user may read an invoice ONLY IF: subject.department == resource.department AND resource.classification in ('internal', 'public') AND environment.device_managed == true.")

    t_e = doc.add_table(rows=5, cols=6)
    t_e.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(t_e)
    headers_e = ["Case", "User Dept.", "Invoice Dept. / Class", "Managed?", "Decision", "Justification / Failed Condition"]
    for i, h in enumerate(headers_e):
        t_e.cell(0, i).paragraphs[0].text = h
    format_row(t_e.rows[0], is_header=True)

    data_e = [
        ("1", "finance", "finance / internal", "Yes", "ALLOW", "All 3 policy conditions evaluated to true"),
        ("2", "sales", "finance / internal", "Yes", "DENY", "Condition 1 failed: Dept mismatch ('sales' != 'finance')"),
        ("3", "finance", "finance / confidential", "Yes", "DENY", "Condition 2 failed: Classification 'confidential' restricted"),
        ("4", "finance", "finance / public", "No", "DENY", "Condition 3 failed: Device is unmanaged (device_managed == false)")
    ]
    for r_idx, d in enumerate(data_e, start=1):
        for c_idx, val in enumerate(d):
            t_e.cell(r_idx, c_idx).paragraphs[0].text = val
        format_row(t_e.rows[r_idx], is_alt=(r_idx % 2 == 1))

    doc.add_paragraph(
        "Extension Attribute Proposal:\n"
        "We propose incorporating 'environment.network_zone' or 'environment.request_time' into the policy. "
        "For example, requiring that 'environment.request_time' falls between 08:00 and 18:00 UTC and 'environment.network_zone' equals 'campus_network_or_vpn'. "
        "This dynamic contextual constraint prevents off-hours data exfiltration and external untrusted IP access."
    )

    # 8. Task F
    add_heading_styled(doc, "8. Task F — Design a Secure API Access Decision (GET /invoices/{id})", level=1)
    doc.add_paragraph(
        "To protect the university financial endpoint 'GET /invoices/{id}', the Resource Server implements a layered defense pipeline:"
    )

    p_f_checks = doc.add_paragraph()
    p_f_checks.add_run("1. Eight Sequential Resource Server Checks:\n").bold = True
    p_f_checks.add_run(
        "1. Cryptographic Signature: Verify signature against IdP JWKS public keys using matching 'kid'.\n"
        "2. Algorithm Whitelist: Strictly enforce approved asymmetric algorithms ('RS256', 'ES256'); reject 'none'.\n"
        "3. Issuer Validation: Validate that 'iss' matches 'https://identity.example.edu'.\n"
        "4. Audience Validation: Verify that 'aud' contains 'https://api.example.edu'.\n"
        "5. Validity Window: Confirm current_time is between 'nbf' and 'exp' (with 30s clock skew tolerance).\n"
        "6. Token Purpose: Verify 'token_use == access_token' (reject ID Tokens presented to API).\n"
        "7. Scope Verification: Ensure 'scope' contains 'invoices:read'.\n"
        "8. ABAC Policy Evaluation: Check subject.department == invoice.department AND invoice.classification in ('internal', 'public') AND device_managed == true."
    )

    p_f_claims = doc.add_paragraph()
    p_f_claims.add_run("2. Required Claims and Attributes:\n").bold = True
    p_f_claims.add_run(
        "• Token Claims: iss, sub, aud, exp, nbf, scope, department, token_use.\n"
        "• Resource Attributes: invoice.id, invoice.department, invoice.classification.\n"
        "• Context Attributes: device_managed, client_ip, request_time."
    )

    p_f_neg = doc.add_paragraph()
    p_f_neg.add_run("3. Negative Test Cases:\n").bold = True
    p_f_neg.add_run(
        "• Negative Test Case 1 (ID Token Misuse): Client supplies an OIDC ID Token instead of an Access Token. "
        "Outcome: HTTP 401 Unauthorized ('Invalid token purpose: id_token').\n"
        "• Negative Test Case 2 (ABAC Department Mismatch): Valid access token with 'department: admissions' attempts to read a finance invoice. "
        "Outcome: HTTP 403 Forbidden ('Access denied by ABAC policy: department mismatch')."
    )

    add_callout(
        doc,
        "What MUST be logged: Event timestamp (UTC), Subject ID ('sub'), Client ID, Endpoint path, Action ('invoices:read'), Resource ID ('INV-1042'), Decision ('ALLOW' or 'DENY'), Policy Reason Code, Client IP, and Correlation ID.\n\n"
        "CRITICAL SECURITY RULE: The raw Bearer token, signature string, or client secret MUST NEVER be logged. Logging bearer tokens would expose sensitive credentials in log management systems (Splunk, Elastic, CloudWatch), creating a severe risk of credential theft and token replay attacks.",
        title="Audit Logging Policy & Credential Sanitization:",
        border_color='D97706',
        bg_color='FFFBEB'
    )

    # 9. Conclusion
    add_heading_styled(doc, "9. Conclusion (Comparison of RBAC vs ABAC & Token Controls)", level=1)
    p_conc = doc.add_paragraph(
        "This laboratory work demonstrates the principles and architectural mechanisms of token-based identity "
        "and federated authorization using OAuth 2.1, OpenID Connect, and cryptographic JSON Web Tokens (JWT). "
        "A central finding is that token security depends entirely on rigorous, defense-in-depth validation at the Resource Server. "
        "Because Base64URL encoding is purely structural, a token cannot be trusted without verifying its cryptographic signature "
        "against trusted Identity Provider keys (JWKS), confirming issuer legitimacy, validating audience constraints, "
        "and strictly checking expiration and token purpose.\n\n"
        "In evaluating access control models, Role-Based Access Control (RBAC) provides an intuitive, maintainable mechanism for "
        "static coarse-grained entitlements, grouping permissions by business roles. However, RBAC is incapable of accommodating "
        "dynamic context without suffering severe role explosion. Attribute-Based Access Control (ABAC) resolves this limitation "
        "by evaluating multi-dimensional attributes across subjects, resources, and environmental context—such as department boundaries, "
        "confidentiality tiers, and managed device compliance. In modern zero-trust enterprise architectures, the optimal strategy "
        "unifies OAuth 2.1 delegated scopes for coarse API boundary authorization with contextual ABAC rules and sanitized audit logging "
        "for fine-grained data protection."
    )
    p_conc.runs[0].font.size = Pt(10)

    # 10. Execution Output
    add_heading_styled(doc, "10. Automated Security Evaluator Execution Output", level=1)
    doc.add_paragraph("Console output produced by executing 'lab11_security_evaluator.py':")
    
    exec_text = (
        "TASK A & B: JWT Inspection and Validation\n"
        "- Issuer: https://identity.example.edu | Subject: user-1042 | Audience: https://api.example.edu\n"
        "- Scopes: ['invoices:read', 'profile'] | Role: ['finance-analyst'] | Dept: finance\n"
        "- Authenticity check: REJECT (Unsigned teaching token)\n\n"
        "TASK D: RBAC Evaluation Results\n"
        "- Alex (viewer) -> invoices:read     : ALLOW (Role 'viewer' contains 'invoices:read')\n"
        "- Alex (viewer) -> invoices:update   : DENY  (Role 'viewer' lacks 'invoices:update')\n"
        "- Sam (analyst) -> reports:read      : ALLOW (Role 'finance-analyst' contains 'reports:read')\n"
        "- Riley (admin) -> users:manage      : ALLOW (Role 'billing-admin' contains 'users:manage')\n\n"
        "TASK E: ABAC Evaluation Results\n"
        "- Case 1 (finance/internal/Managed)  : ALLOW (All 3 conditions satisfied)\n"
        "- Case 2 (sales/internal/Managed)    : DENY  (Department mismatch)\n"
        "- Case 3 (finance/confidential/Mngd) : DENY  (Classification 'confidential' not permitted)\n"
        "- Case 4 (finance/public/Unmanaged)  : DENY  (Device is unmanaged)\n\n"
        "TASK F: API Access Decision Simulation (GET /invoices/{id})\n"
        "- Positive Test: HTTP 200 OK | Resource access granted\n"
        "- Negative Test 1 (ID Token Misuse): HTTP 401 Unauthorized | 'Invalid token purpose: id_token'\n"
        "- Negative Test 2 (Missing Scope)   : HTTP 403 Forbidden | 'Token lacks required invoices:read scope'\n"
        "- Negative Test 3 (Unmanaged Device): HTTP 403 Forbidden | 'ABAC policy denied: device is unmanaged'\n"
    )
    add_code_block(doc, exec_text)

    output_filename = os.path.join(base_dir, "Lab11_Akishev_IS-2406.docx")
    doc.save(output_filename)
    print(f"Report successfully generated and saved to: {output_filename}")

if __name__ == "__main__":
    generate_report_docx()
