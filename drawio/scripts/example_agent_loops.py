"""Golden reference example: a two-loop agent architecture diagram.

This is the "modern system diagram" anatomy from aesthetics.md built end to end:
dashed loop panels with title pills seated on the border, pastel nodes with
monochrome line icons, a nested plugin table with micro-pipeline chips, canonical
2px edges with solid triangle arrowheads, bidirectional links where the flow really
is two-way, and a bottom feedback lane kept empty for the return route.

Run:  python3 example_agent_loops.py [out.drawio]
Then: draw-mcp-validate out.drawio --mode strict  and  export.sh out.drawio
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from diagram import Diagram

OUT = sys.argv[1] if len(sys.argv) > 1 else "/tmp/opencode/agent-loops.drawio"

d = Diagram("agent-loops", 2020, 980, font="Helvetica", rtl=False)

# ---------------- Loop 1: deterministic pipeline (a horizontal spine)
d.loop_panel(40, 40, 1240, 320, "Loop 1: Deterministic Pipeline", kind="id")
d.box("hunter", 640, 70, 280, 70, "Proactive Hunter", role="(Scheduled)", kind="plat")
d.box("ingest", 80, 210, 200, 100, "Data Ingestion", kind="infra", icon="db", row="loop1")
d.box("detect", 380, 210, 200, 100, "Detection", kind="id", icon="search", row="loop1")
d.box("triage", 680, 210, 200, 100, "Triage Gate", kind="decision", icon="filter", row="loop1")
d.box("case", 980, 210, 200, 100, "Case File", kind="plat", icon="file", row="loop1")

d.edge("e_ingest_detect", "ingest", "detect", [(280, 260), (380, 260)])
d.edge("e_detect_triage", "detect", "triage", [(580, 260), (680, 260)])
d.edge("e_triage_case", "triage", "case", [(880, 260), (980, 260)])
d.edge("e_obs", "hunter", "triage", [(780, 140), (780, 210)])
d.text("t_obs", 800, 162, 200, 26, "Observations", fs=14, bold=True, color="#2b2b2b")

# ---------------- Loop 2: orchestrator-worker with a plugin table
d.loop_panel(40, 420, 1940, 520, "Loop 2: Orchestrator-Worker (with Agent Plugins)", kind="plat")
d.row_card("plugins", 80, 480, 620, 380)
d.text("t_plugins", 80, 488, 620, 26, "Agent Plugins (as Extensions)",
       fs=15, bold=True, align="center", color="#444444")

ROWS = [
    ("investigator", "Investigator", "search", ["Plan", "Search", "Analyze", "Report"]),
    ("hunter2", "Hunter in-case", "target", ["Plan", "Hunt", "Enrich", "Report"]),
    ("threat", "Threat Intel", "globe", ["Query", "Correlate", "Enrich", "Report"]),
    ("forensics", "Forensics", "eye", ["Collect", "Analyze", "Report"]),
    ("rootcause", "Root-Cause", "network", ["Hypothesize", "Validate", "Report"]),
]
for i, (rid, name, ic, steps) in enumerate(ROWS):
    y = 522 + i * 64
    d.row_card(f"{rid}_row", 100, y, 580, 54)
    d.icon(f"{rid}_ic", ic, 114, y + 16, 22)
    d.text(f"{rid}_name", 144, y + 13, 130, 28, name, fs=14, bold=True, color="#222222")
    ws = [max(64, int(len(s) * 8.4) + 22) for s in steps]
    x = 660 - (sum(ws) + 18 * (len(ws) - 1))     # flow is right-aligned in the row
    for j, (s, w) in enumerate(zip(steps, ws)):
        cid = f"{rid}_s{j}"
        d.chip(cid, x, y + 13, w, 28, s, fs=14)
        if j:
            d.edge(f"{rid}_e{j}", f"{rid}_s{j-1}", cid,
                   [(x - 18, y + 27), (x, y + 27)],
                   clear=2, width=1.5, arrow_size=6, label_bold=False, late=True)
        x += w + 18

# ---------------- Orchestrator with an in-box capability list
d.box("orch", 780, 500, 260, 300, "", kind="id")
d.icon("orch_ic", "gear", 895, 522, 30)
d.text("t_orch", 780, 556, 260, 32, "Orchestrator", fs=18, bold=True, align="center", color="#222222")
for j, s in enumerate(["Plan & Decompose Tasks", "Manage Agent Workflows",
                       "Track Progress", "Synthesize Results"]):
    d.chip(f"orch_s{j}", 805, 612 + j * 44, 210, 32, s, fs=14)

# ---------------- Gateway, verdict, human
d.box("gw", 1140, 570, 260, 150, "Gateway", role="(Append Findings to Case File)",
      kind="auto", icon="db")
d.box("verdict", 1480, 560, 240, 170, "Verdict & Proposed Action", kind="decision", icon="scale")
d.box("human", 1780, 570, 200, 150, "Human Approval", kind="manual", icon="user")

# ---------------- Edges between the two loops and the happy path
d.edge("e_plug_orch", "plugins", "orch", [(700, 650), (780, 650)], double=True)
d.edge("e_orch_gw", "orch", "gw", [(1040, 650), (1140, 650)], double=True)
d.edge("e_gw_verdict", "gw", "verdict", [(1400, 645), (1480, 645)])
d.edge("e_verdict_human", "verdict", "human", [(1720, 645), (1780, 645)])
d.edge("e_case_gw", "case", "gw", [(1160, 310), (1160, 570)], double=True)
d.text("t_findings", 1185, 400, 210, 26, "Findings (Appended)", fs=14, bold=True, color="#2b2b2b")

# ---------------- Feedback lane: the bottom lane stays empty for the return route
d.edge("e_feedback", "human", "orch", [(1880, 720), (1880, 885), (870, 885), (870, 800)])
d.text("t_approved", 1230, 892, 260, 26, "Approved Action", fs=14, bold=True,
       align="center", color="#2b2b2b")

print(d.check())
print(d.save(OUT))
