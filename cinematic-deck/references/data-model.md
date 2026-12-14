# deck.js data model

`window.DECK = { meta, world, flows, tours, scenes, compare, card, decisions, glossary, under, custom }`

Common fields on every drawable item:

| field | meaning |
|---|---|
| `f` | flag. The item shows only while this flag is on. Without `f` it always shows |
| `nf` | hidden while this flag is on (used to swap: closed lock `nf: 'unlock'`, open lock `f: 'unlock'`) |
| `k` | focus key. A scene with `focus: [...]` dims every item whose `k` is not listed |
| `tone` | `base`, `blue`, `green`, `amber`, `red` |

Coordinates: `nodes`, `icons` and obstacles with `center: 1` are centre based (`x`, `y` is the
centre). `frames`, `zones`, `panels`, `guards`, `marks` of type `dashrect` and `shelf`, and plain
`obstacles` are top-left based.

## meta

| field | meaning |
|---|---|
| `title`, `subtitle`, `meta` | title overlay lines. `title` is also the browser tab title |
| `brand` | lines in the top-left corner (client, contractor) |
| `lang`, `dir`, `digits` | `fa`, `rtl`, `fa` by default. `digits: 'latin'` keeps 0-9 |
| `labels` | override UI words: `part` («بخش {n} از {t}»), `note`, `tech`, `arch`, `risk`, `gloss`, `decision`, `rec`, `topic`, `hint`, `tableHead` |

## world

| list | fields |
|---|---|
| `w`, `h` | map size, 1600 x 900 |
| `frames` | `id x y w h label` outer boundary (a datacenter, a company) |
| `zones` | `id x y w h name label tone gate` . `name` sits top-right in RTL, `label` (VLAN, subnet) top-left in LTR digits. `gate: false` excludes a zone from gate placement |
| `nodes` | `id x y w h t s tone badges titleTop sNf`. `t` title, `s` subtitle. `titleTop: 1` puts the title at the top for a big box that holds shelves. `badges: [{ sym: 'globe'|'warn', tone, f, k }]` small corner marks (internet access, a risk) |
| `icons` | `id type x y w h label count`. Types: `cloud`, `users`, `person`, `shield`, `rack` (`count` small boxes, such as BMC ports), `db`. Icons are components: arrows can start or end on them |
| `obstacles` | invisible rectangles arrows avoid. `center: 1` makes one a component that arrows can target |
| `rels` | `id a b c f k gate sym symAt ctx plain dash`. One arrow from component `a` to component `b`, auto routed. `c`: `red amber green blue user usb gray violet`. `gate: 1` puts a firewall icon where the arrow leaves its source zone. `sym`: `diode` (oriented along the arrow), `usb`, `x`, `lock`, `check` at the middle of the longest segment or at `symAt`. `ctx` routes the arrow in its own group. `plain: 1` no arrowhead |
| `guards` | `{ ctxName: [ {x y w h}, ... ] }` extra obstacles for one ctx group only |
| `manual` | `id d c f k arrow dash`. Hand path, only for decorations and particle tracks that do not join two components (a trunk from a cloud to a frame) |
| `marks` | `type x y ...`. Types: `x` (red cross in a circle, `r`), `pill` (`t`, red by default), `dashrect` (`w h`, the "flat network" frame), `shelf` (`w h t`, a compartment inside a big box), `lock`, `lockopen`, `check`, `token` (a glowing square). `move: [dx, dy]` with `moveFlag` slides a mark while that flag is on (a package moving from quarantine to the main shelf) |
| `panels` | `id x y w h title rows leader tickFlag reject`. A side checklist. `rows: [{ k, v }]`, `k` in LTR. Ticks appear one by one when `tickFlag` turns on. `reject: { f, title, sub }` a red line at the bottom. `leader` an SVG path drawn dashed from the component to the panel |
| `tags` | `id x y t c f s`. A 1 to 3 word pill. Shows only in scene `s` (number or list) while flag `f` is on. `c`: `red blue green amber` |

## flows (particles)

`{ p: [pathIds], f, c, every, dur, sc, chain, rev, burst, cut, lose, delay }`

