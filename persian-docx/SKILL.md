---
name: persian-docx
description: Build Persian/Farsi RTL Word (.docx) documents with python-docx, including tables, code blocks, images and correct bidi behavior. Use whenever the output is a .docx in Persian/Arabic, or when RTL text renders right-aligned instead of justified.
---

# Persian / RTL .docx

## Non-negotiable rules

1. **Paragraph direction:** every paragraph that contains Persian gets
   `<w:bidi/>` in `w:pPr`, and every Persian run gets `<w:rtl/>` in `w:rPr`.
   Both are required; `w:bidi` alone reverses punctuation placement.
2. **Alignment:** body text is **JUSTIFY** (both edges), not RIGHT.
   Right alignment is what makes a correct RTL document still look
   "stuck to the right". **Headings (H1/H2, cover title) are RIGHT.**
   Code blocks: LEFT (LTR). Captions: CENTER.
   The full matrix is mandatory:

   | Element | Alignment |
   |---|---|
   | H1 / H2 / cover title | **RIGHT** |
   | Body paragraphs, bullets | JUSTIFY |
   | Table cells (header **and** body) | **CENTER** |
   | Code blocks | LEFT |
   | Figure captions | CENTER |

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
h = doc.add_paragraph(style='Heading 1')
h.alignment = WD_ALIGN_PARAGRAPH.RIGHT     # headings are right, never justified
rtl_par(h)

# table cell (header and body)
cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
```

## Check list before delivery

- [ ] Cover title and all headings right-aligned; body justified
- [ ] Every table cell (header and body) centered
- [ ] Persian runs have `w:rtl`, paragraphs have `w:bidi`
- [ ] `w:cs` font set (otherwise Word falls back to Times New Roman)
- [ ] No Persian text inside `<pre>`-style blocks
- [ ] Tables fit the page; no header clipped
- [ ] Every figure inspected at 100 % in the rendered PDF
- [ ] Page count and section order checked in the PDF, not the .docx
