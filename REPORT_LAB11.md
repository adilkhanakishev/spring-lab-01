# JSC «INTERNATIONAL INFORMATION TECHNOLOGY UNIVERSITY»
### Faculty of Business, Media and Management · Department of Information Systems
### LABORATORY WORK REPORT
**Topic:** Token-Based and Federated Security (JWT • OAuth 2.1 • OpenID Connect • RBAC • ABAC)  
**Course:** RWPSF 3305 — Web Application Development with Spring Framework / Enterprise Systems Security  
**Educational Programme:** 6B06105 — Information Systems, 3rd year, 6th semester  
**Student:** Akishev Adilkhan (Акишев Адильхан)  
**Group:** IS-2406 (IT1-2406)  
**Lecturer:** Yemberdiyeva Aknur (Ембердиева Ақнұр), Senior Lecturer  
**Repository Directory:** `C:\Users\Asus\Desktop\spring-lab-01`  

---

## 1. Laboratory Overview & Objectives

The objective of this laboratory work is to master the theoretical and practical foundations of modern token-based identity, delegated authorization, and access control models. 

Key competencies acquired:
1. Understanding the internal architecture of compact signed JSON Web Tokens (JWT) and safely interpreting cryptographic claims.
2. Formulating a production-grade token validation checklist for Resource Servers.
3. Analyzing the OAuth 2.1 Authorization Code Flow with Proof Key for Code Exchange (PKCE) and federated OpenID Connect (OIDC).
4. Evaluating and contrasting Role-Based Access Control (RBAC) and Attribute-Based Access Control (ABAC) models.
5. Designing a multi-tiered security gateway and audit logging architecture for sensitive enterprise REST APIs (`GET /invoices/{id}`).

---

## 2. Architecture & OAuth 2.1 / OIDC Flow Diagram

Below is the complete sequence diagram of the OAuth 2.1 Authorization Code flow with PKCE, OpenID Connect authentication, and subsequent token-protected Resource Server API requests.

```mermaid
sequenceDiagram
    autonumber
    actor User as Resource Owner (User)
    participant Client as Client Application (SPA / Mobile)
    participant AuthServer as Authorization Server (IdP / OIDC)
    participant ResServer as Resource Server (Finance API)

    Note over Client: 1. Generate code_verifier & derive code_challenge (SHA-256)
    Client->>AuthServer: 2. GET /authorize?response_type=code&client_id=...&code_challenge=...&state=...&scope=invoices:read openid profile
    AuthServer->>User: Prompt login credentials & consent screen
    User->>AuthServer: 3. Authenticate & grant consent
    AuthServer-->>Client: 4. 302 Redirect to redirect_uri with ?code=AUTH_CODE&state=...
    Note over Client: Verify returned state matches session state
    Client->>AuthServer: 5. POST /token (grant_type=authorization_code, code, code_verifier, client_id)
    Note over AuthServer: Validate code & verify SHA-256(code_verifier) == code_challenge
    AuthServer-->>Client: 6. 200 OK: { access_token (JWT), id_token (JWT), refresh_token, expires_in }
    Note over Client: Inspect ID Token for user session; store Access Token
    Client->>ResServer: 7. GET /invoices/INV-2026-9041 (Authorization: Bearer <Access_Token>)
    Note over ResServer: 8. Validate JWT (signature, iss, aud, exp, scope) + evaluate ABAC policy
    ResServer-->>Client: 9. 200 OK with Invoice Data (or 401/403 on validation failure)
```

![Figure 1. OAuth 2.1 Authorization Code Flow with PKCE & Token Validation](docs/figures/oauth_oidc_flow.png)

---

## 3. Task A — Inspect a Sample JWT

### Input Teaching Sample
- **Header:**
  ```json
  {
    "alg": "RS256",
    "typ": "JWT",
    "kid": "training-key-01"
  }
  ```
