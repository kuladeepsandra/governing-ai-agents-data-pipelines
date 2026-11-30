"""Draw Fig. 1 (three-plane reference architecture) as vector PDF and 600-dpi PNG."""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "DejaVu Serif"],
                     "font.size": 7, "pdf.fonttype": 42})
HERE = os.path.dirname(os.path.abspath(__file__))
NL = "\n"
fig, ax = plt.subplots(figsize=(7.16, 3.9))  # IEEE double-column width
ax.set_xlim(0, 100); ax.set_ylim(0, 60); ax.axis("off")

GOV, CTL, DAT, EDGE, RED = "#E8EEF7", "#EAF4EA", "#F7F1E6", "#333333", "#8B1A1A"


def plane(y, h, color, title, right=False):
    ax.add_patch(FancyBboxPatch((1, y), 98, h, boxstyle="round,pad=0.2,rounding_size=1.2",
                                fc=color, ec=EDGE, lw=0.8))
    ax.text(90 if right else 2.5, y + h - 2.0, title, fontsize=8, fontweight="bold", va="center",
            ha="right" if right else "left")


def box(x, y, w, h, lines, fc="white", lw=0.6, fs=6.5):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.15,rounding_size=0.6",
                                fc=fc, ec=EDGE, lw=lw))
    ax.text(x + w / 2, y + h / 2, NL.join(lines), ha="center", va="center", fontsize=fs,
            linespacing=1.15)


def varrow(x, y1, y2, label=None, both=False, color=EDGE, dashed=False, lw=0.7):
    ax.annotate("", xy=(x, y2), xytext=(x, y1),
                arrowprops=dict(arrowstyle="<|-|>" if both else "-|>", lw=lw, color=color,
                                shrinkA=0, shrinkB=0, mutation_scale=7,
                                linestyle=(0, (3, 1.5)) if dashed else "-"))
    if label:
        ax.text(x + 0.8, 39.0, label, fontsize=5.8, va="center", style="italic", color=color)


# Governance plane (y 41-59)
plane(41, 18, GOV, "GOVERNANCE PLANE")
gov = [(["Policy decision", "point (OPA/Cedar)", "signed decisions"], 2.5),
       (["Autonomy", "registry", "(role x domain)"], 18.5),
       (["Contract & asset", "risk catalogue", "(effective tiers)"], 34.5),
       (["Approval", "service", "(digest-bound)"], 50.5),
       (["Evidence store", "(lineage, traces,", "audit ledger)"], 66.5),
       (["Credential", "broker"], 82.5)]
for lines, x in gov:
    box(x, 42.5, 14.5, 11, lines)

# Agent control plane (y 16-37)
plane(16, 21, CTL, "AGENT CONTROL PLANE", right=True)
box(3, 25.5, 82, 7.2,
    ["Tool gateway (MCP servers): least-privilege tools  |  context labelling and inheritance  |  velocity budgets",
     "OpenTelemetry spans  |  OpenLineage agent facets (changes and denied attempts)"],
    lw=0.9, fs=6.6)
for i, r in enumerate(["Planner", "Builder", "Validator", "Operator", "Repair", "Steward"]):
    box(3 + i * 10.8, 17.5, 9.6, 4.6, [r], fs=6.2)
ax.text(3.2, 23.8, "agent roles (a level is granted per role and asset domain)",
        fontsize=5.8, style="italic", va="center")
ax.annotate("", xy=(50, 25.3), xytext=(50, 22.3),
            arrowprops=dict(arrowstyle="<|-|>", lw=0.6, color=EDGE, shrinkA=0, shrinkB=0,
                            mutation_scale=6))

# Data plane (y 1-13)
plane(1, 12, DAT, "DATA PLANE")
data = [["Ingestion"], ["Lakehouse storage", "(versioned tables)"], ["Transformation", "(SQL / dbt / Spark)"],
        ["Orchestration"], ["Quality checks"], ["Serving (BI,", "features, retrieval)"]]
for i, lines in enumerate(data):
    box(3 + i * 16, 2.2, 13.5, 6.5, lines)

# Gateway <-> governance (all labels sit in the gap between the planes)
varrow(9.5, 32.9, 42.3, "decide(action)")
varrow(25.5, 42.3, 32.9, "level")
varrow(41.5, 42.3, 32.9, "tier, owner")
varrow(57.5, 32.9, 42.3, "escalate", both=True)
varrow(68.5, 32.9, 42.3, "events")
# Credential broker -> data plane, beside the gateway
varrow(92, 42.3, 13.3, color=RED, dashed=True, lw=0.9)
ax.text(91.2, 27, NL.join(["scoped", "credential", "per signed", "decision"]), fontsize=5.8,
        color=RED, style="italic", ha="right", va="center")
# Gateway -> data plane
ax.annotate("", xy=(80, 13.3), xytext=(80, 25.3),
            arrowprops=dict(arrowstyle="-|>", lw=0.7, color=EDGE, shrinkA=0, shrinkB=0,
                            mutation_scale=7))
ax.text(79.2, 19.8, "permitted" + NL + "actions only", fontsize=5.8, style="italic", ha="right", va="center")

fig.tight_layout(pad=0.1)
fig.savefig(os.path.join(HERE, "fig1_architecture.pdf"))
fig.savefig(os.path.join(HERE, "fig1_architecture.png"), dpi=600)
print("saved fig1_architecture.pdf/.png")
