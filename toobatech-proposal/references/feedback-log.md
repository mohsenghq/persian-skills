# Feedback log

This file is the memory of the skill. Each entry is a real user correction.
**Whenever the user gives new feedback, append an entry here and update the rule
it touches in `formatting-rules.md`, `template-anatomy.md` or `figures-and-bidi.md`.**
Newest first.

---

## 2026-12-01 — Fifth review: identifiers, alignment, lab scale, ops table

**User said:** doc number format is `tt_{project}_{phase}_{date}` like
`tt_soc_p1_14050910`; table data is still left-aligned and must be **centered**;
the lab phase has limited resources, so Table 1 of report 2 and Table 4 must be
much smaller and resources reduced; the operational plan table must be copied
**exactly** from the attached `Telematics proposal1405-06-14.docx`.

**Rules changed:**
- Document number pattern: `tt_{project}_{phase}_{date}` (`SKILL.md` §1, rules §1).
- Table body alignment: **center** (supersedes the earlier "right" request).
- Any cost that implies infrastructure is removed; lab sizing scaled down by
  roughly 20× for throughput and to ~22 vCPU / 88 GB / 2.2 TB total.
- Operational plan: landscape, two header rows, merged phase/no/cost, columns
  `ردیف | عنوان فاز | اقدام | هزینه (م.ر) | زمان (ماه) | نتیجه | ماه ۱..N`,
  green `#3A7C22` bars, total row (`formatting-rules.md` §6).

---

## 2026-12-01 — Fourth review: money, months, WBS page

**User said:** do not put cost in the resources section because the client supplies
resources; personnel cost about 800 for project 1 and 950 for project 2; project 1
and 2 last two months each and project 3 eight months, with no week unit; the WBS
page must follow the company standard, be **landscape**, and show each phase output.

**Rules changed:**
- Personnel-only costing with a lump sum in `جمع`; no resource cost.
- Durations in months only; steps are `گام`.
- WBS is a landscape section in company layout with a phase-output column.

---

## 2026-12-01 — Third review: phases, alignment, captions, architecture, name spacing

**User said:** phase 1 is 4 weeks (later changed to months), do not write
"پروپوزال یک"; phase 2 is 4 weeks; phase 3 is 20 weeks (later changed);
table content right-aligned; captions italic, gray, smaller; the phase-3
architecture is wrong and must follow the described flow; the company name renders
glued; captions must use `:` instead of `-`.

**Rules changed:**
- Deliverables named by phase (`فاز N`), never `پروپوزال N`.
- Captions italic / gray `#595959` / 10 pt / colon separator.
- SOC architecture rewritten to: collection → fast detection + SIEM in parallel →
  graph updates + TH cases / Triage cases → Orchestrator → Forensics + Zero Trust.
- Company-name run-boundary spacing fixed with a non-breaking space.

---

## 2026-12-01 — Second review: use the company proposal template and draw.io

**User said:** base the documents on `Too–14050725–SOC-proposal–V1.3.docx` and copy
the content into that template; rebuild the images with draw.io.

**Rules changed:**
- Canonical template is the `Too-...` file, copied to
  `~/Templates/docx/toobatech/proposal-template.docx`.
- Figures come from the drawio skill, not hand-built HTML.

---

## 2026-12-01 — First brief

**User asked:** take the three new proposals, put them in the company template for
همراه اول; keep English technical terms; shorten and clarify headings; follow a
standard Iranian proposal structure with a phase table containing an embedded Gantt
that does not break; expand phases 1 and 2 slightly and phase 3 substantially;
leave costs, person-hours and management fields blank; add downloaded images or
precise architecture diagrams with captions and text references.

**Rules changed:** the initial structure, short headings, Gantt-inside-table,
blank cost/management fields, figure captions and references.