- **Payload:**
  ```json
  {
    "iss": "https://identity.example.edu",
    "sub": "user-1042",
    "aud": "https://api.example.edu",
    "iat": 1794301200,
    "exp": 1794304800,
    "scope": "invoices:read profile",
    "roles": ["finance-analyst"],
    "department": "finance"
  }
  ```

### Analysis and Questions

1. **What are the three parts of a compact signed JWT?**
   A compact signed JWT consists of three Base64URL-encoded parts separated by periods (`.`):
   $$\text{JWT} = \text{Base64URL}(\text{Header}) \,.\, \text{Base64URL}(\text{Payload}) \,.\, \text{Base64URL}(\text{Signature})$$
   - **Header:** Contains token metadata (signing algorithm `alg`, token type `typ`, and key ID `kid`).
   - **Payload:** Contains the claims (identity, authorization scopes, temporal validity, and custom attributes).
   - **Signature:** Cryptographic signature produced over `ASCII(Base64URL(Header) + "." + Base64URL(Payload))` using the private key of the identity provider.

2. **Which claim identifies the issuer? Which identifies the subject?**
   - **Issuer:** The `iss` claim identifies the issuing authority: `"iss": "https://identity.example.edu"`.
   - **Subject:** The `sub` claim identifies the principal/user who is the subject of the token: `"sub": "user-1042"`.

3. **What is the intended audience of this token?**
   - The `aud` claim identifies the intended recipient/resource server: `"aud": "https://api.example.edu"`. Only services matching this URI should accept this token.

4. **What permissions are represented by the `scope` claim?**
   - The `scope` claim contains space-delimited OAuth delegated permissions: `"invoices:read profile"`.
   - `invoices:read`: Permission to read financial invoice records.
   - `profile`: Permission to access basic user profile information.

5. **Which information is a role, and which is an attribute?**
   - **Role:** `"roles": ["finance-analyst"]`. This represents a named collection of permissions assigned to the user within a Role-Based Access Control (RBAC) scheme.
   - **Attribute:** `"department": "finance"`. This represents an intrinsic characteristic/property of the user used in Attribute-Based Access Control (ABAC) evaluation.

6. **Why can this sample not be accepted as proof of identity or access?**
   - This sample is **unsigned** (no third cryptographic signature segment exists).
   - In a production environment, anyone can tamper with or forge unsigned JSON payloads. Without a verifiable cryptographic signature matched against the issuer's public key (JWKS), the token provides **zero authenticity, zero integrity, and zero non-repudiation guarantees**.

---

## 4. Task B — Token Validation Checklist

### Production API Validation Table

| Check | Scenario | Expected Result | Technical Justification |
| :--- | :--- | :---: | :--- |
| **Signature** | Signature cannot be verified with a trusted issuer key | **Reject (401)** | The token integrity is compromised or the token was forged by an untrusted third party. |
| **Issuer (`iss`)** | Issuer differs from configured identity provider | **Reject (401)** | The token was issued by an untrusted or rogue Identity Provider. |
| **Audience (`aud`)** | Token is intended for another API | **Reject (403)** | Token substitution attack: an access token issued for a different service cannot be replayed here. |
| **Expiry (`exp`)** | Current time is later than `exp` | **Reject (401)** | Token has expired; caller must refresh the access token via the authorization server. |
| **Scope** | Token lacks `invoices:read` for a read request | **Deny (403)** | Token lacks the specific delegated permission required to perform the requested operation. |
| **Token Purpose** | An ID Token is presented to an API as an access token | **Reject (401)** | Misuse of token type: an ID Token is meant for client consumption, not API resource access. |

### Why Base64URL Decoding Does Not Establish Authenticity
Base64URL is strictly an encoding algorithm designed to safely transmit arbitrary binary data across HTTP headers and URLs; it offers neither encryption nor cryptographic integrity. Any client or intermediary can decode, modify, and re-encode a Base64URL string without restriction. Authenticity requires verifying that the cryptographic signature was generated by the trusted issuer's private key over the exact header and payload bytes. Without signature verification against a trusted public key (JWKS) and validation of standard claims (`iss`, `aud`, `exp`), decoded claims represent unverified, untrusted assertions.

