---
name: cinematic-deck
description: "Build an interactive, animated, cinematic single-file HTML presentation (offline, Persian RTL by default) that explains a system, a pipeline, a set of models, an architecture change or a plan, from a large dump of raw data, notes or research files. Use when the user hands over material and says something like: make an HTML presentation, an interactive cinematic deck, explain our approach to the client or to a technical reviewer, show it click by click, or ارایه html بساز. Covers the map and its zones, auto-routed and validated arrows, click-driven beats, camera moves, particles, tags, '!' popovers with tables and animated mechanism figures, side panels, compare and card overlays, build and browser review. The content structure follows the user and the data, not a fixed template."
metadata:
  version: "2.0"
---

# cinematic-deck

A deck is one large SVG map (1600 x 900 world units, panels may sit outside) that changes click by
click. Each click (a beat) turns flags on or off. Items with that flag fade in, zones rise,
arrows draw themselves, particles run along arrows and the camera eases to the part being
discussed. Detail hides behind small "!" icons that open a popover with text, tables and, when
a mechanism needs to be seen, animated SVG figures. The output is one offline HTML file.

This skill is about how to build and design that file well. What the deck says, how many scenes
it has and which sections a popover carries are decided by the user's request and the data.

```
template/src/deck.js      content: meta, world (map), flows, tours, scenes, compare, card, decisions, glossary
template/src/anims.js     animated figures for popovers (SVG + SMIL), with small drawing helpers
template/src/engine.js    generic engine: flags, camera, particles, tours, popovers, overlays, keys
template/src/router.js    orthogonal edge-to-edge arrows with validation (arch-relations)
template/src/routes.js    routes every relation, fills window.ROUTES and ISS
template/src/style.css    dark theme, tones, symbols, popover, figures, overlays
template/vendor/          Floating UI 1.x (MIT), Vazirmatn woff2 (OFL), inlined at build time
scripts/new-deck.sh DIR   copy the template into a new project
scripts/check.js DIR      static check: routes, ids, flags, overlaps, cameras (no browser)
scripts/check-text.py F   banned characters in prose
scripts/build.py DIR [N]  inline everything into DIR/dist/N (default presentation.html)
scripts/theme-light.py DIR  (re)generate the light theme block in style.css and src/theme.js
references/data-model.md  every field of deck.js and anims.js
```

`$SK` below is this skill's directory.

## Workflow

1. **Understand the ask and the material.** Read every file fully. Note the audience (client,
   manager, technical reviewer), what they must leave knowing, the facts and numbers, and what
   the user wants emphasised or played down. Material called a sample is style, not truth.
2. **Ask only what blocks you.** Contradictions, missing values, a choice only the user can
   make. One numbered message, each item with your proposal. Skip this step when nothing blocks.
3. **Scenario before code.** Write `scenario.md` next to the deck in the user's language: per
   scene a short footer label, a title, one sentence, the beats, the tags and what each popover
   holds. Keep it terse when the user asks for that. Wait for a clear go.
4. **Scaffold.** `sh $SK/scripts/new-deck.sh <dir>`, then replace the sample in `src/deck.js`.
   The sample uses every feature once: copy its patterns, read `references/data-model.md`.
5. **Design the map** (next section) before writing coordinates.
6. **Fill, check, fix** until `issues` is `[]` and every warning is understood.
7. **Build and review in the browser** (section below), at the user's screen size and 1280 x 720.
8. **Deliver** the built file. Client material is usually confidential: do not publish it
   unless the user asks.

When the user changes the deck later, edit the same project and rebuild. Do not regenerate.

## Choosing the structure

Pick scenes from what the audience needs, for example:

- a system walkthrough: overview, then one scene per layer, then a summary;
- a change plan: current state, then one scene per change, then compare;
- a model inventory for a technical reviewer: one zone per goal, a classic and a modern column
  in each, one popover per model with its input, output, architecture, advantages, needs;
- a proposal: problem, approach, evidence, roadmap, decisions.

Optional pieces, used only when they serve the deck: a current state scene, a compare overlay
(map at the end of two scenes under a slider plus a table), a card (small table over the map),
decision cards, side panels with ticking checklists, a presenter note per scene, a glossary.

