# Persian / Farsi and mixed-direction text in draw.io

Everything here was verified by rendering `.drawio` to PNG with draw.io desktop **32.6.1** and reading the
exported image. Where behaviour is surprising, that is because it actually is.

## 1. The one mandatory style: `textDirection=rtl`

Persian labels MUST have **both**:

```
fontFamily=Vazirmatn;textDirection=rtl;
```

Why: with no `textDirection`, draw.io runs the line **LTR**, so the *order of the Persian words reverses*.
Same three words, right direction vs wrong direction (verified screenshots):

| Style | Result for `اتصال به GitLab برقرار است` |
|---|---|
| `align=center;` (no direction) | broken: reads “برقرار است GitLab اتصال به” |
| `align=center;textDirection=rtl;` | correct: “اتصال به GitLab برقرار است” |

`textDirection=rtl` is **not** an alignment setting, it is bidi base direction. Without it nothing else can save the label.

## 2. In RTL, `align` is logical (mirrored), the big trap

Measured on export:

| Style | Visual result |
|---|---|
| `textDirection=rtl;align=center;` | centred (normal) |
| `textDirection=rtl;align=left;` | text hugs the **right** edge: this is "flush right" |
| `textDirection=rtl;align=right;` | text hugs the **left** edge |
| `align=right;` (no direction) | hugs the right edge, but word order is broken |

So for right-aligned Persian (the natural default for prose, lists and tables): `textDirection=rtl;align=left;`.

## 3. Mixed content, leave it to the browser engine

Once `textDirection=rtl` + `html=1` are set, these all order correctly with no special markup:

- Latin product names: `اتصال به GitLab برقرار است`
- Parenthesised Latin/tech terms: `دیتابیس (MySQL) آماده است`
- Numbers and dates: `۱۴۰۳/۰۸/۱۱`, `2026-11-02`, `5Gi`, ports, URLs
- Multi-line via `&#10;`, each line keeps correct direction

Rules of thumb that keep it correct:

- Do **not** manually reverse text, add `&#x200F;` marks, or split a Persian sentence into several cells.
- Keep a technical identifier (`db-baas`, `paas-databases`, `mariadb-galera-svc`) in **its own line** or its own
  cell rather than mid-sentence when precision matters, bidi puts a trailing dot/colon on the wrong side otherwise.
- `whiteSpace=wrap;html=1;` with a sane width is required; `html=1` also gives correct Persian shaping (ligatures).

## 4. Font

`Vazirmatn` is installed system-wide (weights Thin to Black) and is the project's Persian font:

```
fontFamily=Vazirmatn;
```

- Vector-SVG export with `--embed-svg-fonts` embeds the font, so the SVG renders on machines without it.
- PNG export rasterises with the local font, that is why the export must happen on this host.
- If a diagram must open elsewhere in the draw.io editor, add a fallback note in the file's description; draw.io
  has no per-cell font fallback list, so `Vazirmatn` (or a system font available there) must be chosen deliberately.
- Number style: the installed family is the Latin-digit default. For Persian digits (۱۲۳) either type them
  directly in the label or use the `Vazirmatn FD` variants (not installed locally).

## 5. Minimum style block to copy

Persian box:

```
rounded=1;whiteSpace=wrap;html=1;fontFamily=Vazirmatn;fontSize=18;textDirection=rtl;align=center;fillColor=#dae8fc;strokeColor=#6c8ebf;
```

Persian free label / note (flush right):

```
text;html=1;fontFamily=Vazirmatn;fontSize=14;textDirection=rtl;align=left;verticalAlign=top;whiteSpace=wrap;
```

Swimlane title in Persian:

```
swimlane;startSize=30;html=1;fontFamily=Vazirmatn;fontSize=16;fontStyle=1;textDirection=rtl;align=left;fillColor=#f5f5f5;strokeColor=#666666;
```

## 6. Sizing (avoid clipped Persian)

- Persian with Vazirmatn at 18px: budget **~9-10px per character** average; a 40-character sentence needs ~380-400px,
  so give boxes 20% more width than the character count suggests.
- Line height is generous in Vazirmatn; with two lines of 18px use height ≥ 70px.
- After building, **always** look at the PNG: overflow is the #1 Persian defect, and it is invisible in the XML.

## 7. Checklist (Persian)

- [ ] every text cell: `fontFamily=Vazirmatn` **and** `textDirection=rtl`
- [ ] no shape produced by a helper (box, chip, pill, note, swimlane) is missing it:
      `grep -o 'fontFamily=[^";]*;' f.drawio | wc -l` must equal
      `grep -o 'textDirection=rtl' f.drawio | wc -l` for the label shapes. A chip or pill
      built without `textDirection` looks fine for pure Persian but **scrambles as soon as
      the label starts with a Latin token** (`Kernelهای اجرایی ...`, `FP8 ...`), because the
      first strong character decides the base direction (user report 2026-12-06).
- [ ] flush-right labels use `align=left` (logical), not `align=right`
- [ ] no manual reversal / RLM marks / split sentences
- [ ] boxes wide enough, `whiteSpace=wrap`, height fits the line count
- [ ] PNG exported and read: joined letters, correct order, no clipping, no overlap
- [ ] `draw-mcp-validate --mode strict` passes (ignore its `Noto Sans JP` wording)