| field | meaning |
|---|---|
| `p` | rel ids or manual ids. Without `chain` the flow cycles through them, one particle each |
| `f`, `sc` | runs while flag `f` is on and the current scene is in `sc` |
| `every`, `dur` | ms between particles, ms per path |
| `chain: 1` | one particle runs all paths in order (a package going hop by hop) |
| `rev: 1` | runs from `b` to `a` (a request going against the delivery arrow) |
| `burst: 1` | a ring at the end (a block, a 404) |
| `cut: 0.4` | stops and bursts at this fraction of the path (a reverse attempt hitting a diode) |
| `lose: 0.2` | this share of particles fades out midway (packet loss on UDP) |
| `delay` | ms after the scene starts |

## tours

`{ f, sc, c, hops: [[relId, componentIdOrNull], ...] }` a square token follows the listed
relations end to end and lights each component named in a hop when it arrives.

## scenes

| field | meaning |
|---|---|
| `short` | footer label |
| `title`, `text` | header: formal title and one sentence |
| `overlay` | `title`, `compare` or `decide`. Omit for map scenes |
| `cam` | `[x, y, w, h]` viewBox, close to 16:9. Eased over 1.5 s on scene change |
| `beats` | `[{ on: [...], off: [...] }]` one per click. Flags persist across scenes until turned off |
| `focus` | focus keys kept bright, everything else with a `k` is dimmed |
| `notes` | `{ x, y, from, title, note, tech, arch, risk, riskTitle, riskFirst, table, tableHead, wide, terms, anim }`. A "!" icon at x, y, active from beat `from` of the scene. `wide: 1` for a popover with a table. `riskFirst: 1` shows the risk list right after the note, for a popover whose point is the risks. `terms` adds glossary terms the text does not contain, or repeats one outside its first scene. `anim: ['key', ...]` adds animated figures from `anims.js` beside the text, and the popover opens centred and wide |
| `presenter` | speaker note, toggled with the N key |

## compare, card, decisions

- `compare: { before, after, labels: [b, a], rows: [[topic, before, after]], cam }` the map at
  the end of scene `before` and of scene `after` under a draggable slider, plus a table.
- `card: { f, rows }` a small table card at the bottom of the stage while flag `f` is on
  (option A against option B). First row is the header.
- `decisions: [{ q, opts, rec, note }]` cards on the `decide` overlay. `opts` items are strings
  or `[option, example]`. `rec` is the index of the proposed option or `-1` for none.

## glossary

`glossary: [[match, label, explanation], ...]` plain one-line explanations of technical terms.
Every popover ends with a section that explains the terms found in its own text (title, note,
tech, arch, risk, table, terms). A term is explained only in the notes of the first scene whose
popovers mention it, so later popovers stay short. To repeat it later, list it in that note's
`terms`. A Latin `match` is a whole word, case sensitive. A Persian `match` is a substring. Two
entries with the same explanation show once.

## theme

`src/theme.js` (generated) adds `html.light` from `?theme=`, localStorage `deck-theme` or the
footer button `#themeb` and key T, exposes `window.deckTheme.set(light)` and `.toggle()`, and
fires `deck:theme` on `document`. The light rules are generated into style.css by
`scripts/theme-light.py`.

## anims.js

`window.DECK_ANIMS = { key: function () { return { title, svg, cap }; } }`. A function may return
an array of figures. `deck.anims` overrides the global when set. Each figure renders as
`figure.anim` with `.at` (title), the SVG and `.ac` (caption). Helpers in the template:
`an(attr, values, keyTimes, T)`, `vis(t0, t1, T)` (visible between two loop fractions),
`draw(len, t0, t1, T)` (stroke reveal), `tx`, `ltr`, `line`, `box`, `dot`, `poly`, `plen`, `rng`,
`gauss`. Use a different marker id per figure (the `svg(body, h, id)` helper does this).

## hooks

- `under(api)` draws below the arrows, `custom(api)` above the components.
- `api`: `el(tag, attrs, parent, text)`, `g(attrs, parent)`, `txt(parent, x, y, s, cls, extra)`
  (RTL-safe anchors), `sym.*(parent, x, y, ...)`, `colors`, `routes` (ROUTES), `world` (the SVG
  group), `defs`, `vis(item, cls)` which returns attributes with `data-f`, `data-nf`, `data-k`.
  Always build custom groups with `vis` so they obey flags, focus and the compare clones.

## keys and testing

Space, Enter, PageDown, Left arrow (RTL): next beat. Right arrow, PageUp, Backspace: back.
Home, End. Esc closes a popover. N toggles the presenter note. `#12` in the URL opens beat 12.
`window.__deck = { go(i), beats, idx, issues }`.
