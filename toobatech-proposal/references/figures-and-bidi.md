# Figures and bidi for the proposal template

## 1. Figure sizing (A4)

The figure is inserted at 14–15.5 cm width. Effective font size:

```
pt ≈ fontSize_px × (155 mm / canvas_px) / 0.3528
```

So a 900 px canvas with 17 px labels prints at ≈ 8.3 pt. Practical rule:

- canvas width **820–960 px**;
- node title 15–18 px, secondary text 13–15 px, edge labels 13–14 px;
- a wide short figure (6 boxes in a row) is unreadable at 15 cm; use two rows of
  three, or fewer nodes with bigger type. This was a direct user correction.

## 2. Use the drawio skill

Load the `drawio` (persian-drawio) skill. Its builder and exporter:

```bash
SK=~/.agents/skills/persian-drawio/scripts
python3 $SK/example_agent_loops.py   # reference look
$SK/export.sh fig.drawio fig.png     # headless PNG @2x
```

Rules that matter here:

- every Persian label: `fontFamily=Vazirmatn; textDirection=rtl;`
- palette from `diagram.py` (`id`, `plat`, `auto`, `decision`, `manual`, `infra`,
  `user`, `card`); no ad-hoc colors;
- call `d.check()` before export and open the PNG: no overlap, no edge through a
  box, no clipped label;
- caption below the image, `شکل N: ...`, and a sentence in the body that points to it.

Figure numbering is per document and continuous (شکل ۱ …). Table numbering is
separate and continuous.

## 3. Canonical agentic-SOC architecture (phase 3)

Use this flow when the proposal is about the SOC product. It supersedes any older
pipeline drawing with an Observation Pool and a single Triage path.

```
منابع داده (RAN, Core, SIM, OSS, SIEM, CTI)
        |
جمع‌آوری و نرمال‌سازی (Kafka, Flink, parsers, Hash, lineage)
        |                         \
        v                          v
تشخیص سریع (Big data + ML)        SIEM (existing alerts)
        |                          |
        v                          v
گراف دانش (updated continuously)  عامل Triage
        |                          |
        v                          |
عامل Threat Hunting  ---- case ---+
   (no stop, watches graph)        |
        \                          /
         v                        v
              Orchestrator
       (sub-agents + tools: Forensics, Zero Trust, CTI, graph, SIEM, evidence)
                       |
                       v
        فضای کاری تحقیق و پرونده حادثه (human approval)
                       |
                       v
        حاکمیت: model gateway, tool allow-list, decision log
```

- Collection output goes **simultaneously** to fast detection and SIEM.
- Fast detection updates the graph; Threat Hunting creates a case from the graph.
- Triage creates a case from a positive SIEM alert.
- Orchestrator owns deep analysis, Forensics and Zero Trust, via sub-agents.
- Response proposes actions with risk labels; the human approves.

Sequence figure: collection → fast detection + SIEM (parallel) → case by Triage or
TH → Orchestrator assignment → deep analysis → response and human approval.

## 4. Bidi fixes

### Persian number followed by a Latin unit

In an RTL paragraph, `۴۸ vCPU` can render as `vCPU ۴۸`, and a comma list reorders
badly. Insert LRM before the number:

```
\u200e۴۸ vCPU، ۱۶۰ GB
```

Apply it automatically in text/table builders with a regex before any digit run
followed by whitespace and a Latin letter.

### Hardware-spec cells

`۱۰۴ vCPU، ۴۱۶ GB، ۲۱ TB` should be an **LTR cell**: paragraph `bidi=0`, run
`rtl=false`, centered. Mixed-direction reordering will otherwise move the leading
number to the end of the cell.

### Bullets

Do not use `•\t` in an RTL paragraph; the tab jumps to the left margin. Use `•  `
plus a hanging indent.

### Arrows and hyphens

Never type `←` or `→` in prose; draw arrows inside figures only (as vector shapes).
Never use a dash as a caption separator.

## 5. Verification

After inserting figures:

1. render to PDF and open the page;
2. check that the figure is not split, not clipped, and that its caption is on the
   same page;
3. check that the body text references the figure number;
4. keep the `.drawio` source in the delivery folder.
