---
name: drawio
description: Create, style, validate and export draw.io / diagrams.net diagrams as .drawio XML, flowcharts, architecture, network, UML/BPMN, swimlane, org charts, ER diagrams. Includes Persian/Farsi RTL rules (Vazirmatn font, textDirection), a visual-design/aesthetics system (palette, type scale, spacing, hierarchy), a strict CLI validator, and headless PNG/SVG/PDF export with visual verification. Use whenever the user asks for a diagram, .drawio file, or a drawing to embed in docs/Confluence.
---

# draw.io XML Generation Specification v2.1

Adapted from [ekusiadadus/draw-mcp](https://github.com/ekusiadadus/draw-mcp) (MIT), structure rules, validator CLI,
examples and reference kept from upstream. Persian/RTL, aesthetics, the modern UI theme and the export
pipeline are local additions, verified against draw.io desktop 32.7.4.

**Read for any non-trivial diagram:** [persian-rtl.md](persian-rtl.md) (Persian/mixed text),
[aesthetics.md](aesthetics.md) (how to make it look professional, incl. §9 edge routing),
[ui-patterns.md](ui-patterns.md) (modern cards, product chrome, print scale),
[icons.md](icons.md) (the icon system), [reference.md](reference.md) (full XML surface).

For a diagram that must look hand-crafted (layered flow, crossing-free routing), also load the
**`diagram-layout`** skill next to this one, it ships a layout validator + fixer loop. This skill adds the
[RTL rules](persian-rtl.md), the icon set and a builder with a geometry + aesthetics gate:
[scripts/diagram.py](scripts/diagram.py). Two golden references: the classic
[scripts/example_agent_loops.py](scripts/example_agent_loops.py) and the modern product poster
[scripts/example_saas_console.py](scripts/example_saas_console.py). Run one, validate, and compare your
output against its PNG before delivering.

## 1. Scope

This specification defines the rules for AI-generated draw.io XML files. It ensures consistent, high-quality output that renders correctly in draw.io desktop, web, and PNG export. Rules are categorized as:

- **MUST** (Severity: ERROR), Violations break rendering or structure
- **SHOULD** (Severity: WARNING), Violations degrade quality
- **INFORMATIONAL** (Severity: INFO), Suggestions for best practices

All rules are enforced by the `draw-mcp-validate` CLI tool with 23 validation rules.

## 2. Structural Rules (MUST)

### 2.1 File Hierarchy

```
mxfile > diagram > mxGraphModel > root > mxCell...
```

Every file MUST follow this hierarchy. The `mxfile` element is the root.

### 2.2 Root Cells

Two root cells MUST always be present:

```xml
<mxCell id="0"/>
<mxCell id="1" parent="0"/>
```

Cell `id="0"` is the invisible root. Cell `id="1"` is the default layer with `parent="0"`.

### 2.3 Parent References

Every `mxCell` with a `parent` attribute MUST reference an existing cell id. Orphaned references cause rendering failures.

### 2.4 Vertex/Edge Exclusivity

A cell MUST NOT have both `vertex="1"` and `edge="1"`. It is either a shape or a connection, never both.

### 2.5 Edge Geometry

Edge `mxGeometry` MUST have `relative="1"`:

```xml
<mxCell id="e1" edge="1" parent="1" source="a" target="b"
  style="edgeStyle=orthogonalEdgeStyle;">
  <mxGeometry relative="1" as="geometry"/>
</mxCell>
```

### 2.6 Unique IDs

All `mxCell` elements MUST have unique `id` attributes.

### 2.7 XML Well-Formedness

- MUST NOT use `--` inside XML comments (illegal per XML spec)
- MUST escape special characters in attribute values: `&amp;`, `&lt;`, `&gt;`, `&quot;`

## 3. Style String Rules (MUST)

### 3.1 Format

Style strings use `key=value;` pairs with a trailing semicolon:

```
style="rounded=1;whiteSpace=wrap;html=1;fontFamily=Noto Sans JP;fontSize=18;"
```

### 3.2 Boolean Values

Boolean style keys MUST use `0` or `1`, never `true` or `false`:

```xml
<!-- CORRECT -->
style="rounded=1;html=1;"

<!-- WRONG -->
style="rounded=true;html=false;"
```

### 3.3 fontFamily on All Text

Every cell with a `value` attribute MUST include `fontFamily=FontName;` in its style:

```xml
<mxCell id="a" value="Label"
  style="rounded=1;fontFamily=Noto Sans JP;fontSize=18;"
  vertex="1" parent="1"/>
```

### 3.4 Font Size

Minimum font size is **14px** (MUST). Recommended size is **18px** (SHOULD).

### 3.5 Known Keys

Use only valid draw.io style keys. Common typos (e.g., `storkeColor` for `strokeColor`) are detected and flagged.

## 4. Layout Rules (SHOULD)

### 4.1 Grid Alignment

Align node positions to a 10px grid (multiples of 10).

### 4.2 Node Spacing

- Minimum spacing: **60px** between nodes
- Recommended: **200px horizontal**, **120px vertical**

### 4.3 Edge Final Segment

The final straight segment of an edge MUST be at least **20px** for arrowheads to render cleanly.

## 5. Edge Routing (SHOULD)

### 5.1 Z-Order

Edges SHOULD be declared before vertices in XML for correct Z-order (arrows behind shapes):

```xml
<root>
  <mxCell id="0"/><mxCell id="1" parent="0"/>
  <!-- EDGES FIRST -->
  <mxCell id="e1" edge="1" .../>
  <!-- VERTICES AFTER -->
  <mxCell id="a" vertex="1" .../>
</root>
```

### 5.2 Orthogonal Style

Use `edgeStyle=orthogonalEdgeStyle` for right-angle connectors. Add `rounded=1` for cleaner bends.

### 5.3 jettySize

Use `jettySize=auto` for better port spacing on orthogonal edges.

### 5.4 jumpStyle

For crossing edges, use `jumpStyle=arc` or `jumpStyle=gap` to show crossings clearly.

### 5.5 Waypoints

Add explicit waypoints when edges would overlap:

```xml
<mxGeometry relative="1" as="geometry">
  <Array as="points">
    <mxPoint x="300" y="150"/>
  </Array>
</mxGeometry>
```

### 5.6 Connection Points

Use `exitX`/`exitY` and `entryX`/`entryY` (values 0-1) to control which side of a node an edge connects to. Spread connections across different sides to prevent overlap.

## 6. Containers (SHOULD)

### 6.1 Group Container

Invisible grouping with no visual border:

```xml
<mxCell id="grp1" style="group;" vertex="1" parent="1">
  <mxGeometry x="100" y="100" width="300" height="200" as="geometry"/>
</mxCell>
```

### 6.2 Swimlane Container

Visible title bar, ideal for service boundaries:

```xml
<mxCell id="svc1" value="User Service"
  style="swimlane;startSize=30;fillColor=#dae8fc;strokeColor=#6c8ebf;fontFamily=Noto Sans JP;fontSize=16;"
  vertex="1" parent="1">
  <mxGeometry x="100" y="100" width="300" height="200" as="geometry"/>
</mxCell>
```

Swimlanes SHOULD specify `startSize` for the title bar height.

### 6.3 Custom Container

Any shape acting as a container:

```xml
style="rounded=1;container=1;pointerEvents=0;"
```

Containers (except swimlanes) SHOULD include `pointerEvents=0;` to prevent connection capture.

### 6.4 Children Coordinates

Children MUST use **relative coordinates** within their parent container:

```xml
<!-- Child at (20, 40) relative to container origin -->
<mxCell id="child" vertex="1" parent="svc1">
  <mxGeometry x="20" y="40" width="120" height="60" as="geometry"/>
</mxCell>
```

Children SHOULD not extend beyond parent container bounds.

### 6.5 Collapsible

Consider adding `collapsible=1` for interactive containers (INFO).

## 7. Layers (SUPPORTED)

Layers are additional cells with `parent="0"` (like cell `id="1"`):

```xml
<mxCell id="0"/>
<mxCell id="1" parent="0"/>                    <!-- Default layer -->
<mxCell id="layer-bg" value="Background" parent="0"/>  <!-- Custom layer -->
<mxCell id="layer-fg" value="Foreground" parent="0"/>  <!-- Custom layer -->
```

Assign elements to layers via `parent="layerId"`. Layer cells do not require `fontFamily`.

## 8. Export Modes (INFORMATIONAL)

### 8.1 Transparent Background

Set `page="0"` on `mxGraphModel` for transparent background in PNG export.

### 8.2 Visual Verification (MUST before delivering)

Never hand over a `.drawio` you have not rendered. `scripts/export.sh` wraps the local draw.io desktop
build headlessly (it finds the binary via `DRAWIO_BIN` or `$HOME/.local/opt/drawio/...` or `/usr/bin/drawio`,
and adds `xvfb-run`, `--no-sandbox`, embedded SVG fonts):

```bash
~/.config/opencode/skills/drawio/scripts/export.sh diagram.drawio            # -> diagram.png @2x
~/.config/opencode/skills/drawio/scripts/export.sh diagram.drawio out.svg    # fonts embedded
~/.config/opencode/skills/drawio/scripts/export.sh diagram.drawio out.pdf 1
```

Before rendering, gate the geometry, this is what separates a reviewed diagram from a guessed one:

```python
from diagram import Diagram          # skills/drawio/scripts/diagram.py
d.edge("e1", "user", "console", [(1350, 192), (1350, 310)], "ورود SSO")   # explicit route
print(d.check())                     # raises on overlap / edge-through-shape / crossing / diagonal
```

The builder also measures the label itself, so text can no longer collide with an icon or
spill over a border. `box()` estimates the wrapped label height and refuses a box that is too
short (if the label is narrow enough it parks the icon in the left gutter instead). Put
in-box capability lists through `d.stack_chips(parent, x, y, w, avail_h, [...])`: it derives
the chip height from the space that is actually free, so the last chip never sits on the
container border, and `check()` verifies every chip stays inside its parent.

Then **open the PNG and look at it**, zoomed at the risky spots: Persian joined/reversed? labels clipped by a
neighbouring shape? arrows running along a border or under a box? anything cramped or clipped? The diagram is
only done when the rendered pixels are right.

### 8.3 Embed Diagram

For portable files, consider `type="embed"` on `mxfile`.

## 9. Text Languages (MUST)

### 9.1 Persian / Farsi / Arabic script, RTL

Persian labels MUST carry **both** `fontFamily=Vazirmatn;` and `textDirection=rtl;`.
Without `textDirection=rtl` draw.io lays the line out LTR and the *word order reverses* (verified, not theory).

```xml
<mxCell id="fa1" value="اتصال به GitLab برقرار است"
  style="rounded=1;whiteSpace=wrap;html=1;fontFamily=Vazirmatn;fontSize=18;textDirection=rtl;align=center;"
  vertex="1" parent="1"/>
```

In RTL, `align` is **logical, not physical**: `align=left` renders on the *right*, `align=right` on the *left*.
So “flush right” = `textDirection=rtl;align=left;`. `align=center` is unaffected.
`&#10;` line breaks and mixed Latin tokens/`(…)`/dates inside Persian all order correctly once `textDirection=rtl` is set.
Full rules, sizing and pitfalls: **[persian-rtl.md](persian-rtl.md)**.

### 9.2 Japanese

- Allocate **30-40px width** per Japanese character
- Use `Noto Sans JP` as the font, and set `defaultFontFamily="Noto Sans JP"` on `mxGraphModel`

### 9.3 Latin

`Arial` / `Helvetica` / `Segoe UI` are safe everywhere. One family per diagram (see aesthetics).

## 10. Visual Quality (SHOULD)

Structure rules make a file that *opens*; this section makes one that looks designed.
Mandatory defaults for anything delivered to a human:

- **Colors only from the theme palette** (`theme.py`): 8 classic fill/stroke pairs, or the 20
  semantic roles of the modern theme. Any number of *semantic* hues is fine, ad-hoc hues are not.
- **Bold labels** on nodes and edges, one type scale 24/18/16/14, nothing below 14
- **Icons on nodes**: one line-icon style, one size per level, one ink color, top of the shape
  ([icons.md](icons.md)), composed from native primitives (never `shape=image`)
- **Dashed section panels with a title pill** seated on the border, canonical 2px edge style
- **8/10px grid**, >=120px vertical and >=200px horizontal gaps between shapes
- **Hierarchy** by size and weight, not by extra colors, feedback routes in a reserved bottom lane
- **consistent shapes** = consistent meaning, put a small legend when two+ codings are used

Details, palette hex values, layout recipes per diagram type, building blocks and anti-patterns:
**[aesthetics.md](aesthetics.md)**.

### 10.1 Two themes, one API

`Diagram("name", w, h, theme="classic")` is the default and keeps every existing
diagram working. `theme="modern"` is the Next.js / shadcn look: a slate canvas,
white cards, hairline borders, one indigo accent and semantic tints. It is the
right choice for proposals, product figures and anything a customer will see.

```python
d = Diagram("arch", 1000, 620, theme="modern")
```

The modern theme adds design tokens (`d.tokens["border"]`, `d.tokens["accent"]`,
`d._pair(kind)`, `d._inks(kind)`) and a UI kit on top of `box` and `edge`:

| Group | Helpers |
|-------|---------|
| surfaces | `card`, `callout`, `section_header`, `divider`, `blob`, `panel`, `loop_panel` |
| product chrome | `browser_frame`, `phone_frame`, `terminal_card`, `app_shell` |
| data | `kpi_card`, `bar_chart`, `table_card`, `progress`, `stepper`, `legend`, `list_row` |
| controls | `button`, `input`, `badge`, `chip`, `avatar`, `toggle`, `swatch` |

Three rules matter more than the helper list. One accent ink for every icon. Two
icon sizes at most (28 in tiles, 16 inline). Text never below 14px. The geometry
gate fails on the first two, the printed page fails on the third.

### 10.2 Print first

Most figures land in Word at 15.5cm. Design at 1000 to 1100px with 15 to 17px
body text, 18 to 20px card titles and 24 to 28px figure titles. A 2000px poster
shrunk into a 15.5cm slot has 4pt text and is not readable. If the content does
not fit, split the figure or cut words, not the font size.

Full pattern catalogue: **[ui-patterns.md](ui-patterns.md)**.


## 11. Validation

### CLI Usage

The validator lives in `~/.venvs/drawio/bin/draw-mcp-validate` (venv; install with
`python3 -m venv ~/.venvs/drawio && ~/.venvs/drawio/bin/pip install git+https://github.com/ekusiadadus/draw-mcp@v2.1.0`).
Its suggestions say `Noto Sans JP`; for Persian use `Vazirmatn`.

```bash
~/.venvs/drawio/bin/draw-mcp-validate diagram.drawio --mode strict   # before every delivery
python3 scripts/visual_lint.py diagram.drawio --theme modern         # palette, fonts, shadows, page
```

### Rule Summary (23 rules)

| Module | Rules | Severity |
|--------|-------|----------|
| structure | root-cells, hierarchy, vertex-edge-exclusivity, parent-reference, unique-ids | ERROR |
| style | trailing-semicolon (W), boolean-values (E), typo (W), font-family (E) | Mixed |
| edge | z-order (W), relative (E), arrowhead-segment (W), node-spacing (W) | Mixed |
| container | pointer-events (W), children-bounds (W), swimlane-start-size (W), collapsible (I) | Mixed |
| text | japanese-width (W), html-escape (W), font-size (E/W) | Mixed |
| export | page-setting (W), embed-diagram (I) | Mixed |

### Quick Decision Guide

| Need | Approach |
|------|----------|
| Custom styling, precise positioning, Japanese text | **XML** (this skill) |
| Simple flowchart, sequence, ER diagram | **Mermaid.js** via MCP |
| Inline preview in chat | **MCP App Server** (`mcp.draw.io/mcp`) |

## 12. Verified Pitfalls (all cost a re-render)

1. **HTML in labels must be XML-escaped.** `<br>`, `<font …>`, `<b>` live inside a `value="…"` attribute, so the
   file must contain `&lt;br&gt;`. Raw `<` is a hard XML error ("matching tag"/"invalid token"). Pages of
   hand-written HTML labels that "look fine" break every parser.
2. **Children must be `parent="<container id>"` with relative coordinates.** Absolute coordinates + `parent="1"`
   silently drop the shapes outside their box (the classic "cards escaped the container" bug).
3. **`textDirection=rtl` is for Persian/Arabic/mixed labels only.** Pure-Latin labels never need it, and with it
   their alignment gets unreliable, leave it off there.
4. **PNG export crops to the content bounding box**, so pixels in the exported image are *not* page coordinates.
   Compare shapes against each other, not against your `x`/`y` values.
5. **Validator noise to ignore:** `page="0"` (you may want a white background on purpose), "recommended fontSize 18"
   when 14-16 is deliberate secondary text, and node-spacing warnings that count legend/annotation text as nodes.
   Everything else, especially errors, is real: `--severity error` gives a clean pass/fail signal.
6. **Swimlane titles:** a long title clips at the header edge when it overflows; keep it short or put the full name
   in a note shape.
7. **Opaque panels hide edges.** Cells paint in document order: emit decorative bands *before* edges, or every line
   inside a band disappears (leaving only the sliver in the gap, a classic "the arrows are missing" bug).
8. **Edge labels need a gap as wide as the text** (≈150px at 14px). In a 70px gap the label box is covered by the
   two shapes it sits between, so the text renders cut in half.
9. **Don't draw a 1-to-N relation as N arrows.** Nine arrows from one node fan out into long border-hugging
   channels and crossings. Put the relation on the target cards as a badge and keep arrows for 1:1 hops.
10. **The exported PNG is cropped to the content bbox**, so pixel coordinates ≠ page coordinates. Measure against
    other shapes, or compute the offset before cropping/zooming to inspect a spot.
11. **`shape=image` with a `data:` URI exports blank** (verified on draw.io 31.x headless export: broken-image
    placeholder or nothing at all, even for PNG data URIs). Compose icons from native primitives instead,
    [icons.md](icons.md) and `scripts/icons.py` ship the set.
12. **Strokes inside a filled shape vanish if they are emitted with the edges.** Icon lines and chip
    micro-arrows are edge cells; cells paint in document order, so an edge declared before its node is
    covered by the node's opaque fill (symptom: icons render half-drawn, chip arrows missing). Emit them
    after the vertices (`diagram.py`: `late=True` edges and icon strokes go to a late bucket).
13. **Every helper that emits a label must set `textDirection=rtl` in Persian mode.** `chip()`, `pill()`
    and `note()` were missing it; a pure-Persian label still looked right, but a label whose first strong
    token is Latin (`Kernelهای اجرایی و خروجی لایه PLE`) came out LTR and reversed. Fixed in
    `diagram.py` (2026-12-06, user report); see [persian-rtl.md](persian-rtl.md) §7 for the grep check.

## Supporting Files

- [reference.md](reference.md), Complete XML structure reference
- [examples.md](examples.md), 9 production-ready examples (example 9: the golden modern look)
- [checklist.md](checklist.md), Pre-commit validation checklist
- [persian-rtl.md](persian-rtl.md), Persian/Farsi + mixed-direction text, verified rules
- [aesthetics.md](aesthetics.md), palette, type scale, layout recipes, building blocks, anti-patterns
- [ui-patterns.md](ui-patterns.md), modern UI kit: cards, product chrome, dashboard, print scale
- [icons.md](icons.md), icon system: rules, library, primitive DSL
- [scripts/diagram.py](scripts/diagram.py), builder with geometry + aesthetics gate
- [scripts/theme.py](scripts/theme.py), design tokens for the classic and modern themes
- [scripts/icons.py](scripts/icons.py), native-primitive icon set (128 icons)
- [scripts/example_agent_loops.py](scripts/example_agent_loops.py), golden reference builder
- [example_agent_loops.png](example_agent_loops.png), the golden reference render, compare your output against it
- [scripts/example_saas_console.py](scripts/example_saas_console.py), modern product poster: browser, phone, terminal, cards, design system
- [scripts/export.sh](scripts/export.sh), headless PNG/SVG/PDF export