---

## 5. Task C — OAuth 2.1 and OpenID Connect Flow

### Event Ordering (1 to 6)

| Step # | Event Description |
| :---: | :--- |
| **1** | The client creates a `code_verifier` and derives a `code_challenge`. |
| **2** | The client redirects the user to the authorization endpoint with `state`, `redirect_uri`, `scopes`, and `code_challenge`. |
| **3** | The user authenticates and grants the requested consent. |
| **4** | The authorization server redirects to the registered redirect URI with an authorization code. |
| **5** | The client exchanges the authorization code and its PKCE `code_verifier` at the token endpoint. |
| **6** | The authorization server returns tokens to the client. |

*(Original statements matched: 1st statement $\rightarrow$ Step 5; 2nd statement $\rightarrow$ Step 3; 3rd statement $\rightarrow$ Step 1; 4th statement $\rightarrow$ Step 6; 5th statement $\rightarrow$ Step 2; 6th statement $\rightarrow$ Step 4).*

### Short-Answer Questions

1. **What problem does PKCE help mitigate?**
   - PKCE (Proof Key for Code Exchange, RFC 7636) prevents **Authorization Code Interception Attacks**. On public clients (such as mobile apps or Single Page Applications) where client secrets cannot be securely stored, malicious apps could register the same custom URI scheme and intercept the authorization code. Because only the legitimate client possesses the secret `code_verifier` matching the pre-registered `code_challenge`, the attacker cannot redeem the stolen code for tokens.

2. **What is the purpose of the `state` parameter?**
   - The `state` parameter prevents **Cross-Site Request Forgery (CSRF)** in OAuth redirection flows. The client generates an unguessable cryptographic random value before redirecting the user and verifies that the exact same value is returned with the authorization code, ensuring the response corresponds to a session initiated by that same browser.

3. **What is the main difference between an OAuth access token and an OIDC ID Token?**
   - **Access Token:** Designed for the **Resource Server (API)**. It conveys authorization grants and scopes, allowing the bearer to access protected endpoints.
   - **ID Token:** Designed exclusively for the **Client Application**. It is an OpenID Connect artifact containing user identity assertions (`sub`, `email`, `auth_time`) used to establish the client-side user session.

4. **Which component issues tokens? Which component validates/enforces access to an API?**
   - **Issues tokens:** The **Authorization Server** (Identity Provider / IdP).
   - **Validates/enforces access:** The **Resource Server** (API Gateway / Backend Service).

---

## 6. Task D — RBAC Policy Exercise

### Role Permissions Setup
- `viewer`: `invoices:read`
- `finance-analyst`: `invoices:read`, `reports:read`
- `billing-admin`: `invoices:read`, `invoices:update`, `users:manage`

### Request Evaluations

| User | Assigned Role | Requested Action | Decision | Justification / Matched Role Permission |
| :--- | :--- | :--- | :---: | :--- |
| **Alex** | `viewer` | `invoices:read` | **ALLOW** | Role `viewer` explicitly contains the `invoices:read` permission. |
| **Alex** | `viewer` | `invoices:update` | **DENY** | Role `viewer` does not grant `invoices:update` (read-only privilege). |
| **Sam** | `finance-analyst` | `reports:read` | **ALLOW** | Role `finance-analyst` includes the `reports:read` permission. |
| **Riley** | `billing-admin` | `users:manage` | **ALLOW** | Role `billing-admin` includes the administrative `users:manage` permission. |

