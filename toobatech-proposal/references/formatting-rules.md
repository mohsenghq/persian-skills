# Formatting rules (company proposal)

Rules are ordered by how often they were corrected. When a new feedback arrives,
edit the rule in place and record it in `feedback-log.md`.

## 1. Names and metadata

- Deliverable title: **`فاز N: <title>`**. Never `پروپوزال N` in cover, شناسنامه,
  running header, TOC or file name. Internal steps inside a phase are `گام`.
- Document number: **`tt_{project}_{phase}_{date}`**, e.g. `tt_soc_p1_14050910`
  (date `YYYYMMDD`, Persian calendar).
- Cover line 1 = program title (e.g. `سامانه Agentic SOC`); cover line 2 = phase title.
- شناسنامه `عنوان پروژه` = program title; `عنوان سند` = phase title.
- Client default: `شرکت ارتباطات سیار همراه اول`. Executor: `شرکت تحلیل افزار طوبی تک`.
- Company name must render spaced: `شرکت تحلیل افزار طوبی تک`. The template stores it
  split across runs; see `template-anatomy.md` §6.

## 2. Durations

- **Months only.** Never a week column, never "چهار هفته".
- A 2-month phase has `ماه ۱` and `ماه ۲`; an 8-month phase has `ماه ۱` … `ماه ۸`.
- Text says e.g. "این فاز در دو ماه و چهار گام اجرا می‌شود".
- Month numbering starts at contract start and is stated once under the table.

## 3. Typography

| Element | Setting |
|---|---|
| Body | B Nazanin 12 pt (`sz=24`), justified, line 276–312 |
| H1 | template Heading1 (14 pt bold), automatic number `۱` |
| H2 | template Heading2 (12 pt bold), automatic number `۱-۲` |
| H3 | template Heading3 (11 pt bold) |
| Table header | bold, centered, fill `F2F2F2` (general) or `E8E8E8` (ops plan) |
| Table body | **centered**, 9–10 pt |
| Caption | **italic, gray `#595959`, 10 pt, centered, colon** |
| Footer | legal line, 8 pt gray, template text |

Captions:

```
جدول 5: عنوان جدول        شکل 1: عنوان شکل
```

No dash, no bold, no navy color. Caption sits **above** a table and **below** a figure.
Reference every figure and important table in the body text ("شکل ۲", "جدول ۴").

## 4. Tables

The builder `table()` produces:

- full grid (all four sides, 0.5 pt black) — this template style, not the borderless
  report style;
- width sum 8710 twips portrait (builder uses the template value);
- header row repeats on page breaks (`tblHeader`), rows cannot split (`cantSplit`);
- all rows except the last get `keepNext`, so a table moves as a block instead of
  breaking after its header;
- body cells right/center per rule: **center**;
- optional LTR columns for hardware specs (`ltr_cols`), so `۱۰۴ vCPU، ۴۱۶ GB` reads
  correctly.

Choose widths that sum to the section text width. Do not leave empty filler columns.
For dense 6-column tables use `size=16–17`; four-column tables `size=18`.

## 5. Costs

- **Personnel only.** No infrastructure, server, simulator, storage or model-API
  cost table or amount. The client provides resources.
- Add one sentence: "منابع محاسباتی و سرویس مدل‌های زبانی توسط کارفرما تامین می‌شود و
  در این برآورد لحاظ نشده است."
- Keep the per-role table with empty numeric cells; put the agreed lump sum in the
  `جمع` row. Example totals used: 800 (phase 1), 950 (phase 2), blank when not given.
- Column headers: `نقش | تعداد | نفر-ماه | نرخ واحد (میلیون تومان) | هزینه کل (میلیون تومان)`.
- A "زیرساخت" section may describe required specs (no prices) if useful; it is not a
  cost section.

## 6. Operational plan / WBS (landscape, company standard)

One landscape page per document, holding the section heading, a one-line intro and
the table. Layout copied from the company's `برنامه عملیاتی` sample:

- **Two header rows.**
  - Row 1: `ردیف | عنوان فاز | اقدام | هزینه (م.ر) | زمان (ماه) | نتیجه` (vertical
    merge restart) + `ماه` spanning all month columns.
  - Row 2: the six cells vertically merged (continue) + `ماه ۱ … ماه N`.
- **Body:** one row per action.
  - `ردیف`, `عنوان فاز`, `هزینه` merge vertically across that phase's actions.
  - `اقدام`, `زمان (ماه)`, `نتیجه` per action.
  - Month cells shaded dark green **`#3A7C22`** over the action's span.
- **Total row:** `مجموع` (spans ردیف+عنوان), blank cost, total months, blank result.
- Header fill `#E8E8E8`; all cell content centered; font 6.5–8 pt; row height
  ≤ 330 twips so an 8-phase table fits one page.
- Keep the whole table together; it must not split across pages.
- Months are plain numbers in the header, not `ماه ۱` (matches the company sample).

## 7. Content structure that has worked

1. خلاصه اجرایی / مدیریتی (with 1 key-indicator table)
2. ضرورت و مساله
3. اهداف و دامنه (in/out-of-scope table)
4. پرسش‌های پژوهشی یا مقایسه با راهکارهای مرجع
5. معماری مرجع (figure + layer subsections + agent table)
6. سناریوهای عملیاتی (threat table + 2–4 worked scenarios)
7. زنجیره ادله و انطباق
8. امنیت و حاکمیت داده
9. یکپارچه‌سازی و استقرار (topology figure)
10. دامنه پایلوت و معیارهای پذیرش
11. فازبندی و زمان‌بندی → landscape operational plan
12. سازمان اجرا و نقش‌ها (blank names/counts)
13. برآورد هزینه پرسنلی (total only)
14. ریسک‌ها و راهکار کاهش
15. مدیریت تغییر، کیفیت و تحویل
16. نتیجه‌گیری و گیت

Keep paragraphs short, headings short and meaningful, English terms where Persian
equivalents are poor (RAN, IMSI Catcher, SIM Swap, Triage, Threat Hunting, RPM, TPM, TRL).

## 8. Language

- No em dash, no arrow glyphs, no `;` or `؛`.
- No hamza carriers `أ إ ؤ ئ`: write `ارایه`, `تایید`, `موضوع`, `مسوول`, `مساله`.
- Numbers in prose: Persian digits. Figure/table numbers: Latin digits.
- Do not put the theme in the caption with a dash; use a colon.

## 9. Deliverables

- `<فاز> - <title>.docx` and `.pdf` in the output folder.
- `شکل‌ها/` with every `.drawio` source.
- Confirm: cover, شناسنامه, TOC page numbers, page numbering after landscape,
  no broken table, every figure referenced.
- Remind the user: after editing, select all and press `F9` in Word to refresh the TOC.
