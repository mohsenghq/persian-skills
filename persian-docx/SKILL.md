---
name: persian-docx
description: Build Persian/Farsi RTL Word (.docx) documents with python-docx, including tables, code blocks, images and correct bidi behavior. Use whenever the output is a .docx in Persian/Arabic, or when RTL text renders right-aligned instead of justified.
---

# Persian / RTL .docx

## Non-negotiable rules

1. **Paragraph direction:** every paragraph that contains Persian gets
   `<w:bidi/>` in `w:pPr`, and every Persian run gets `<w:rtl/>` in `w:rPr`.
   Both are required; `w:bidi` alone reverses punctuation placement.
2. **Alignment: use `w:jc="start"`, never `"right"`, for right-aligned RTL
   text.** In an RTL paragraph the `w:jc` values are *logical*: `start` is the
   right edge and `right` is the left edge. Setting `right` therefore puts a
   heading on the **left** in LibreOffice and in Word (verified: Word-authored
   Persian documents such as `GitLab-PaaS.docx` and `PaaS-Confluence.docx`
   store `w:jc w:val="start"` on every right-aligned heading).
   **Body text is JUSTIFY** (both edges), not right. Code blocks: LEFT (LTR).
   Captions: CENTER. The full matrix is mandatory:

   | Element | `w:jc` | Visual result |
   |---|---|---|
   | H1 / H2 / cover title | **`start`** | right, in RTL |
   | Body paragraphs, bullets | `both` (JUSTIFY) | both edges |
   | Table cells (header **and** body) | `center` | centered |
   | Code blocks (LTR paragraph) | `left` | left |
   | Figure captions | `center` | centered |

   python-docx has no `START` constant; set the attribute directly:
   `p._p.get_or_add_pPr().get_or_add_jc().set(qn('w:val'), 'start')` or assign
   `p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY` and then rewrite the value.
   A missing `w:jc` inherits the style, which is usually `left` (i.e. visual
   **left** in RTL), so never rely on the default.

3. **Font:** set `w:rFonts` for `ascii`, `hAnsi` **and `cs`**; the `cs`
   (complex-script) font is the one Persian actually uses. Tahoma,
   Vazirmatn, or Noto Sans Arabic.
4. **Never put Persian inside a code block.** Mixed-direction code
   scrambles in Word/LibreOffice. Keep code Latin-only; explain in a
   paragraph above/below.
5. **Long Latin field lists** (`_time, source, host, …`) go on their own
   LTR code line, never inline in a Persian sentence.
6. **Table cells:** center all cell contents, header and body
   (`WD_ALIGN_PARAGRAPH.CENTER` on every cell paragraph). Do not justify
   inside cells — it creates rivers — and do not right-align body cells.
   Header row shaded, white bold text.
7. **Images:** measure in cm against the A4 content width (17 cm with 2 cm
   margins). A 2.3:1 wide diagram at 16 cm makes 18 px text ~4 pt —
   unreadable. Prefer a taller layout (≤ 1.1:1) or larger fonts in the
   source diagram.
8. **Verify by rendering**, never by trusting the XML:
   `soffice --headless --convert-to pdf` → `pdftoppm -png -r 90` → open the
   PNGs and check (a) both edges justified, (b) no clipped table header,
   (c) mixed-direction lines not reordered, (d) image text legible.
9. **Headings must be real headings, not styled body text.** Every section
   title uses a built-in style (`Heading 1`, `Heading 2`, `Heading 3`),
   never a Normal paragraph that merely looks big and bold. A look-alike
   heading breaks the Navigation pane, the outline level, the accessibility
   tree, and any table of contents. Keep the visual identity with direct
   formatting on top of the style (font, size, colour, bottom border). The
   style carries `outlineLvl`, so never fake it with bold + font size.
   Apply `<w:bidi/>` and `w:jc="start"` to the heading paragraph, and the
   `w:cs` font to its runs, exactly as for body text. The cover title and a
   "فهرست مطالب" title are the exception: keep them Normal (or `Title`)
   so they do not appear as TOC entries.
10. **The table of contents is a field, never a hand-written list.**
    Insert a real `TOC` field (`TOC \o "1-3" \h \z \u`) and set
    `<w:updateFields w:val="true"/>` in `settings.xml` so Word refreshes it
    on open. A static list of chapter names goes stale after the first edit.
    Ship it with the cached result filled in (entry text, tab, page number)
    so it is readable even before the first refresh, but the field, not the
    text, is the source of truth. Never type page numbers by hand.

    ```python
    def fld(par, kind, instr=None):
        r = par.add_run()
        if kind == 'instr':
            el = OxmlElement('w:instrText'); el.set(qn('xml:space'), 'preserve')
            el.text = instr
        else:
            el = OxmlElement('w:fldChar'); el.set(qn('w:fldCharType'), kind)
        r._r.append(el)

    first = doc.add_paragraph(style='TOC 1')
    fld(first, 'begin'); fld(first, 'instr', r' TOC \o "1-2" \h \z \u ')
    fld(first, 'separate')
    first.add_run('۱. خلاصهٔ اجرایی' + '\t' + '3')

    last = doc.add_paragraph(style='TOC 1')
    last.add_run('۲. وضعیت نسخه' + '\t' + '7')
    fld(last, 'end')

    settings = doc.settings.element
    settings.append(OxmlElement('w:updateFields'))   # with w:val="true"
    ```

    Each entry is its own paragraph (`TOC 1`, `TOC 2`, …), right-to-left with
    `<w:bidi/>`, a dot-leader tab stop at the content width, and a page
    number taken from the rendered PDF, not guessed. `TOC 1`/`TOC 2` are
    built-in styles; if a template lacks them, base them on Normal with the
    right indent and tab, and keep the outline level from the Heading style.

## Minimal helper (python-docx)

```python
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

def rtl_par(p):
    p._p.get_or_add_pPr().append(OxmlElement('w:bidi'))

def rtl_run(run, font='Tahoma'):
    rPr = run._r.get_or_add_rPr()
    rtl = OxmlElement('w:rtl'); rtl.set(qn('w:val'), '1'); rPr.append(rtl)
    rFonts = rPr.find(qn('w:rFonts')) or OxmlElement('w:rFonts')
    for attr in ('w:ascii', 'w:hAnsi', 'w:cs'):
        rFonts.set(qn(attr), font)
    rPr.append(rFonts)

# body paragraph
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY   # <- the rule people miss
rtl_par(p)
r = p.add_run(text); rtl_run(r)

# heading
h = doc.add_paragraph(style='Heading 1')       # real style, never a look-alike
# headings: start in RTL, "right" would put them on the left
h.alignment = WD_ALIGN_PARAGRAPH.RIGHT
h._p.get_or_add_pPr().get_or_add_jc().set(qn('w:val'), 'start')
rtl_par(h)

# table cell (header and body)
cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
```

## Check list before delivery

- [ ] Cover title and all headings visually right (`w:jc="start"`, never `right`); body justified
- [ ] Every table cell (header and body) centered
- [ ] Persian runs have `w:rtl`, paragraphs have `w:bidi`
- [ ] `w:cs` font set (otherwise Word falls back to Times New Roman)
- [ ] No Persian text inside `<pre>`-style blocks
- [ ] Tables fit the page; no header clipped
- [ ] Every figure inspected at 100 % in the rendered PDF
- [ ] Every section title uses a built-in `Heading N` style, not bold body text
- [ ] The table of contents is a `TOC` field with `updateFields`, not a typed list
- [ ] Page count and section order checked in the PDF, not the .docx
