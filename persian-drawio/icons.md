# Icons: the single biggest lever on perceived quality

A diagram with clean geometry but no icons reads as "a draft". The same diagram with a row of
uniform monochrome line icons reads as "designed". This file defines the icon system so every
output gets that effect mechanically.

## 1. The rules

1. **One style.** Stroke-only line icons (fill=none), uniform stroke weight. Never mix filled
   glyphs, emoji, logos and line icons in one diagram.
2. **Two sizes maximum.** Modern theme: 28px inside card tiles, 16px inline in rows and chips.
   Classic theme: 32-36px on nodes, 22-26px inline. The gate in `scripts/diagram.py` fails on a
   third size.
3. **One color.** All icons in one diagram share one ink. Modern theme: indigo `#4f46e5`
   (`d.tokens["icon"]`), classic: `#1f3a5f`. Never tint an icon to match its box. Two inks are
   tolerated only for muted chrome (status bar, inactive tab), never for semantic meaning.
4. **Placement:** centered horizontally, top of the shape, label below (draw.io: `verticalAlign=bottom`
   on the node plus a separate icon cell). Same position on every node. In the modern helpers the
   tile, gutter and label width are already reserved by `card`, `chip` and `list_row`.
5. **Semantic, not decorative.** An icon must mean something (see the mapping table). No icon is
   better than a random icon. Annotations, chips and text cells never carry icons.

## 2. Why native primitives, not SVG images

`shape=image` with a `data:image/svg+xml;base64,...` URI **exports blank or broken in the headless
PNG pipeline** (verified on draw.io 31.x: the editor may show it, the export does not). So the
icon set in [scripts/icons.py](scripts/icons.py) is composed of native draw.io primitives
(ellipse, line, rect, triangle, trapezoid, parallelogram, cylinder, cloud). These render
identically in draw.io desktop, web, PNG, SVG and PDF export, always.

Second trap: an icon's `line` primitives are **edge cells**. If they are emitted together with
the connector edges, the node's opaque fill paints over them and the icon renders "half drawn"
(missing handle, missing spokes). `diagram.py` routes icon strokes to a late bucket that paints
after the vertices. Same rule for chip micro-arrows (`edge(..., late=True)`).

## 3. Usage

```python
d.icon("ic_db", "db", x + 35, y + 14, 30)          # standalone
d.box("gw", x, y, 260, 150, "Gateway", kind="auto", icon="db")   # icon + label, composed
```

## 4. The library

All icons live in a 24x24 box and scale to any size. `scripts/icons.py` holds 128 icons in four
groups. `icons.names()` prints the live list and `icons.MEANING` documents the semantic ones.

**Status and security:** `check`, `checkcircle`, `xcircle`, `alert`, `alertcircle`, `info`,
`siren`, `bug`, `shield`, `shieldcheck`, `fingerprint`, `lock`, `key`, `eye`, `scale`

**People and communication:** `user`, `users`, `robot`, `worker`, `heart`, `mail`, `message`,
`mic`, `bell`, `notifications`, `camera`, `video`, `volume`

**Data and documents:** `db`, `database`, `file`, `folder`, `copy`, `package`, `table`, `list`,
`layers`, `grid`, `bookmark`, `tag`, `image`, `printer`

**Compute and infrastructure:** `cpu`, `server`, `container`, `kubernetes`, `cloud`,
`cloud-service`, `network`, `globe`, `api`, `webhook`, `webhook-endpoint`, `microservice`,
`devops`, `terminal`, `monitor`, `desktop`, `laptop`, `tablet`, `smartphone`, `mobile`, `tv`,
`battery`, `wifi`, `plug`, `gauge`

**Product and UI:** `browser`, `dashboard`, `window`, `sidebar`, `menu`, `settings`, `gear`,
`sliders`, `search`, `filter`, `calendar`, `clock`, `creditcard`, `cart`, `chart`, `linechart`,
`pie`, `activity`, `target`

**Code and work:** `code`, `braces`, `function`, `gitbranch`, `gitmerge`, `split`, `merge`,
`workflow`, `route`, `queue`, `cron`, `refresh`, `download`, `upload`, `external`, `save`,
`trash`, `pencil`, `plus`, `minus`, `close`, `play`, `pause`, `flask`, `compass`, `rocket`,
`sparkles`, `scale`

Quick picks for the common figures:

| Need | Icon |
|------|------|
| client / storefront | `browser` |
| mobile / PWA | `smartphone` |
| service / API | `server` |
| orchestration | `kubernetes` |
| model / compute | `cpu` or `sparkles` |
| data store | `db` |
| cache / event | `bolt` |
| security / compliance | `shieldcheck` |
| governance | `lock` or `scale` |
| billing | `creditcard` |
| pipeline | `workflow` or `route` |
| analytics | `chart` or `activity` |

## 5. Authoring a new icon

Add an entry to `ICONS` in [scripts/icons.py](scripts/icons.py) using the primitive DSL (24x24 box):

```python
"myicon": [("ellipse", 12, 12, 8, 8), # cx, cy, rx, ry (stroke only)
           ("dot", 12, 12, 1.5), # filled dot
           ("line", 12, 4, 12, 20), # straight stroke
           ("rect", 3, 3, 8, 8, 1), # x, y, w, h, corner radius
           ("tri", 3, 3, 18, 18, "north"), # or "south", "east", "west"
           ("trap", 3, 3, 18, 12, "down"), # or "up" (narrow top)
           ("para", 3, 3, 18, 8), # parallelogram band
           ("cyl", 3, 4, 18, 16), # database cylinder
           ("cloud", 3, 6, 18, 12), # cloud
           ("hex", 3, 3, 18, 18), # hexagon
           ("rhomb", 3, 3, 18, 18), # rhombus
           ("doc", 4, 2, 16, 20), # document with a wavy bottom
           ("cube", 3, 4, 18, 16)], # isometric cube, use sparingly
```

Avoid `shape=star` and `shape=arc`: on draw.io 32.x headless export they render as plain
rectangles (verified on 32.7.4). Everything in the DSL above renders correctly.

Design constraints: 3-10 primitives, stroke-only, fits the 24x24 box with 2px margin, still
readable at 22px. Render the diagram and zoom in on the icon before shipping.

## 6. Anti-patterns

- Emoji anywhere (colored, platform-dependent, breaks the one-color rule)
- Font-awesome/Material glyph fonts as labels (missing on the export machine)
- `shape=image` data URIs (blank in headless export)
- A different icon style per row ("just this one filled icon")
- Icons smaller than 16px (they become noise) or larger than 40px (they compete with labels)
- An icon on every text cell and annotation