Popover content is free. Common building blocks are `note`, `tech`, `arch`, `risk`, a `table`
(two or three columns, own header), `terms` and `anim` figures. Use the ones the content needs,
rename the section labels in `meta.labels` when the deck needs other words.

## Designing the map

- **Reading order.** Place zones in the order the story flows. For RTL the main flow may run
  right to left. Rows of zones work well for pipelines: the output of one row drops into the
  next through a vertical arrow in a free column.
- **Gaps.** 40 to 50 px between zones. Arrows cross walls in these gaps, tags and "!" icons can
  sit there when no arrow passes.
- **Inside a zone.** Columns with a thin header strip (`shelf` mark, height 24) make categories
  readable at once (classic and modern, input and output). A wide output box at the bottom of a
  zone gives arrows between zones a clean source and target.
- **Alignment.** Boxes that relate share a row or column so arrows are straight. Leave at least
  25 to 30 px between boxes an arrow must pass between, or the router takes a detour.
- **Sizes.** Box with title and subtitle: height 44. Width from the longest title, about 8 px
  per character at 15 px bold. Leave 20 px beside a box for its "!" icon.
- **Panels** go outside the map (x > 1600) with a dashed leader to what they describe, and the
  scene camera includes them.
- **Cameras.** The stage is usually wider than 16:9 because of the header and footer, so a
  camera is fitted by height. Give a camera the full zone plus 20 to 40 px. A zone 280 high
  needs a camera about 340 high. A short wide area (a bottom row) can take a wider camera.
- **Footer.** Keep `short` labels to one or two words so the footer stays on one line.

## Visual language

- One arrow per relation, from the edge of one component to the edge of another. No lines into
  empty space, no fans or meshes. Many-to-one becomes a badge on each item plus one trunk.
- Each scene shows its own relations. Use `focus` to dim the rest and turn off flags that clutter.
- Pick a colour meaning per deck and keep it in every scene. A common set: blue structure,
  green result or approved path, amber external or pending, red risk. `violet` is available as
  a fourth meaning (for example modern methods against classic ones).
- Status at a glance: small badges on boxes (`check`, `warn`, `globe`), bound to the box's flag.
- Tags name the technology in one to three words where it appears. Not on boxes or zone names.
- Particles show what moves. A `chain` flow follows a whole path, `lose` shows packet loss.

## Dark and light theme

Every deck has both. Dark is the default (cinematic on a projector in a dim room), light is for
bright rooms, printing and screenshots in documents. The footer has a sun and moon button, key
`T` toggles, `?theme=light` opens in light, and the choice is remembered in localStorage.

- Write colours for the dark theme only. Then run `python3 $SK/scripts/theme-light.py <dir>`.
  It repeats every CSS rule that sets a colour under `html.light` with the light counterpart
  and adds attribute overrides (`[fill="#..."]`, `[stroke=...]`, `[stop-color=...]`) for every
  colour the scripts write into SVG, so arrows, particles, custom drawings and figures follow.
- Run it again after any colour change. The generated block sits between `LIGHT-BEGIN` and
  `LIGHT-END` at the end of style.css: never edit inside it. To tune a light colour, add the
  dark hex and its light value to `PALETTE` in the script; unknown colours go through an HSL
  rule (dark surfaces become near white, pale text becomes dark ink of the same hue, accents
  get darker so they keep contrast on white).
