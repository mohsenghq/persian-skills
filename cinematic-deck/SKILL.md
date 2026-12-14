---
name: cinematic-deck
description: "Build an interactive, animated, cinematic single-file HTML presentation (offline, Persian RTL by default) that explains a system, an architecture change or a before/after plan to a client, from a large dump of raw data, notes or research files. Use when the user hands over a lot of material and says something like: make an HTML presentation, an interactive cinematic deck, explain our approach to the client, show the current state and then each change click by click, or ارایه html بساز. Covers analysis of the data, the scenario, a map with zones and components, auto-routed and validated arrows, click-driven beats, small technology tags, '!' popovers with notes, techniques and risks, before/after compare, decision cards, build and browser review."
metadata:
  version: "1.0"
---

# cinematic-deck

A deck is one map (SVG, 1600 x 900) that changes click by click. Every click (a beat) turns
flags on or off. Items with that flag fade in, zones rise like walls, arrows draw themselves,
particles run along arrows, and the camera eases to the part being discussed. Important detail
hides behind small "!" icons that open a popover. The output is one offline HTML file.

Everything content specific lives in one file, `src/deck.js`. The engine never changes per deck.

```
template/src/deck.js      the content: meta, world (map), flows, tours, scenes, compare, card, decisions, glossary
template/src/engine.js    generic engine (flags, camera, particles, tours, popovers, overlays, keys)
template/src/router.js    arch-relations router: orthogonal edge-to-edge arrows with validation
template/src/routes.js    routes every relation of the deck, fills window.ROUTES and ISS
template/src/style.css    dark theme, tones, symbols, popover, overlays
template/vendor/          Floating UI 1.x (MIT) and Vazirmatn woff2 (OFL), inlined at build time
scripts/new-deck.sh DIR   copy the template into a new project
scripts/check.js DIR      static check: routes, ids, flags, overlaps, camera ratios (no browser)
scripts/check-text.py F   banned characters in prose
scripts/build.py DIR [N]  inline everything into DIR/dist/N (default presentation.html)
references/data-model.md  every field of deck.js
```

`$SK` below means this skill's directory.

## Workflow

Do the steps in order. Steps 1 and 2 end with the user, the rest is yours.

### 1. Read everything, then ask

- Read every file the user gave, fully. Build a fact inventory: components, numbers, versions,
  addresses, zones, flows, owners, decisions still open, constraints.
- Sample material the user calls a "sample" or "old kit" is an example of style, not a source of truth.
- List contradictions and gaps (two documents disagree, a decision is not made, a value is
  missing). Ask them all in one message, numbered, each with your proposal so the user can
  answer "ok" or pick. Do not build before the answers.

### 2. Write the scenario and get it approved

Write `scenario.md` in the user's language, next to the deck. Per scene:

- `short` label (2 words, used in the footer), a formal title, one plain sentence.
- beats: what appears on each click, in order. The first content scene shows the current state.
  Each following scene isolates or changes one part.
- the 1 or 2 word technology tag shown where the change happens (VLAN, lidi, WAF, Ed25519).
- the popover notes: note (what, in plain words), tech (exact technique and what each does),
  arch (where it sits), risk (limits, what can go wrong).
- the open decisions, each with options. If the user wants neutral options, give an example
  under each option instead of marking one as recommended.

Show the scenario, apply corrections, and wait for a clear go ("بله، شروع کن").

### 3. Scaffold

```bash
sh $SK/scripts/new-deck.sh <project-dir>
```

Then replace the sample content of `<project-dir>/src/deck.js`. Keep its structure: it uses
every feature once, so copy patterns from it. Read `references/data-model.md` for each field.

### 4. Lay out the map before writing coordinates

- Place zones in reading order of the main flow. RTL: the story may run right to left, but
  arrows can go either way, what matters is that boxes that relate are aligned.
- Leave a 30 to 60 px gap between neighbouring zones. Firewall gate icons sit in these gaps.
- Align related boxes on the same row or column so arrows are straight or one L. Put the box
  with many relations (a hub) where all of them can leave from different sides.
- External actors (users, internet, partners) are icons outside the frame.
- Panels (checklists for a "workbench" view) go outside the map, to the right (x > 1600), with
  a dashed leader to the component they describe. Scene cameras then include them.

### 5. Fill deck.js, then check until clean

```bash
node $SK/scripts/check.js <project-dir>        # add -v to print every route
python3 $SK/scripts/check-text.py <project-dir>/src/deck.js <project-dir>/scenario.md
```

`issues` must be `[]`. Treat every warning as a bug unless you can say why it is fine.
Fix router issues in this order:

1. swap the order of two relations in `rels` (the first routed keeps its corridor),
2. move a box by about 10 px so two ports stop sharing a line,
3. leave at least 20 px between boxes where an arrow must pass,
4. give the relation its own `ctx` with `guards` (extra obstacles only for that group) to keep
   it out of a zone it must not cross,
5. alternatives shown one at a time (option A, option B) get one `ctx` each.

### 6. Build and review in the browser

