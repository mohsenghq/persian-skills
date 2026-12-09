# UI patterns for product-grade diagrams

A diagram that opens is not a diagram that looks designed. This file is the
pattern library for the modern theme: the shapes, spacing and composition rules
that make an architecture figure read like a product screenshot instead of a
box-and-arrow draft.

Use it together with [aesthetics.md](aesthetics.md) (classic palette and layout
rules), [icons.md](icons.md) (the icon system) and `scripts/diagram.py` (the
helpers that implement every pattern below).

## 1. Which theme

| Theme | Use for | Palette entries |
|-------|---------|-----------------|
| `classic` | existing documents, exam figures, anything already in the company template | 8 pastel roles, 2-tuples `(fill, stroke)` |
| `modern` | product figures, proposals, architecture posters, anything new that a customer will look at | 20 roles, 4-tuples `(fill, stroke, text, subtext)` |

```python
d = Diagram("name", 1000, 620, theme="modern")
```

The modern theme paints a page background (`#f8fafc`) and puts white cards on
it. That single decision creates depth without a single shadow. Do not mix the
two themes in one file.

## 2. Tokens

Nothing in a figure uses an ad-hoc hex value. Pick a role.

| Token | Value | Use |
|-------|-------|-----|
| `canvas` | `#f8fafc` | page background |
| `surface` | `#ffffff` | card, panel, table |
| `border` | `#e2e8f0` | 1px hairline, dividers |
| `ink` | `#0f172a` | primary text |
| `muted` | `#64748b` | secondary text |
| `subtle` | `#94a3b8` | captions, meta |
| `accent` | `#4f46e5` | the only icon ink, links, active state |
| `accentSoft` | `#eef2ff` | active nav pill, icon tile |
| semantic | `success`, `warning`, `danger`, `info`, `violet` | status and category, never decoration |

Palette roles come in four values: fill, stroke, text, subtext. Read them with
`d._pair(kind)` and `d._inks(kind)`, or just pass `kind=` to a helper.

Spacing is 4, 8, 12, 16, 20, 24, 32, 40, 48. Radii are 6, 10, 14, 20. Strokes
are 1, 1.5, 2. A figure that uses 12, 13, 15 and 17 starts to look hand-made.

## 3. The card is the unit

Every modern figure is a composition of cards. The anatomy is fixed:

```
+------------------------------------------+
|  [tile]   title                 [badge]  |
|           description                    |
|           row  row  row                  |
|  --------------------------------------  |
|  meta                            value   |
+------------------------------------------+
```

```python
d.card("auth", 620, 180, 320, 240, "احراز هویت",
       desc="ورود یکپارچه و نشست امن",
       icon="lock", accent="accent",
       items=[("OIDC", "key"), ("MFA", "shieldcheck"), ("SSO", "users")],
       badge="فعال", badge_kind="success", meta="۰۱")
```

Rules that the gate enforces:

- width >= 160px, otherwise the title and rows cannot breathe
- the title, description and rows must fit inside the card (the gate estimates
  line counts and refuses an overflow)
- the icon tile is 44px, the icon inside is 28px, both at the logical start
- the footer divider appears only when there is a badge or meta, so the footer
  reads as a deliberate strip
- one card = one idea. A card with two unrelated titles is two cards.

## 4. Print first

Most of these figures end up in a Word document at 15.5cm wide.

| Canvas | Printed scale | Body text | Card title | Figure title |
|--------|---------------|-----------|------------|--------------|
| 1000px | 15.5cm | 15 to 17px | 18 to 20px | 24 to 28px |
| 1200px | 15.5cm | 18 to 20px | 22 to 24px | 28 to 34px |
| 2000px | screen only | 14 to 16px | 18 to 22px | 36 to 44px |

Never design a 2000px poster and shrink it into a 15.5cm slot. Text below 14px
at 1000px is unreadable in print. When a figure has more content than fits,
split it into two figures or cut words, not font size.

## 5. Product surfaces

### Browser window

```python
cx, cy, cw, ch = d.browser_frame(940, 246, 980, 370, url="app.acme.dev")
ax, ay, aw, ah = d.app_shell(cx, cy, cw, ch, title="Acme", sidebar=170,
    nav=[("داشبورد", "dashboard"), ("مشتریان", "users")], active="داشبورد")
```

`browser_frame` draws the chrome and returns the content rectangle.
`app_shell` draws the sidebar and topbar and returns the inner content
rectangle. In RTL the sidebar sits on the right and the topbar search sits at
the content's right edge. Never place a KPI or a table by guessing the offset:
use the returned rectangle.

### Phone

```python
sx, sy, sw, sh = d.phone_frame(690, 246, 220, 370)
```

The status bar, dynamic island, home indicator and frame are already drawn. Use
the returned screen rectangle for content. A phone screenshot needs one clear
focal card, two or three list rows, and a bottom tab bar. More than that turns
into noise at 220px wide.

### Terminal

```python
d.terminal_card(80, 246, 580, 370, title="zsh / acme",
                lines=[("$ pnpm dev", "#e2e8f0"), ("ready in 1.2s", "#a7f3d0")])
```

Terminal text is left-aligned Latin, never RTL, and always monospace. Keep the
lines plausible: a command, a version, a ready line, a request, one warning.
Fake logs with invented timings are worse than three honest lines.

