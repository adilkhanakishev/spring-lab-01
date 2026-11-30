import os
import matplotlib.pyplot as plt
import matplotlib.patches as patches

os.makedirs(r"C:\Users\Asus\Desktop\spring-lab-01\docs\figures", exist_ok=True)
output_path = r"C:\Users\Asus\Desktop\spring-lab-01\docs\figures\oauth_oidc_flow.png"

fig, ax = plt.subplots(figsize=(11, 7.5), dpi=300)
ax.set_facecolor("#0F172A")
fig.patch.set_facecolor("#0F172A")

# Lifelines
cols = {
    "client": 1.5,
    "authz": 5.5,
    "resource": 9.5
}

# Draw header boxes
boxes = [
    ("Client Application\n(SPA / Web App)", cols["client"], "#2563EB"),
    ("Authorization Server\n(OIDC / OAuth 2.1 IdP)", cols["authz"], "#7C3AED"),
    ("Resource Server\n(Finance API / Invoices)", cols["resource"], "#059669")
]

for title, x, color in boxes:
    rect = patches.FancyBboxPatch((x - 1.2, 8.8), 2.4, 0.9,
                                  boxstyle="round,pad=0.1,rounding_size=0.15",
                                  facecolor=color, edgecolor="#FFFFFF", linewidth=1.5)
    ax.add_patch(rect)
    ax.text(x, 9.25, title, color="white", fontsize=11, fontweight="bold",
            ha="center", va="center")

# Draw vertical dashed lifelines
for x in cols.values():
    ax.plot([x, x], [1.0, 8.8], color="#475569", linestyle="--", linewidth=1.5, zorder=1)

# Sequence steps
steps = [
    # (y, from_x, to_x, text, step_num, is_return)
    (8.2, cols["client"], cols["client"], "1. Generate code_verifier & code_challenge", "1", False),
    (7.4, cols["client"], cols["authz"], "2. /authorize?code_challenge, state, redirect_uri, scope", "2", False),
    (6.6, cols["authz"], cols["authz"], "3. User Authenticates & Grants Consent", "3", False),
    (5.8, cols["authz"], cols["client"], "4. 302 Redirect to redirect_uri with ?code=AUTH_CODE&state=...", "4", True),
    (4.8, cols["client"], cols["authz"], "5. POST /token (grant_type=code, code, code_verifier)", "5", False),
    (3.8, cols["authz"], cols["client"], "6. Returns: Access Token (JWT) + ID Token (OIDC)", "6", True),
    (2.6, cols["client"], cols["resource"], "7. GET /invoices/{id} [Header: Bearer <Access_Token>]", "7", False),
    (1.6, cols["resource"], cols["client"], "8. Token Validated (Signature, exp, aud, scope, ABAC) -> HTTP 200 OK", "8", True),
]

for y, x1, x2, text, num, is_return in steps:
    if x1 == x2:
        # Self call / action
        rect = patches.FancyBboxPatch((x1 - 1.4, y - 0.25), 2.8, 0.5,
                                      boxstyle="round,pad=0.08,rounding_size=0.1",
                                      facecolor="#1E293B", edgecolor="#38BDF8", linewidth=1.2)
        ax.add_patch(rect)
        ax.text(x1, y, text, color="#38BDF8", fontsize=9, fontweight="bold", ha="center", va="center")
    else:
        # Arrow between actors
        color = "#34D399" if is_return else "#60A5FA"
        ls = "--" if is_return else "-"
        ax.annotate(
            "", xy=(x2, y), xytext=(x1, y),
            arrowprops=dict(arrowstyle="->", color=color, lw=2, linestyle=ls)
        )
        mid_x = (x1 + x2) / 2
        bg_box = dict(boxstyle="round,pad=0.25", facecolor="#1E293B", edgecolor=color, alpha=0.9, lw=1)
        ax.text(mid_x, y + 0.22, text, color="#F8FAFC", fontsize=9, fontweight="bold",
                ha="center", va="center", bbox=bg_box)

ax.set_xlim(0, 11)
ax.set_ylim(0.8, 10.2)
ax.axis("off")

plt.title("OAuth 2.1 Authorization Code Flow with PKCE & Token-Based Resource Access",
          color="#F8FAFC", fontsize=14, fontweight="bold", pad=20)
plt.tight_layout()
plt.savefig(output_path, dpi=300, facecolor=fig.get_facecolor(), edgecolor="none")
print(f"Diagram successfully saved to {output_path}")
