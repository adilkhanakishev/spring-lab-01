"""
Laboratory Work: Token-Based and Federated Security
JWT, OAuth 2.1, OpenID Connect, RBAC, ABAC
Author: Akishev Adilkhan (IS-2406)
Course: Web Application Development with Spring Framework / Distributed Systems Security
IITU (International Information Technology University)
"""

import json
import base64
import time

def b64url_decode(input_str: str) -> str:
    rem = len(input_str) % 4
    if rem > 0:
        input_str += "=" * (4 - rem)
    return base64.urlsafe_b64decode(input_str.encode("utf-8")).decode("utf-8")

# --- Task A & B: Token Structure & Decoding ---
def inspect_jwt():
    print("=" * 70)
    print("TASK A & B: JWT Inspection and Validation")
    print("=" * 70)
    
    header = {"alg": "RS256", "typ": "JWT", "kid": "training-key-01"}
    payload = {
        "iss": "https://identity.example.edu",
        "sub": "user-1042",
        "aud": "https://api.example.edu",
        "iat": 1794301200,
        "exp": 1794304800,
        "scope": "invoices:read profile",
        "roles": ["finance-analyst"],
        "department": "finance"
    }
    
    print("1. Decoded Header:")
    print(json.dumps(header, indent=2))
    print("\n2. Decoded Payload:")
    print(json.dumps(payload, indent=2))
    print("\n3. Validation Analysis:")
    print(" - Compact signed JWT contains 3 parts: Header.Payload.Signature (separated by dots)")
    print(f" - Issuer (iss): {payload['iss']}")
    print(f" - Subject (sub): {payload['sub']}")
    print(f" - Audience (aud): {payload['aud']}")
    print(f" - Scopes granted: {payload['scope'].split()}")
    print(f" - Role claim: roles={payload['roles']} (Role definition)")
    print(f" - Attribute claim: department='{payload['department']}' (User attribute)")
    print(" - Authenticity check: REJECT (The token is synthetic/unsigned; no signature can be verified against a JWKS public key).")


# --- Task D: RBAC Engine ---
def run_rbac():
    print("\n" + "=" * 70)
    print("TASK D: Role-Based Access Control (RBAC) Evaluation")
    print("=" * 70)
    
    role_permissions = {
        "viewer": {"invoices:read"},
        "finance-analyst": {"invoices:read", "reports:read"},
        "billing-admin": {"invoices:read", "invoices:update", "users:manage"}
    }
    
    requests = [
        {"user": "Alex", "role": "viewer", "action": "invoices:read"},
        {"user": "Alex", "role": "viewer", "action": "invoices:update"},
        {"user": "Sam", "role": "finance-analyst", "action": "reports:read"},
        {"user": "Riley", "role": "billing-admin", "action": "users:manage"}
    ]
    
    print(f"{'User':<8} | {'Assigned Role':<16} | {'Requested Action':<18} | {'Decision':<8} | {'Reason / Matched Permission'}")
    print("-" * 85)
    for req in requests:
        user = req["user"]
        role = req["role"]
        action = req["action"]
        perms = role_permissions.get(role, set())
        
        if action in perms:
            decision = "ALLOW"
            reason = f"Role '{role}' contains '{action}'"
        else:
            decision = "DENY"
            reason = f"Role '{role}' lacks '{action}' (only has: {sorted(list(perms))})"
            
        print(f"{user:<8} | {role:<16} | {action:<18} | {decision:<8} | {reason}")


# --- Task E: ABAC Engine ---
def run_abac():
    print("\n" + "=" * 70)
    print("TASK E: Attribute-Based Access Control (ABAC) Evaluation")
    print("=" * 70)
    
    cases = [
        {"case": 1, "user_dept": "finance", "res_dept": "finance", "classification": "internal", "managed": True},
        {"case": 2, "user_dept": "sales", "res_dept": "finance", "classification": "internal", "managed": True},
        {"case": 3, "user_dept": "finance", "res_dept": "finance", "classification": "confidential", "managed": True},
        {"case": 4, "user_dept": "finance", "res_dept": "finance", "classification": "public", "managed": False},
    ]
    
    print(f"{'Case':<5} | {'User Dept':<10} | {'Res Dept / Class':<22} | {'Managed?':<9} | {'Decision':<8} | {'Justification / Failed Condition'}")
    print("-" * 90)
    
    for c in cases:
        c_num = c["case"]
        u_dept = c["user_dept"]
        r_dept = c["res_dept"]
        r_cls = c["classification"]
        mng = c["managed"]
        
        cond1 = (u_dept == r_dept)
        cond2 = (r_cls in ["internal", "public"])
        cond3 = (mng is True)
        
        failures = []
        if not cond1:
            failures.append(f"Department mismatch ('{u_dept}' != '{r_dept}')")
        if not cond2:
            failures.append(f"Classification '{r_cls}' not allowed (must be 'internal' or 'public')")
        if not cond3:
            failures.append("Device is unmanaged (environment.device_managed == False)")
            
        if cond1 and cond2 and cond3:
            decision = "ALLOW"
            reason = "All 3 conditions satisfied"
        else:
            decision = "DENY"
            reason = "; ".join(failures)
            
        res_info = f"{r_dept} / {r_cls}"
        mng_str = "Yes" if mng else "No"
        print(f"{c_num:<5} | {u_dept:<10} | {res_info:<22} | {mng_str:<9} | {decision:<8} | {reason}")


