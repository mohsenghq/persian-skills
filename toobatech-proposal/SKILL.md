---
name: toobatech-proposal
description: Write project proposals in the ToobaTech company template (the "Too-...-SOC-proposal" / "قالب شرکت" family) as Persian RTL Word files. Covers intake questions, cover/شناسنامه/تاریخچه/TOC mechanics, heading and table standards, captions, phased durations in months, personnel-only costing, the landscape operational-plan table, draw.io figures, bidi fixes and the render/verify pipeline. Use whenever a proposal, طرح, or فاز must be delivered in the company template, or when the user says قالب شرکت / قالب طوبی تک / پروپوزال.
---

# ToobaTech proposal in the company template

This skill turns raw technical content into a company-standard Persian proposal:
cover, حق طبع و نشر, شناسنامه سند, تاریخچه نگارش, فهرست مطالب, numbered body,
landscape operational plan, figures and appendices.

It exists because the template has several traps that cost a full day to find:
data-bound cover titles, a field-based TOC, section numbering that restarts,
company-name words split across runs, and renders that silently serve stale PDFs.

## 0. The skill must grow with every feedback

**Every user correction is a permanent rule.** When the user changes wording,
layout, numbers, a table, a caption, the cover, or rejects an output:

1. Append a dated entry to [references/feedback-log.md](references/feedback-log.md):
   what the user said, what changed, and the rule that now follows from it.
2. If the feedback contradicts an existing rule, edit the rule in
   [references/formatting-rules.md](references/formatting-rules.md) or
   [references/template-anatomy.md](references/template-anatomy.md) in place,
   and note "supersedes YYYY-MM-DD" in the log. Never leave two conflicting rules.
3. Add a one-line entry under "Changelog" below and bump the date.
4. Commit and push `~/.agents/skills` (see §7).

An output that ignores a logged feedback is a bug. Before delivering, re-read the
feedback log and tick every item.

## 1. Intake before building

Ask, and never guess:

- کارفرما (client). The template default is `شرکت ارتباطات سیار همراه اول`.
- عنوان پروژه (program title, e.g. `سامانه Agentic SOC`).
- Phase/doc title, e.g. `فاز ۱: امکان‌سنجی و تحقیق و توسعه`.
- شماره سند in the pattern **`tt_{project}_{phase}_{date}`**, e.g.
  `tt_soc_p1_14050910` (date = `YYYYMMDD` in Persian calendar).
- تاریخ and نگارش (default `1.0`).
- Which phases are being delivered and each duration, **in months**.
- Whether figures are needed, and any architecture flow the user has in mind.

## 2. Non-negotiable output rules

These are consolidated from real user feedback. The full matrix is in
[references/formatting-rules.md](references/formatting-rules.md).

1. **Phases, not proposals.** A deliverable is titled `فاز ۱: ...`, never
   `پروپوزال ۱: ...`. Applies to cover, شناسنامه, running header, TOC and file name.
2. **Durations are months.** Never weeks. A two-month phase has two Gantt months.
   Internal steps are called `گام` so they do not collide with program phases.
3. **Costs: personnel only.** The client supplies infrastructure, simulators and
   model services, so no resource/infrastructure cost table and no resource price.
   Show the personnel table, put the agreed total in the `جمع` row, and add one
   sentence: resources are provided by the client.
4. **Tables: content centered, headers centered.** No left-aligned cells.
5. **Captions: italic, gray `#595959`, smaller (10pt), centered, colon separator.**
   `جدول 5: عنوان` and `شکل 1: عنوان`. Never a dash.
6. **Table content and section numbers follow the template.** Headings use the
   template's automatic numbering (`۱`, `۱-۲`) and the TOC is a real field.
7. **Operational plan is a landscape page in the company standard layout**
   (two header rows, merged phase/no/cost, months with green bars, total row).
   See [references/formatting-rules.md](references/formatting-rules.md) §6.
8. **Company name must show spaced:** `شرکت تحلیل افزار طوبی تک`, never
   `تحلیل‌افزار طوبیتک`. This is a cross-run spacing bug; see §5.
9. **No banned characters in prose:** no em dash, no arrow glyphs, no `;`/`؛`,
   no hamza carriers `أ إ ؤ ئ`. Write `ارایه`, `تایید`, `موضوع`, `مسوول`.
10. **Deliver `.docx` + `.pdf` + editable `.drawio` sources.** Compute TOC page
    numbers from the final render.

## 3. Document anatomy (read before editing)

