# Making a draw.io diagram look professionally designed

Structural correctness gets the file to open; this gets it delivered. Distilled from Miro's and Creately's
diagram-design guides plus draw.io's own default styling, then reduced to rules you can apply mechanically.

## 1. The six rules that do 80% of the work

1. **One idea per level.** Hierarchy by **size and weight**, not by adding colours. Title > section > item.
2. **Colour = meaning, and only from the table below.** Each colour = one role (e.g. blue=service,
   orange=gateway, purple=decision, red=human). Never colour for decoration. The palette table is the
   complete legal set: if a fill/stroke pair is not in the table, it is a bug (the geometry gate enforces this).
   A harmonized family of 6-8 pastels with equal lightness is NOT a rainbow: the rainbow failure is
   *ad-hoc* colours, not quantity.
3. **One font family**, one type scale (18/16/14), **bold labels** as the default weight for nodes and
   edges. (Mixed fonts and 5 sizes = amateur; all-regular labels = spreadsheet.)
4. **Consistent shape coding and icon coding.** Same shape = same kind of thing, everywhere. Icons: one
   style, one size per level, one color ([icons.md](icons.md)). Two+ codings to small legend.
5. **White space is a feature.** ≥120px between rows, ≥200px between columns, nothing touching the page edge.
   Reserve the bottom lane for feedback routes before you need it.
6. **Every route is declared and gated** (section 9): no line through a shape, no label under a box.

If a diagram needs more than the palette table, it needs to be two diagrams.

### 1.1 Two themes

`scripts/diagram.py` takes `theme="classic"` (the table above, default) or `theme="modern"`.
The modern theme is the Next.js / shadcn look: a slate canvas, white cards with hairline
borders, one indigo accent (`#4f46e5`), semantic tints (emerald, amber, rose, sky, violet)
and an 8pt spacing scale. It adds the UI kit (`card`, `kpi_card`, `browser_frame`,
`phone_frame`, `app_shell`, `table_card`, `badge`, `button`, `input`, `toggle`) and paints
a page background, so depth comes from surface and border, never from a shadow.

Use classic for existing company documents and exam figures. Use modern for proposals,
product figures and anything a customer will look at. Full pattern catalogue:
[ui-patterns.md](ui-patterns.md).

## 2. Palette (harmonized pastel fill + saturated stroke pairs)

Every shape in a diagram takes its colors from one row of this table. This exact family is what
modern AI-generated and hand-designed diagrams use, and it is draw.io's own default palette.

| Role | fill | stroke | use for |
|---|---|---|---|
| service / process | `#dae8fc` | `#6c8ebf` | running workloads, APIs, engines |
| data / output | `#d5e8d4` | `#82b366` | DBs, volumes, case files, results |
| infra / gateway / external | `#ffe6cc` | `#d79b00` | cluster, ingress, gateways, third-party |
| emphasis / person / focus | `#fff2cc` | `#d6b656` | the thing the diagram is about |
| danger / human | `#f8cecc` | `#b85450` | failures, approvals, removed objects |
| decision / gate / verdict | `#e1d5e7` | `#9673a6` | triage, policy checks, verdicts |
| neutral / annotation / chips | `#f5f5f5` | `#999999` | notes, groups, micro-chips |
| nested card (surface) | `#ffffff` | `#cccccc` | rows inside a plugin/extension table |

Text `#000000` or `#222222` on pastels is safe contrast; never white text on a pastel fill.
Edge ink: `#2b2b2b`. Link/annotation grey: `#666666`. Never ship pure-black strokes or
full-saturation fills, they read as clip-art.

## 3. Typography

| Level | fontSize | style |
|---|---|---|
| diagram title | 24 | `fontStyle=1` (bold), `#000000` |
| section pill / swimlane title | 15-18 | bold |
| node label | 18-22 | **bold** (the modern default), `#222222` |
| node secondary line (role) | 17 | regular, `#495057` |
| edge label | 16 | bold, `#2b2b2b` |
| micro-chip, in-box capability | 16 | regular |

- Nothing below **14** anywhere: the validator errors on shape labels under 14, and 14px chips
  look dirty next to 18px labels.
- Bold carries structure. Don't underline, don't italicise Persian (it renders badly).
- Edge/arrow labels: 16px bold, `labelBackgroundColor=#ffffff` so the line doesn't strike through the
  text, and placed in whitespace wide enough for the label (section 9).

## 4. Geometry

- Everything on a **10px grid** (`gridSize=10`); 8px if you must, never odd numbers.
- Shape sizes from a set: `120x60`, `160x70`, `200x80`, `260x90`. Same-level shapes = same height.
- Gaps: **200px** between columns, **120px** between rows, **40px** minimum from container edges.
- Rows read in one direction. In an RTL document that means the flow reads **right to left**: start shapes on the
  right, endings on the left.