### Advantage and Limitation of RBAC
- **Advantage:** Simplicity and operational manageability. Permissions are aggregated into structured roles, making user provisioning, role auditing, and compliance verification straightforward for administrators.
- **Limitation:** Coarse granularity and lack of dynamic context ("role explosion"). RBAC cannot natively evaluate contextual attributes (such as department matching, object ownership, device security posture, or request time). Attempting fine-grained control requires creating dozens of hyper-specific roles (e.g., `finance-analyst-internal-managed-device`), which quickly becomes unmaintainable.

---

## 7. Task E — ABAC Policy Exercise

### Policy Definition
A user may read an invoice if and only if **all three** conditions evaluate to `true`:
1. $\text{subject.department} == \text{resource.department}$
2. $\text{resource.classification} \in \{\text{'internal'}, \text{'public'}\}$
3. $\text{environment.device_managed} == \text{true}$

### Decision Matrix

| Case | User Dept. | Invoice Dept. / Classification | Managed Device? | Decision | Justification / Failed Condition |
| :---: | :--- | :--- | :---: | :---: | :--- |
| **1** | `finance` | `finance` / `internal` | Yes | **ALLOW** | All conditions met: departments match (`finance`), classification `internal` is permitted, and device is managed. |
| **2** | `sales` | `finance` / `internal` | Yes | **DENY** | **Condition 1 failed:** Department mismatch (`subject.department 'sales' != resource.department 'finance'`). |
| **3** | `finance` | `finance` / `confidential` | Yes | **DENY** | **Condition 2 failed:** Classification `'confidential'` is not allowed (only `'internal'` or `'public'`). |
| **4** | `finance` | `finance` / `public` | No | **DENY** | **Condition 3 failed:** Device is not managed (`environment.device_managed == false`). |

### Extension Attribute Proposal
- **Proposed Attribute:** `environment.network_zone` or `environment.request_time`.
- **Policy Enhancement Example:**
  $$\text{environment.request_time} \in [08:00, 18:00] \quad \text{AND} \quad \text{environment.network_zone} == \text{"corporate_vpn"}$$
  This prevents after-hours data exfiltration and blocks requests originating from outside the trusted university network zone, even if credentials are compromised.

---

## 8. Task F — Design a Secure API Access Decision

### Target Endpoint
`GET /invoices/{id}` on the University Finance API.

### 1. Mandatory Resource Server Verification Pipeline (8 Checks)
Before returning any sensitive financial record, the Resource Server must execute the following sequential checks:
1. **Cryptographic Signature Verification:** Verify the JWT signature against the Authorization Server's public key retrieved from the trusted JWKS endpoint (`https://identity.example.edu/.well-known/jwks.json`), matching the `kid` header parameter.
2. **Algorithm Constraint:** Ensure the algorithm (`alg`) is strictly an authorized asymmetric algorithm (e.g., `RS256`); reject `none` and symmetric downgrade attacks (`HS256`).
3. **Issuer (`iss`) Validation:** Confirm `iss == "https://identity.example.edu"`.
4. **Audience (`aud`) Validation:** Confirm `aud == "https://api.example.edu"`.
5. **Temporal Validity:** Ensure $\text{nbf} \le \text{current\_time} \le \text{exp}$ (with a 30-second clock skew tolerance).
6. **Token Purpose / Typ Validation:** Ensure the token is an Access Token (`token_use == "access_token"` or absence of OIDC client `nonce`), rejecting ID Tokens presented to the API.
7. **OAuth Scope Authorization:** Ensure `scope` contains the delegated permission `invoices:read`.
8. **ABAC Policy Enforcement:** Evaluate runtime attributes:
   $$\text{claim.department} == \text{invoice.department} \quad \land \quad \text{invoice.classification} \in \{\text{'internal'}, \text{'public'}\} \quad \land \quad \text{ctx.device\_managed} == \text{true}$$

### 2. Required Claims and Attributes
- **From Token (Subject / Grant):** `iss`, `sub`, `aud`, `exp`, `nbf`, `scope`, `roles`, `department`, `token_use`.
- **From Target Resource (Invoice Record):** `invoice.id`, `invoice.department`, `invoice.classification`, `invoice.amount`.
- **From Request Context (Environment):** `device_managed`, `client_ip`, `request_time`, `correlation_id`.