- The light palette: background #eef2f7, boxes white with #b4c1d4 borders, ink #132038, and
  accents darkened (blue #1f6fd1, green #0d9466, amber #b8760a, red #d42c45, violet #7646d6).
  Tinted fills (tags, pills, badges) become pale tints with dark text of the same hue.
- Colours set through `element.style` in JS are not covered: set them as SVG attributes or
  CSS classes. The particle glow filter is turned off in light mode.
- Review both themes: at least one map scene, one popover with figures and every overlay.
  A `deck:theme` event fires on switch for custom code that must redraw.
- An older deck without the generator: copy `scripts/theme-light.py` usage as is, it only
  needs `src/style.css`, `src/*.js` and `src/index.html`, then rebuild.

## Animated figures in popovers

A popover with `anim: ['key', ...]` opens centred with two columns: text on one side, the
figures on the other. Each key is an entry of `window.DECK_ANIMS` in `src/anims.js` returning
`{ title, svg, cap }` or an array of them.

- Show the mechanism, not decoration: what goes in, what the method does step by step, what
  comes out. One loop of 8 to 10 s, phases revealed one after the other with `vis(t0, t1, T)`.
- Research the method before drawing it, so the figure matches the real algorithm.
- viewBox 320 wide, 160 to 190 high, text-anchor middle (RTL safe), Latin formulas through
  `ltr()`. Use the deck's colour meaning. Avoid glyphs the font lacks (use `||` for norms).
- The caption under the figure says in two or three plain sentences what the animation shows.
- Typical figures: a state machine with a moving highlight, clusters forming, a line drawn
  against a control limit, a point leaving a subspace, random splits isolating a point, tokens
  moving through encoder and decoder boxes, a scan along a sequence, a band built from sorted
  errors, cards moving between registry columns.

## Text and terms

- Titles are formal and descriptive, never slogans. The title and the sentence stay plain,
  the popovers carry the technical depth the audience asked for.
- Keep a technical term in its original language when no Persian equivalent is commonly known
  (Autoencoder, Shadow deployment, drift, Conformal). Translate only what readers know.
- Explain every term the audience may not know in `glossary`, one plain line each. The engine
  appends the explanations to the first popovers that mention them. `terms` repeats one.
- Numbers come from the material. Label simulated or estimated values as such.

## Check and fix

```bash
node $SK/scripts/check.js <dir>        # -v prints every route
python3 $SK/scripts/check-text.py <dir>/src/deck.js <dir>/scenario.md
```

Router issues, fixed in this order: swap the order of two relations in `rels`; move a box about
10 px so two ports stop sharing a line; widen the gap an arrow passes through; give the relation
its own `ctx` with `guards`; one `ctx` per alternative shown one at a time. A small "jog" warning
means two boxes are almost but not quite aligned: align them or move the wide target box under
the source. A note "sits on component" warning: move the icon into a gap.

## Build and review in the browser

```bash
python3 $SK/scripts/build.py <dir> <name>.html
```

Serve `<dir>/dist` with a static server (a `.claude/launch.json` entry with
`python3 -m http.server <port> --bind 127.0.0.1 --directory <dir>/dist`), add `?v=N` after each
build, show the browser pane before judging motion (a hidden pane stalls animation).

- Sweep every beat forward and back, then read console errors:

```js
var n = __deck.beats.length;
for (var i = 0; i < n; i++) { __deck.go(i); await new Promise(r => setTimeout(r, 60)); }
for (var i = n - 1; i >= 0; i--) { __deck.go(i); await new Promise(r => setTimeout(r, 40)); }
```

- Screenshot the last beat of every scene at 1280 x 720. Look for cut zones, overlapping text,
  a two-line footer, empty areas inside a camera.
- Toggle the theme (`deckTheme.toggle()`) and repeat a few screenshots in light mode.
- Open every popover once (dispatch a click on `.note-ic.on`), confirm the figures attach, and
  screenshot a few mid-loop.

## RTL and engine pitfalls

- SVG `text-anchor` start and end swap in RTL. The engine's `txt()` maps them so `start` means
  left. Inside figures use `middle`.
- Latin labels inside RTL text: their own element with `direction: ltr` or short inside Persian.
- Popover tables: no `direction: ltr` on cells. Two column tables wrap the second column.
- Persian digits by default (`meta.digits`), never Arabic yeh or kaf. House style bans em
  dash, arrow glyphs, semicolons and hamza letters in prose. check-text.py finds them.
- State is recomputed from the first beat on every move, so going back is exact.
- Badges and drawings in `custom` must carry the flag of what they belong to (`vis()`), or they
  show while their box is hidden and in the compare clones.
- `window.__deck` exposes `go`, `beats`, `idx`, `issues` for testing.

## Reuse notes

Floating UI positions plain popovers, animated ones are centred. Vazirmatn is the font. Arrows
come from the arch-relations router. Figures are SVG with SMIL, so no library and no network.
GSAP was rejected: not available offline, and CSS transitions plus a small rAF loop are enough.