Full detail: [references/template-anatomy.md](references/template-anatomy.md).

Source template: `~/Templates/docx/toobatech/proposal-template.docx`
(copied from `Too–14050725–SOC-proposal–V1.3.docx`; never edit the original).

Front matter order: cover table → حق طبع و نشر → شناسنامه سند + تاریخچه نگارش →
فهرست مطالب (sdt field) → section break (`sectPr` paragraph) → body.

Three traps that break everything:

- **Cover titles are data-bound to core properties.** The two lines are content
  controls bound to `coreProperties/subject` and `coreProperties/title`. Editing
  the visible runs does nothing. Set `cp.subject = program title` and
  `cp.title = phase title` in the build, then render.
- **Preserve the `sectPr` paragraph after the TOC sdt** when clearing the body.
  Removing it merges the cover with the body section and the header/footer leak
  onto the cover.
- **Never trust an existing PDF.** Delete the PDF before `soffice --convert-to`
  and fail if it is not recreated; stale renders caused hours of false debugging.

## 4. Build

Use the shipped builder, do not hand-write XML:

```bash
cp -r ~/.agents/skills/toobatech-proposal/scripts ./build
cd build
python build.py content_phase1.py --out ./out
```

A content module exposes `META` and `build(d)`; `d` supports `h`, `p`, `bullets`,
`table`, `fig`, `ops`, `callout`, `begin_landscape`/`end_landscape`. Start from
`scripts/example_content.py`. The builder handles cover, شناسنامه, history,
TOC cloning, landscape sections and page numbering; `build.py` handles packaging,
header text, company-name spacing, render, and the TOC page-number convergence loop.

Pagination is computed by rendering and matching large-font lines by fuzzy text
similarity (never by raw text search: LibreOffice mangles Persian ligatures).
The loop rebuilds until page numbers stop changing.

## 5. Known bidi fixes

- Persian digits followed by a Latin unit inside an RTL paragraph reorder. Insert
  LRM (`\u200e`) before the number: `\u200e۴۸ vCPU، ۱۶۰ GB`.
- Hardware-spec cells (`۱۰۴ vCPU، ۴۱۶ GB، ۲۱ TB`) should be **LTR cells**
  (`bidi=0`, `rtl=0`, centered).
- Bullets: do not use a tab after `•` in RTL; use `•  ` and hanging indent.
- Company name split across runs: add a **non-breaking space** at the run
  boundary, or the space is trimmed and the words glue together again.

## 6. Figures

Use the `drawio` skill (persian-drawio) and its `scripts/export.sh`.

- Build at canvas width **820–960 px**; with 15–18 px labels this lands at
  8–9 pt when inserted at 15–15.5 cm on A4. Wider canvases shrink the text.
- Every Persian label: `fontFamily=Vazirmatn; textDirection=rtl;`.
- Run `d.check()` and open the exported PNG before inserting. Cards must not
  overlap, arrows must not cross boxes, and no label may be clipped.
- Caption below the figure, `شکل N: ...`, and a text reference ("شکل ۲") in the
  paragraph that introduces it.
- Keep the source `.drawio` next to the deliverables.

Reference architecture for an agentic SOC (phase 3) is in
[references/figures-and-bidi.md](references/figures-and-bidi.md) §3. Use it as the
canonical flow unless the user gives a new one.

## 7. Version control of this skill

`~/.agents/skills` is a git repo. Before edits: `git pull`. After edits:
add `!/toobatech-proposal/` to `.gitignore` if it is missing, then commit and push.
Never commit the `.docx` template (it stays in `~/Templates`), credentials, or build litter.

## Files

- [references/template-anatomy.md](references/template-anatomy.md) — XML/section/TOC/header mechanics and traps
- [references/formatting-rules.md](references/formatting-rules.md) — typography, tables, captions, ops table, costs, content structure
- [references/figures-and-bidi.md](references/figures-and-bidi.md) — draw.io conventions, bidi fixes, SOC reference architecture
- [references/feedback-log.md](references/feedback-log.md) — dated user feedback that produced the rules
- `scripts/toobatech_builder.py` — Doc2 builder for the template
- `scripts/build.py` — packaging, render and TOC page-number loop
- `scripts/example_content.py` — minimal content module

## Changelog

- 2026-12-01 — initial version, consolidated from the SOC proposal session:
  phase naming, month durations, personnel-only costs, centered tables, italic
  gray captions with colon, landscape operational plan, doc-number pattern,
  bidi and stale-render fixes.