### 3. Negative Test Cases

#### Negative Test Case 1: ID Token Misuse
- **Setup:** A user authenticates via OIDC and mistakenly passes the `id_token` in the `Authorization: Bearer <token>` header to `GET /invoices/INV-101`.
- **Validation Failure:** Check 6 fails (`token_use != "access_token"`, audience is the client ID instead of API URI).
- **Expected Outcome:** `HTTP 401 Unauthorized` with response payload:
  `{"error": "invalid_token", "error_description": "ID Token cannot be used as an API access token"}`.

#### Negative Test Case 2: ABAC Cross-Department Boundary Violation
- **Setup:** User `user-1042` has a valid, unexpired access token with `scope="invoices:read"`, but user department is `sales`, requesting invoice `INV-2026-9041` owned by `finance`.
- **Validation Failure:** Check 8 (ABAC evaluation) fails due to department mismatch.
- **Expected Outcome:** `HTTP 403 Forbidden` with response payload:
  `{"error": "insufficient_privileges", "error_description": "Subject department does not match resource owner department"}`.

### 4. Security Audit Logging Policy
To maintain regulatory compliance and facilitate forensic analysis while preventing credential leakage:
- **What MUST be logged:**
  - UTC Timestamp (ISO 8601).
  - Subject Identifier (`sub`, e.g., `user-1042`).
  - Client Application Identifier (`client_id`).
  - Action / HTTP Method and Request Path (`GET /invoices/INV-2026-9041`).
  - Authorization Decision (`ALLOW` or `DENY`).
  - Reason / Policy Rule Triggered (e.g., `ABAC_DEPT_MISMATCH`, `SCOPE_MISSING`).
  - Originating Client IP (`192.168.1.100`) and User-Agent.
  - Unique Request Correlation ID (`X-Correlation-ID`).
- **Security Rule (Zero Bearer Token Exposure):**
  - **The raw Bearer token, signature, and user credentials MUST NEVER be written to logs, console, or persistent storage.** If logs are compromised, leaked raw tokens would allow attackers to replay requests with full bearer privileges. Only the parsed, non-sensitive `sub` and correlation metadata may be recorded.

---

## 9. Conclusion (150–250 Words)

This laboratory work demonstrates the critical synergy between modern token-based federated identity (OAuth 2.1 and OpenID Connect) and fine-grained authorization models (RBAC and ABAC). Compact JSON Web Tokens provide a stateless, standardized format for propagating cryptographically verifiable identity claims and delegated scopes across distributed systems. However, security relies entirely on rigorous Resource Server validation: verifying digital signatures against trusted public keys, validating issuer, audience, and expiration constraints, and enforcing token purpose. Base64URL decoding alone offers no authenticity or integrity guarantees.

In comparing authorization models, Role-Based Access Control (RBAC) excels in administrative simplicity and coarse-grained role management, mapping users to well-defined business permissions. However, RBAC is inherently static and vulnerable to "role explosion" when context-aware security is required. Attribute-Based Access Control (ABAC) solves this limitation by evaluating multi-dimensional attributes across subjects, resources, and runtime environments (such as department boundaries, data classification, and managed device posture). In modern zero-trust enterprise architectures, the optimal strategy combines OAuth 2.1 delegated scopes for coarse API gating with contextual ABAC policies and sanitized audit logging to achieve robust, fine-grained access control.

---

## 10. Verification and Execution Output

The automated security evaluator script `lab11_security_evaluator.py` was executed to verify all test cases:

```text
======================================================================
TASK A & B: JWT Inspection and Validation
======================================================================
1. Decoded Header:
{
  "alg": "RS256",
  "typ": "JWT",
  "kid": "training-key-01"
}

2. Decoded Payload:
{
  "iss": "https://identity.example.edu",
  "sub": "user-1042",
  "aud": "https://api.example.edu",
  "iat": 1794301200,
  "exp": 1794304800,
  "scope": "invoices:read profile",
  "roles": [
    "finance-analyst"
  ],
  "department": "finance"
}

3. Validation Analysis:
 - Compact signed JWT contains 3 parts: Header.Payload.Signature (separated by dots)
 - Issuer (iss): https://identity.example.edu
 - Subject (sub): user-1042
 - Audience (aud): https://api.example.edu
 - Scopes granted: ['invoices:read', 'profile']
 - Role claim: roles=['finance-analyst'] (Role definition)
 - Attribute claim: department='finance' (User attribute)
 - Authenticity check: REJECT (The token is synthetic/unsigned; no signature can be verified against a JWKS public key).

======================================================================
TASK D: Role-Based Access Control (RBAC) Evaluation
======================================================================
User     | Assigned Role    | Requested Action   | Decision | Reason / Matched Permission
-------------------------------------------------------------------------------------
Alex     | viewer           | invoices:read      | ALLOW    | Role 'viewer' contains 'invoices:read'
Alex     | viewer           | invoices:update    | DENY     | Role 'viewer' lacks 'invoices:update' (only has: ['invoices:read'])
Sam      | finance-analyst  | reports:read       | ALLOW    | Role 'finance-analyst' contains 'reports:read'
Riley    | billing-admin    | users:manage       | ALLOW    | Role 'billing-admin' contains 'users:manage'

======================================================================
TASK E: Attribute-Based Access Control (ABAC) Evaluation
======================================================================
Case  | User Dept  | Res Dept / Class       | Managed?  | Decision | Justification / Failed Condition
------------------------------------------------------------------------------------------
1     | finance    | finance / internal     | Yes       | ALLOW    | All 3 conditions satisfied
2     | sales      | finance / internal     | Yes       | DENY     | Department mismatch ('sales' != 'finance')
3     | finance    | finance / confidential | Yes       | DENY     | Classification 'confidential' not allowed (must be 'internal' or 'public')
4     | finance    | finance / public       | No        | DENY     | Device is unmanaged (environment.device_managed == False)

======================================================================
TASK F: Secure API Access Decision Simulation (GET /invoices/{id})
======================================================================
Positive Test -> Status: 200 | Msg: OK: Resource access granted
Audit Log entry: {"timestamp": "2026-11-17T01:08:27Z", "client_ip": "192.168.1.100", "subject": "user-1042", "action": "invoices:read", "resource_id": "INV-2026-9041", "decision": "ALLOW", "reason": "Authorized by JWT validation, scope verification, and ABAC policy"}

Negative Test 1 (ID Token misuse) -> Status: 401 | Msg: Unauthorized: ID Token or invalid token type presented as access token
Audit Log entry: {"timestamp": "2026-11-17T01:08:27Z", "client_ip": "192.168.1.100", "subject": "user-1042", "action": "invoices:read", "resource_id": "INV-2026-9041", "decision": "DENY", "reason": "Invalid token purpose: id_token"}

Negative Test 2 (Missing Scope) -> Status: 403 | Msg: Forbidden: Insufficient scope
Audit Log entry: {"timestamp": "2026-11-17T01:08:27Z", "client_ip": "192.168.1.100", "subject": "user-1042", "action": "invoices:read", "resource_id": "INV-2026-9041", "decision": "DENY", "reason": "Token lacks required 'invoices:read' scope"}

Negative Test 3 (Unmanaged Device) -> Status: 403 | Msg: Forbidden: Access only permitted from managed devices
Audit Log entry: {"timestamp": "2026-11-17T01:08:27Z", "client_ip": "203.0.113.45", "subject": "user-1042", "action": "invoices:read", "resource_id": "INV-2026-9041", "decision": "DENY", "reason": "ABAC policy denied: device is unmanaged"}
```