```bash
python3 $SK/scripts/build.py <project-dir> <name>.html
```

Preview with a static server (a `.claude/launch.json` entry running
`python3 -m http.server <port> --bind 127.0.0.1 --directory <project-dir>/dist`).

- Show the browser pane before judging animation. A hidden pane stalls rAF and transitions.
- Add `?v=N` to the URL after each build, or the old file is served from cache.
- Jump with `window.__deck.go(i)`. Screenshot the last beat of every scene. Open at least one
  popover per scene (dispatch a click on `.note-ic.on`) and read `#pop` text.
- Sweep every beat forward and back, then read console errors:

```js
var n = __deck.beats.length;
for (var i = 0; i < n; i++) { __deck.go(i); await new Promise(r => setTimeout(r, 60)); }
for (var i = n - 1; i >= 0; i--) { __deck.go(i); await new Promise(r => setTimeout(r, 40)); }
```

- Check at 1280 x 720 too (projectors), with `resize_window`.

### 7. Deliver

Send the built file. Decks built from client data are usually confidential: do not publish them
to a public host unless the user asks.

## Content rules (from real client feedback)

- Titles are formal and descriptive, never slogans. Good: «وضعیت فعلی: اتصال مستقیم به اینترنت، بدون تفکیک شبکه». Bad: «امروز: همه در یک اتاق، همه درها باز».
- Nothing extra at first glance. One title, one sentence, the map. Notes, techniques and
  architecture go into "!" popovers next to the item they describe.
- When a boundary or a control appears, name the technology right there in 1 or 2 words as a tag.
- Popover sections: note (plain words), tech (exact algorithms, tools, versions, what each does),
  arch (place in the architecture), risk (limits and what can go wrong). Use `table` for
  technique / job / plain-language equivalent. When the plan accepts a compromise (software
  instead of hardware, manual instead of automatic), list its risks as `risk` with a clear
  `riskTitle` («اگر سخت‌افزار نداشته باشیم»), plus the compensating controls in `tech`.
- Explain every technical term the audience may not know (a tool name, an acronym, a protocol)
  in `glossary`, in one plain line: what it is and why it matters here. The engine adds the
  explanations at the end of the popovers. Repeat a key term with `terms` where it matters again.
- A popover that exists to show the risks of a choice sets `riskFirst: 1`, and it must be
  visible from the first beat of its scene, next to the thing it is about. Risks hidden in the
  last beat of another popover are missed.
- No "why it matters" or motivation scene unless asked. Show the final target state, not phases.
- Decisions the client must make go on decision cards at the end. Options can carry an example.
- Keep the audience non-technical in the title and sentence, technical in the popovers.

## Visual rules

- Every relation is one arrow from the edge of one component to the edge of another, with an
  arrowhead. Never draw lines that end in empty space. Never draw fans or meshes: show "all
  servers reach the internet" with a badge on each server and one trunk line, and "one flat
  network" with a dashed frame and one tag.
- A scene shows only its own relations. Use `focus` to dim the rest. Turn off flags of earlier
  scenes that would clutter a later one.
- Arrows crossing a zone wall get `gate: 1` (a small firewall icon in the gap).
- Notes and tags must not sit on a box or on a zone name. check.js warns about both.
- Cameras are close to 16:9. A camera that is much taller than wide makes the map tiny.
- Colours: red is the current risk, blue is structure and control, green is the approved path,
  amber is the internet-facing or pending part. Keep this meaning in every scene.

## RTL and text pitfalls

- SVG `text-anchor` start and end are swapped in RTL text. The engine's `txt()` maps them so
  `start` always means left. Use it in `custom` drawings too.
- Latin labels (VLAN 761, SHA-256) inside RTL text: put them in their own element with
  `direction: ltr` (zone `label`, panel row `k`) or keep them short inside Persian strings.
- Popover tables: no `direction: ltr` on cells, it reorders mixed text.
- Persian digits by default (`meta.digits`). Never Arabic yeh or kaf.
- House style bans in prose: em dash, arrow glyphs, semicolons, hamza letters (write ارایه,
  تایید, مساله, مسوول, دایمی, جزییات). check-text.py finds them. Code syntax is exempt.

## Engine notes

- State is recomputed from the first beat on every move, so going back is exact. Never rely on
  the previous state in custom code.
- `.on.dim` (not `.dim`) dims, so hidden items stay hidden under focus.
- Chain flows run their paths in the listed order. Paths are drawn from `a` to `b`, so a flow
  that goes against the arrow needs `rev: 1`.
- Tag backgrounds are sized after fonts load. Do not read text sizes before `document.fonts.ready`.
- Compare overlay clones the map at the end of two scenes. Items drawn in `custom` must use
  `vis()` so they obey flags in the clones too.
- `window.__deck` exposes `go`, `beats`, `idx` and `issues` for testing.

## Reuse notes

Floating UI positions popovers (vendored, MIT). Vazirmatn is the font (OFL). Arrows come from the
arch-relations router. GSAP was rejected: not available offline here, and the flag state model
needs only CSS transitions plus a small rAF loop for the camera and particles.