## 6. Dashboard composition

The composition that reads as a real product, in order:

1. a topbar with search at the logical start and avatar at the logical end
2. one row of three KPI cards, the first metric at the logical start
3. a primary chart and a secondary table, chart at the logical start
4. at most one accent action per screen

RTL matters inside each component, not only at the page level:

- KPI cards: first metric on the right, delta badge on the left of its label
- tables: first column on the right, status pill right-aligned in its column
- bar charts: time flows right to left, the newest bar is the highlighted one on
  the left
- progress: the fill starts at the right edge
- search: the magnifier sits at the right, the placeholder is right-aligned
- toggle: keep the physical left-to-right motion, users read it as a switch

The builder already mirrors `table_card`, `bar_chart`, `progress`, `list_row`
and `app_shell`. If you write a custom component, mirror it too.

## 7. Data components

| Helper | Content | Note |
|--------|---------|------|
| `kpi_card` | label, value, delta, optional sparkline | value is LTR digits, right-aligned in RTL |
| `bar_chart` | up to 8 values plus short labels | labels are 2 to 4 characters, never dates |
| `table_card` | 2 to 4 rows, 3 columns | two rows is a preview, not a table |
| `progress` | one label and a percentage | use for a single state, not for comparison |
| `stepper` | 3 to 6 steps | numbers only, labels under the dots |
| `legend` | 2 to 5 roles | put it at the bottom, never in the title area |
| `list_row` | icon, title, sub-line, value | the product list row, with a hairline divider |

Charts in a diagram are illustration, not analysis. Six bars and two table rows
are enough to say "this is a dashboard". Twenty bars say nothing and cost 80px.

## 8. Architecture patterns

### Layer bands

The workhorse for platform and product architecture. One band per layer, the
layer label at the logical start, the capabilities as chips to the left.

```python
for i, (title, kind, icon, items) in enumerate(LAYERS):
    y = 140 + i * 96
    d.box(f"L{i}", 780, y, 190, 84, title, kind=kind, icon=icon, icon_size=28, fs=17)
    x = 760
    for j, item in enumerate(items):
        w = 150
        d.chip(f"c{i}_{j}", x - w, y + 16, w, 52, item, fs=15)
        x -= w + 10
```

Rules: identical band heights, 12 to 16px between bands, one arrow between
adjacent labels (not between every chip), and a max of five chips per band. If a
band needs six chips, the figure needs a second column, not smaller text.

### Cross-cutting spine

Governance, security or observability that applies to every layer is a vertical
card at the trailing edge, with hairline connectors to each band. It is never a
sixth layer in the same stack.

### Flow and pipeline

A leftward (RTL) row of cards with a 2px line and a small solid arrowhead. Gap
>= 16px, `clear=2` for micro edges, and the label above the line, never on it.
If the row has more than six steps, use two rows with a return bend, not 12
cards in 1000px.

### Roadmap

A horizontal rail with numbered milestones, phase cards below, and diamond
markers at decision points. Duration is a badge inside the card ("ماه ۱ تا ۲"),
not a second title. The closing sentence goes in a full-width band at the
bottom with the strongest contrast in the figure.

## 9. Icons

- one ink (`d.tokens["icon"]`) for the whole figure
- two sizes only: 28 inside card tiles, 16 inline in rows and chips
- an icon must add meaning. A database icon on "Postgres" is meaning, a star on
  "Phase 1" is decoration.
- never put an icon and a text label in the same 16px of space. The builder's
  `list_row`, `card` and `chip` already reserve the gutter.
- `shape=image` with a data URI exports blank. Icons are composed from native
  primitives, see `scripts/icons.py`.

## 10. Anti-patterns

| Symptom | Fix |
|---------|-----|
| every box a different pastel | pick one surface, one accent, semantic tints only |
| five font sizes between 13 and 21 | use the 14 / 16 / 20 / 24 scale |
| arrows touching labels | label above the line with 6px clearance, or a badge on the target |
| a card with 7 rows | split into two cards or cut to 3 rows |
| centred Persian paragraphs | right-align, `textDirection=rtl`, logical `align` |
| a 2000px poster in a 15.5cm slot | design at 1000px, or split the figure |
| gradients and shadows | none. Depth comes from surface, border and spacing |
| an icon on every single chip | icons on the card and the layer, not on every word |

## 11. Minimal recipe

```python
import sys, os
sys.path.insert(0, os.path.expanduser("~/.agents/skills/persian-drawio/scripts"))
from diagram import Diagram

d = Diagram("figure", 1000, 560, theme="modern")
d.text("eyebrow", 28, 24, 944, 20, "۰۱ / معماری", fs=14, color=d.tokens["accent"], bold=True)

for i, (title, icon, kind) in enumerate(LAYERS):
    d.card(f"c{i}", 28 + i * 240, 80, 220, 200, title, icon=icon, kind="surface",
           accent=kind, items=[("مورد اول", "check"), ("مورد دوم", "bolt")])

d.callout("note", 28, 320, 944, 72, "نکته", "متن توضیح", kind="accent", icon="info")
print(d.check())
d.save("figure.drawio")
```

Then export at 2x, validate, and actually look at the PNG. The gate catches
overlaps; it cannot catch ugly.