- Keep the page (`pageWidth`/`pageHeight`) at least 40px larger than the content on every side, or `page="0"`
  for a borderless PNG.

## 5. Connectors

One canonical edge style, used everywhere (this is the "clean arrows" look):

```
edgeStyle=orthogonalEdgeStyle;rounded=1;jettySize=auto;html=1;strokeWidth=2;strokeColor=#2b2b2b;
endArrow=block;endFill=1;endSize=8;labelBackgroundColor=#ffffff;fontStyle=1;
```

- Bidirectional traffic: add `startArrow=block;startFill=1;startSize=8;`, never one ambiguous line.
- Arrowheads end *at* the border, not inside: leave ≥20px of straight final segment.
- **Declare edges before vertices** in the XML, otherwise arrows paint over shapes and labels.
  Exception: edges that live INSIDE a filled surface (icon strokes, chip micro-pipelines) must be
  emitted AFTER the vertices, or the fill hides them. `diagram.py` has a `late` bucket for this.
- Crossing edges: `jumpStyle=arc` (or reroute, rerouting is better).
- Label every edge that isn't obvious; drop the label if the arrow's meaning is clear. Label text is
  bold 14px `#2b2b2b`, in clear whitespace beside the route (a free-standing text cell is fine and
  easier to place than the edge's own label).
- Micro-pipeline arrows (chip to chip): `strokeWidth=1.5;endSize=6;` with 18px chip gaps.

## 6. Layout recipes

**Architecture (left to right layers, or right to left in Persian):** columns = layers (client / gateway / services /
data), uniform column widths, one legend row at the bottom. Containers draw boundaries, not decoration.

**Flowchart:** vertical spine, decisions (`rhombus`) only where the flow really branches, one exit per branch,
no more than ~7 boxes per column before continuing on a second column.

**Swimlane:** lanes = actors/systems; **every** step sits in exactly one lane; connectors cross lanes, never
float over lane boundaries; lane header `startSize=30`.

**Hub / mindmap:** centre shape emphasised (larger + emphasis colour), max 6-8 spokes, else nest a second ring.

**Multi-loop system / agent architecture (the "modern AI diagram" anatomy):** stacked loop panels,
each a dashed rounded boundary with a title pill seated on its top-left border (section 10). Each loop
holds one horizontal spine of same-height nodes with icons. Between loops, one vertical connector with
its label in the empty column beside it. A nested "plugins/extensions" table on the side of the second
loop: one row per plugin (icon + name + a micro-pipeline of chips). The orchestrator box carries its
capabilities as stacked chips. Reserve the bottom lane (80-120px of empty space) for the feedback
route from the human/terminal node back to the orchestrator, label centered under the run. Golden
reference: [scripts/example_agent_loops.py](scripts/example_agent_loops.py) (builder) with its
generated PNG.

**Sequence:** lifelines vertical, spacing between lifelines ≥160px, message labels above the arrow, time flows
top to bottom, return messages dashed (`dashed=1;endArrow=open;`).

## 7. Anti-patterns (reject these)

- Rainbow palette; ad-hoc colours outside the palette table; colour used to repeat a label the shape already has
- Misaligned rows "almost" on the grid; mixed shape heights in one row
- Arrows that end in mid-air, arrows crossing a label, arrows under a shape
- Every box the same size and colour (no hierarchy) - or every box emphasised (no hierarchy)
- Text that overflows its shape; labels under 14px; bold everything
- Decorative gradients, shadows (`shadow=1`), 3D shapes, drop caps
- Icons of mixed styles or sizes, emoji, tinted icons, icons on annotations ([icons.md](icons.md))
- Containers whose border cuts through a child shape
- Legend for a coding used once

## 8. Delivery hygiene

1. `draw-mcp-validate --mode strict` clean.
2. Export PNG @2x and **read it**, this is where misalignment and overflow are caught.
3. Ship the `.drawio` (editable) next to the PNG/SVG; SVG via `--embed-svg-fonts` for docs and Confluence.
4. Name the file after the diagram's subject, not `diagram1.drawio`; one page per concern.

## 9. Edge routing that survives review (learned the hard way)

A reviewed diagram has **no line crossing a shape, no two arrows overlapping, and no label hidden behind a box**.
Iterating on coordinates by eye does not converge, gate it mechanically.

### 9.1 Rules

1. **Only connect nodes, never containers.** An arrow that ends on a band/box border reads as a mistake and
   says nothing. If layer A feeds layer B, draw the arrow between the two *nodes* that actually exchange data.
2. **No fan-out arrows to a grid of cards.** A 1-to-9 relation (provisioner to 9 platforms) drawn as 9 arrows
   creates long, crossing, border-hugging channels. Put the relation **on the card** as a badge
   (`ساختهشده: Provisioner`, `SSO ✓`) and keep arrows for 1:1 hops. One honest badge beats nine bad lines.
3. **Declare every route explicitly** as an orthogonal polyline (`[(x,y), …]`), and derive `exitX/exitY` and
   `entryX/entryY` from the first and last point. Letting the router guess is how you get detours around the page.
4. **Leave room for the label.** A gap narrower than the label text (≈150px for a 14px word) puts the label box
   *under* the shapes on both sides, the text gets cut in half. Either widen the gap to ≥150px or drop the label.
5. **Background panels are painted first.** Draw layer bands BEFORE edges in the XML, otherwise their opaque fill
   hides every line that runs inside them (symptom: only the sliver in the gap between bands is visible).
6. **Panels are decoration, not containers.** No `parent=` nesting: keep every node in absolute coordinates so the
   geometry is trivial to compute, and treat band titles as separate text cells placed clear of content.
7. **Keep ≥15px clearance** between any route and any box (including notes, a note is a shape).
8. **RTL:** mirror the flow (right to left), keep labels Persian with `textDirection=rtl`, and anchor the title text
   at the right edge with ~20px inner margin so the export crop cannot clip it.

### 9.2 The gate (do this before rendering)

`scripts/diagram.py` is a tiny builder that **fails the build** on node overlap, edge-through-shape,
short clearance, diagonal segment and edge-edge crossing:

```python
from diagram import Diagram
d = Diagram("arch", 1520, 1290)
d.panel(40, 100, 1440, 130, "۱) کاربران و نقش‌ها")      # decorative band
d.box("user", 1250, 130, 200, 62, "کاربر نهایی", "فقط منابع خودش", kind="user")
d.edge("e1", "user", "console", [(1350, 192), (1350, 310)], "ورود SSO")
print(d.check())          # SystemExit on any defect
d.save("/path/arch.drawio")
```

Then: `draw-mcp-validate … --mode strict --severity error`, export PNG @2x, and **zoom into the risky areas**
(label gaps, panel headers, arrowheads) before calling it done. Add a `--mode strict` pass and a zoom check to
your definition of "reviewed".

### 9.3 Review checklist for an existing diagram

- [ ] every arrow starts and ends on a node border, with an arrowhead pointing at a node, not at a band edge
- [ ] no arrow needs a 90° detour through a third band to reach its target
- [ ] no two arrows share a path; no arrow runs along a border
- [ ] every label sits in whitespace it fully fits into, not straddling two shapes
- [ ] the relation "many things are created by X" is a badge, not N lines
- [ ] `check()` + strict validation clean, and the PNG was inspected at 2x in the risky spots

## 10. The building blocks of the "designed" look

These four blocks are the difference between "a valid diagram" and the hand-designed look. All are
implemented in [scripts/diagram.py](scripts/diagram.py) and shown together in
[scripts/example_agent_loops.py](scripts/example_agent_loops.py).

### 10.1 Dashed loop panel + title pill

A section boundary is a dashed rounded rectangle (`fillColor=none;strokeWidth=2;dashed=1`) in the
section's stroke color, and its title lives in a small rounded pill **seated on the top border**
(pill vertical center exactly on the border line, 20px in from the left edge), fill/stroke from the
same palette row, bold 15px. The title reads as part of the boundary instead of floating text.
`d.loop_panel(x, y, w, h, title, kind)` does this and the gate checks the seating.

### 10.2 Micro-chips (nested detail)

Steps inside a row or capabilities inside a box are small neutral chips (fill `#f5f5f5`, stroke
`#999999`, 14px text, height 24-32px) connected by micro-arrows (`strokeWidth=1.5;endSize=6`) with
18px gaps. Rules: chips live inside a surface (`contained=True`), the micro-arrows are `late=True`
(paint after the surface fill), and a chip row is right- or left-aligned in one column, not scattered.
This is how "Plan, Search, Analyze, Report" and "Plan & Decompose Tasks" get shown without bloating
the main graph. `d.chip(...)` and `d.row_card(...)`, and for a capability list inside a fixed panel
`d.stack_chips(parent, x, y, w, avail_h, labels)` which computes the chip height from the free space
and records the parent so the gate rejects a chip that escapes the panel or a label that wraps.

### 10.3 Icons

See [icons.md](icons.md): native-primitive line icons, one size per level, one ink color, top of the
shape with the label below.

### 10.4 Feedback lane

Return routes (approval, rollback, "approved action") never weave between the happy-path nodes.
Reserve a clean lane along the bottom of the canvas (80-120px tall, no content in it), route the
return orthogonally through it, and put its label centered above or below the long horizontal run.
The gate keeps the lane honest because routes may not pass within 15px of any node.

