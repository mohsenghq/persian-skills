# Icons: the single biggest lever on perceived quality

A diagram with clean geometry but no icons reads as "a draft". The same diagram with a row of
uniform monochrome line icons reads as "designed". This file defines the icon system so every
output gets that effect mechanically.

## 1. The rules

1. **One style.** Stroke-only line icons (fill=none), uniform stroke weight. Never mix filled
   glyphs, emoji, logos and line icons in one diagram.
2. **One size per level.** Node icons 32-36px (34 default), inline/row icons 22-26px (24 default).
   Two sizes maximum per diagram, enforced by the gate in `scripts/diagram.py`.
3. **One color.** All icons in one diagram share one dark ink (default `#1f3a5f`), independent of
   the node's fill color. Never tint an icon to match its box.
4. **Placement:** centered horizontally, top of the shape, label below (draw.io: `verticalAlign=bottom`
   on the node plus a separate icon cell). Same position on every node.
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

All icons live in a 24x24 box and scale to any size. `scripts/icons.py` holds the geometry.

| name | meaning | primitives |
|---|---|---|
| `db` | data store, gateway writing state | cylinder |
| `search` | detection, investigation, query | circle + handle |
| `filter` | triage, gate, decision point | funnel + stem |
| `file` | case file, document, record | page + fold + lines |
| `gear` | orchestrator, engine, processing | 2 circles + 8 spokes |
| `scale` | verdict, policy, evaluation | beam + pans |
| `user` | human actor, approval | head + torso |
| `shield` | security, protection | rect + point |
| `bug` | incident, defect, threat | body + legs |
| `target` | hunt, proactive scan | rings + dot |
| `globe` | threat intel, external feed | sphere lines |
| `eye` | forensics, observation, monitoring | lens + pupil |
| `network` | root cause, topology, graph | 3 nodes + hub |
| `clock` | schedule, SLA, time window | face + hands |
| `alert` | warning, risk | triangle + mark |
| `check` | success, validated | circle + tick |
| `xcircle` | rejected, blocked | circle + cross |
| `key` | secret, credential, access | ring + teeth |
| `cloud` | cloud, external service | cloud |
| `terminal` | CLI, agent runtime | frame + prompt |
| `chart` | metrics, analytics | bars |
| `layers` | stack, tiers | 3 bands |
| `cpu` | compute, model, inference | chip + pins |
| `lock` | policy, constraint | body + shackle |
| `mail` | notification, report | envelope |
| `robot` | agent, bot, automation | head + antenna |
| `gauge` | progress, health | dial + needle |

## 5. Authoring a new icon

Add an entry to `ICONS` in [scripts/icons.py](scripts/icons.py) using the primitive DSL (24x24 box):

```python
"myicon": [("ellipse", 12, 12, 8, 8), # cx, cy, rx, ry (stroke only)
           ("dot", 12, 12, 1.5), # filled dot
           ("line", 12, 4, 12, 20), # straight stroke
           ("rect", 3, 3, 8, 8, 1), # x, y, w, h, corner radius
           ("tri", 3, 3, 18, 18, "north"), # or "south"
           ("trap", 3, 3, 18, 12, "down"), # or "up" (narrow top)
           ("para", 3, 3, 18, 8), # parallelogram band
           ("cyl", 3, 4, 18, 16), # database cylinder
           ("cloud", 3, 6, 18, 12)], # cloud
```

Design constraints: 3-10 primitives, stroke-only, fits the 24x24 box with 2px margin, still
readable at 22px. Render the diagram and zoom in on the icon before shipping.

## 6. Anti-patterns

- Emoji anywhere (colored, platform-dependent, breaks the one-color rule)
- Font-awesome/Material glyph fonts as labels (missing on the export machine)
- `shape=image` data URIs (blank in headless export)
- A different icon style per row ("just this one filled icon")
- Icons smaller than 16px (they become noise) or larger than 40px (they compete with labels)
- An icon on every text cell and annotation
