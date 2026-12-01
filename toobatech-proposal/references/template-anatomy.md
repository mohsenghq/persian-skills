# Template anatomy (ToobaTech proposal)

Source: `~/Templates/docx/toobatech/proposal-template.docx`
(copied from `Too–14050725–SOC-proposal–V1.3.docx`).
The older `toobatech-report-template.docx` is a different, three-page-front-matter
report template; do not mix them.

## 1. Page setup

- A4 portrait: `pgSz w=11906 h=16838`, margins left 1418, right 1701,
  top/bottom 1418 twips. Text width **8787** twips (~15.5 cm).
- Landscape section for the operational plan: `w=16838 h=11906 orient=landscape`.
  Text width becomes **13719** twips (~24.2 cm).
- Body font: B Nazanin, 12 pt (`sz=24`). Tables 9–10 pt (`sz=18–20`).

## 2. Body element order

```
tbl        cover (6 rows x 3 cols, merged rows 2..5)
p          حق طبع و نشر (heading)
p          copyright paragraph
p          شناسنامه سند (heading)
tbl        شناسنامه (5 rows x 2 cols)
p          تاریخچه نگارش (heading)
tbl        history (4 rows x 7 cols)
p p p      spacer paragraphs
p          فهرست مطالب
sdt        TOC field
p          section break: pPr/sectPr  <-- MUST be preserved
p...       body (removed when rebuilding)
sectPr     final body section
```

`Doc2.clear_body()` removes everything after the TOC `sdt` except the section-break
paragraph and the final `sectPr`. Removing the break paragraph makes the cover use
the body header/footer and restarts page numbering.

## 3. Cover traps

### 3.1 Titles are data-bound

The two cover lines (`راهکار پیشنهادی پروژه SOC` and `پروپوزال طراحی و پیاده‌سازی`)
live inside `w:sdt` elements with:

```xml
<w:dataBinding w:xpath="/ns1:coreProperties[1]/ns0:subject[1]" .../>
```

Editing `document.xml` runs has no visible effect; LibreOffice and Word render the
core property. In `finalize()`:

```python
cp.subject = meta['title']       # cover line 1
cp.title   = meta['subtitle']    # cover line 2
```

That is why the cover changes after a rebuild even when the XML still shows the old
words.

### 3.2 Dotted metadata cell

Cover row 4 holds five dotted fields in one cell: شماره سند, تاریخ نگارش, شماره نگارش,
کارفرما, مجری. Remove every `w:p` in the cell and add five fresh paragraphs:

```
pPr: pStyle=Normal, tabs=[right tab at 8710 leader=dot], bidi, spacing, ind 0, jc=both
runs: label + TAB + value + TAB
```

Do not try to patch the existing text: the original value and the tabs are spread
over many runs and the old number survives.

### 3.3 شناسنامه

Table whose first cell text starts with `عنوان پروژه`. Fill column 1 with:
عنوان پروژه, عنوان سند, شماره سند, کارفرما, مجری (`شرکت تحلیل افزار طوبی تک`).
Cell paragraphs must be rebuilt (`_set_cell`), not appended.

### 3.4 تاریخچه نگارش

Header row has 7 cells; detect it by `len(cells)==7 and 'نگارش' in cells[1].text`
(the header uses Arabic `رديف`, a plain `== 'ردیف'` test fails). Keep the header,
delete rows from index 2 onward, fill the single data row: version, author,
date, approvers empty, pages = total pages. Normalize hamza letters in the header
(`أ→ا`, `إ→ا`, `ؤ→و`, `ئ→ی`) because the template header contains `تأييدكنندگان`.

## 4. TOC field

The TOC lives in `w:sdt > w:sdtContent`. The first paragraph holds
`fldChar begin`, `instrText TOC \z \o "1-2" \u \h`, `fldChar separate`.
Entries follow, then a closing `fldChar end` paragraph.

Entry shape (verified in the template):

```
runs: [section number] [TAB] [title] [TAB] [page]
pPr:  pStyle TOC1/TOC2, right tab 8786 with dot leader
```

`Doc2.build_toc()` deep-copies the first entry's `pPr`, keeps the tab stops, and
writes the three text runs. It keeps the hyperlink wrapper untouched; removing the
hyperlink deletes the title and page runs (they live inside it).

Page numbers are **computed**, not left blank: `build.py` renders, finds each
heading on the page by font size and fuzzy text, and rebuilds until stable.

## 5. Sections and page numbering

- Section 1 = front matter (cover to TOC). Section 2 = body.
- Body `sectPr` carries `pgNumType start=1`, so printed body pages start at 1.
- To add a landscape page:
  1. `begin_landscape()` inserts a paragraph whose `sectPr` is a copy of the final
     body `sectPr` **with** `pgNumType` (this closes the portrait section and keeps
     start=1 only for the first body section).
  2. Add the heading, intro and table.
  3. `end_landscape()` inserts a copy with swapped `pgSz` and `orient=landscape`
     **without** `pgNumType`.
  4. Remove `pgNumType` from the final body `sectPr` as well.
  Otherwise numbering restarts at 1 after the landscape page (observed bug).

Sections after the first inherit header/footer references, so the running header
appears on the landscape page without extra work.

## 6. Running header and footer

Section 2 points to header3/header4 and footer3/footer4. They contain:

- `راهکار پیشنهادی پروژه SOC` (program title)
- `پروپوزال طراحی و پیاده‌سازی` (document title)
- `PAGE` field
- footer: `كلية حقوق مادي و معنوي اين سند متعلق به شرکت تحليلافزار طوبيتک ميباشد.`

The company name is split across runs (`تحليل` + `افزار` + `طوبي` + `تک`), so a raw
string replace fails and the words render glued. Fix by walking paragraphs and
inserting a **non-breaking space** (`\u00a0`) at the run boundary; a normal space is
trimmed at the RTL run boundary and the words stay glued.

## 7. Rendering

Always:

```bash
rm -f out.pdf
soffice --headless --convert-to pdf out.docx --outdir out/
test -f out.pdf || echo "conversion failed"
```

LibreOffice sometimes returns success while leaving the previous PDF in place.
A stale PDF once made a correct table look reversed for several rebuilds.

Verify visually with `pdftoppm -png -r 75` and inspect the cover, the TOC, the
first body page and the landscape page. Text extraction is unreliable for Persian
(ligatures and visual order), so never judge layout from `pdftotext` alone; use
`pdftohtml -xml` coordinates when a precise check is needed.