# --- Task F: Comprehensive Secure API Gateway Simulation ---
def simulate_api_gateway(token: dict, resource: dict, env: dict, requested_action: str):
    """
    Simulates resource server enforcement for GET /invoices/{id}
    """
    audit_event = {
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "client_ip": env.get("client_ip", "10.0.4.15"),
        "subject": token.get("sub", "anonymous"),
        "action": requested_action,
        "resource_id": resource.get("id"),
        "decision": "DENY",
        "reason": None
    }
    
    # 1. Signature & Key check (simulation)
    if not token.get("_signature_verified", False):
        audit_event["reason"] = "JWT signature verification failed or missing"
        return 401, "Unauthorized: Invalid token signature", audit_event
        
    # 2. Issuer check
    if token.get("iss") != "https://identity.example.edu":
        audit_event["reason"] = f"Untrusted issuer: {token.get('iss')}"
        return 401, "Unauthorized: Untrusted token issuer", audit_event
        
    # 3. Audience check
    if token.get("aud") != "https://api.example.edu":
        audit_event["reason"] = f"Token audience mismatch: {token.get('aud')}"
        return 403, "Forbidden: Token not intended for this API audience", audit_event
        
    # 4. Expiration check
    current_time = 1794302000 # fixed reference within validity window
    if token.get("exp", 0) < current_time:
        audit_event["reason"] = "Token has expired"
        return 401, "Unauthorized: Token expired", audit_event
        
    # 5. Token Purpose / Type check
    if token.get("token_use") != "access_token":
        audit_event["reason"] = f"Invalid token purpose: {token.get('token_use')}"
        return 401, "Unauthorized: ID Token or invalid token type presented as access token", audit_event
        
    # 6. OAuth Scope check
    scopes = token.get("scope", "").split()
    if requested_action == "invoices:read" and "invoices:read" not in scopes:
        audit_event["reason"] = "Token lacks required 'invoices:read' scope"
        return 403, "Forbidden: Insufficient scope", audit_event
        
    # 7. ABAC Policy evaluation
    if token.get("department") != resource.get("department"):
        audit_event["reason"] = "ABAC policy denied: department mismatch"
        return 403, "Forbidden: Subject department does not match invoice department", audit_event
        
    if resource.get("classification") not in ["internal", "public"]:
        audit_event["reason"] = "ABAC policy denied: resource classification restricted"
        return 403, "Forbidden: Resource classification not accessible", audit_event
        
    if not env.get("device_managed", False):
        audit_event["reason"] = "ABAC policy denied: device is unmanaged"
        return 403, "Forbidden: Access only permitted from managed devices", audit_event
        
    # All checks passed
    audit_event["decision"] = "ALLOW"
    audit_event["reason"] = "Authorized by JWT validation, scope verification, and ABAC policy"
    return 200, "OK: Resource access granted", audit_event


def run_api_tests():
    print("\n" + "=" * 70)
    print("TASK F: Secure API Access Decision Simulation (GET /invoices/{id})")
    print("=" * 70)
    
    resource = {"id": "INV-2026-9041", "department": "finance", "classification": "internal", "amount": 14500.00}
    env_managed = {"device_managed": True, "client_ip": "192.168.1.100"}
    env_unmanaged = {"device_managed": False, "client_ip": "203.0.113.45"}
    
    valid_token = {
        "_signature_verified": True,
        "token_use": "access_token",
        "iss": "https://identity.example.edu",
        "sub": "user-1042",
        "aud": "https://api.example.edu",
        "exp": 1794304800,
        "scope": "invoices:read profile",
        "department": "finance"
    }
    
    # Positive Case
    status, msg, log = simulate_api_gateway(valid_token, resource, env_managed, "invoices:read")
    print(f"Positive Test -> Status: {status} | Msg: {msg}")
    print(f"Audit Log entry: {json.dumps(log)}")
    
    # Negative Case 1: ID token presented instead of Access token
    id_token = dict(valid_token, token_use="id_token")
    status, msg, log = simulate_api_gateway(id_token, resource, env_managed, "invoices:read")
    print(f"\nNegative Test 1 (ID Token misuse) -> Status: {status} | Msg: {msg}")
    print(f"Audit Log entry: {json.dumps(log)}")
    
    # Negative Case 2: Scope missing
    missing_scope_token = dict(valid_token, scope="profile")
    status, msg, log = simulate_api_gateway(missing_scope_token, resource, env_managed, "invoices:read")
    print(f"\nNegative Test 2 (Missing Scope) -> Status: {status} | Msg: {msg}")
    print(f"Audit Log entry: {json.dumps(log)}")
    
    # Negative Case 3: Unmanaged Device (ABAC failure)
    status, msg, log = simulate_api_gateway(valid_token, resource, env_unmanaged, "invoices:read")
    print(f"\nNegative Test 3 (Unmanaged Device) -> Status: {status} | Msg: {msg}")
    print(f"Audit Log entry: {json.dumps(log)}")


if __name__ == "__main__":
    inspect_jwt()
    run_rbac()
    run_abac()
    run_api_tests()
python lab11_security_evaluator.py