#!/usr/bin/env node
/* Static check of a deck, no browser needed. Usage: node check.js <deck-dir> [-v]
   Errors (exit 1): any router issue (arrow off an edge, through a component, overlapping another
   arrow, overlapping components), unknown ids in flows, tours, scenes, notes outside every scene.
   Warnings: a tag or a note icon that sits on a component box, a camera that is not about 16:9. */
const fs = require('fs'), path = require('path');
const dir = path.resolve(process.argv[2] || '.');
const verbose = process.argv.includes('-v');
const src = ['deck.js', 'router.js', 'routes.js'].map(f => fs.readFileSync(path.join(dir, 'src', f), 'utf8')).join('\n;\n');
const win = {};
const r = new Function('window', src + '\nreturn { ISS, ROUTES: window.ROUTES, DECK: window.DECK };')(win);
const D = r.DECK, W = D.world, err = r.ISS.slice(), warn = [];
if (verbose) for (const k in r.ROUTES) console.log(k, JSON.stringify(r.ROUTES[k]));

const comps = (W.nodes || []).concat(W.icons || []);
const ids = new Set(comps.map(n => n.id));
const pathIds = new Set((W.rels || []).map(e => e.id).concat((W.manual || []).map(m => m.id)));
const flagsSet = new Set();
D.scenes.forEach(s => s.beats.forEach(b => (b.on || []).concat(b.off || []).forEach(f => flagsSet.add(f))));
const box = n => ({ x: n.x - n.w / 2, y: n.y - n.h / 2, w: n.w, h: n.h });
const hit = (a, b) => a.x < b.x + b.w && b.x < a.x + a.w && a.y < b.y + b.h && b.y < a.y + a.h;

(D.flows || []).forEach((f, i) => {
  f.p.forEach(p => { if (!pathIds.has(p)) err.push(`flow ${i}: unknown path ${p}`); });
  if (!flagsSet.has(f.f)) err.push(`flow ${i}: flag ${f.f} is never turned on`);
});
(D.tours || []).forEach((t, i) => t.hops.forEach(h => {
  if (!r.ROUTES[h[0]]) err.push(`tour ${i}: unknown relation ${h[0]}`);
  if (h[1] && !ids.has(h[1])) err.push(`tour ${i}: unknown component ${h[1]}`);
}));
const allItems = [].concat(W.zones || [], W.frames || [], W.nodes || [], W.icons || [], W.rels || [], W.manual || [], W.marks || [], W.panels || []);
allItems.forEach(o => { if (o.f && !flagsSet.has(o.f) && o.f !== 'always') warn.push(`${o.id || o.name || o.t}: flag ${o.f} is never turned on, so it never shows`); });
(W.tags || []).forEach(t => {
  if (!flagsSet.has(t.f)) warn.push(`tag ${t.id}: flag ${t.f} is never turned on`);
  const tw = [...t.t].length * 7 + 20, tb = { x: t.x - tw / 2, y: t.y - 11, w: tw, h: 22 };
  comps.forEach(n => { if (hit(tb, box(n))) warn.push(`tag ${t.id} sits on component ${n.id}`); });
});
D.scenes.forEach((s, si) => {
  (s.notes || []).forEach(n => {
    const nb = { x: n.x - 10, y: n.y - 10, w: 20, h: 20 };
    comps.forEach(c => { if (hit(nb, box(c))) warn.push(`scene ${si} note "${n.title}" sits on component ${c.id}`); });
    if ((n.from || 0) >= s.beats.length) err.push(`scene ${si} note "${n.title}": from ${n.from} but the scene has ${s.beats.length} beats`);
  });
  if (s.cam) { const ar = s.cam[2] / s.cam[3]; if (ar < 1.2 || ar > 2.4) warn.push(`scene ${si}: camera ratio ${ar.toFixed(2)}, the map will look small`); }
  (s.focus || []).forEach(k => { if (!allItems.some(o => o.k === k)) warn.push(`scene ${si}: focus key ${k} matches nothing`); });
});
/* zone titles: the name sits in the top-right corner (RTL), the label in the top-left */
const rtl = (D.meta || {}).dir !== 'ltr';
const zoneText = [];
(W.zones || []).forEach(z => {
  const nw = [...(z.name || '')].length * 8 + 8, lw = [...(z.label || '')].length * 7 + 8;
  zoneText.push({ id: z.id + ' name', x: rtl ? z.x + z.w - 12 - nw : z.x + 12, y: z.y + 6, w: nw, h: 20 });
  if (z.label) zoneText.push({ id: z.id + ' label', x: rtl ? z.x + 12 : z.x + z.w - 12 - lw, y: z.y + 6, w: lw, h: 20 });
});
D.scenes.forEach((s, si) => (s.notes || []).forEach(n => {
  const nb = { x: n.x - 10, y: n.y - 10, w: 20, h: 20 };
  zoneText.forEach(t => { if (hit(nb, t)) warn.push(`scene ${si} note "${n.title}" covers the ${t.id} of a zone`); });
}));
(W.tags || []).forEach(t => {
  const tw = [...t.t].length * 7 + 20, tb = { x: t.x - tw / 2, y: t.y - 11, w: tw, h: 22 };
  zoneText.forEach(z => { if (hit(tb, z)) warn.push(`tag ${t.id} covers the ${z.id} of a zone`); });
});

/* route shape: tiny jogs read as drawing errors, and an arrow that crosses a third zone
   suggests a path that does not exist. Fix by aligning the two boxes or with ctx + guards. */
const zoneOf = pt => (W.zones || []).filter(z => z.gate !== false && pt[0] >= z.x && pt[0] <= z.x + z.w && pt[1] >= z.y && pt[1] <= z.y + z.h).sort((a, b) => a.w * a.h - b.w * b.h)[0];
(W.rels || []).forEach(e => {
  const pts = r.ROUTES[e.id]; if (!pts) return;
  const za = zoneOf(pts[0]), zb = zoneOf(pts[pts.length - 1]);
  for (let i = 0; i < pts.length - 1; i++) {
    const a = pts[i], b = pts[i + 1], len = Math.abs(b[0] - a[0]) + Math.abs(b[1] - a[1]);
    if (len < 8 && i > 0 && i < pts.length - 2) warn.push(`rel ${e.id}: a ${len.toFixed(1)}px jog, align the boxes so the line runs straight`);
    const m = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2], z = zoneOf(m);
    if (z && z !== za && z !== zb) warn.push(`rel ${e.id}: passes through zone ${z.id}, which is neither its source nor its target`);
  }
});
/* glossary: entries no popover uses, and note terms with no glossary entry */
const notesAll = []; D.scenes.forEach(s => (s.notes || []).forEach(n => notesAll.push(n)));
const noteText = n => [n.title].concat(n.note || [], n.tech || [], n.arch || [], n.risk || [], n.terms || [], ...(n.table || [])).join(' ');
const allText = notesAll.map(noteText).join(' ');
const gm = m => /^[\x00-\x7f]+$/.test(m) ? t => new RegExp('(^|[^A-Za-z0-9_-])' + m.replace(/[.*+?^${}()|[\]\\\/]/g, '\\$&') + '($|[^A-Za-z0-9_-])').test(t) : t => t.indexOf(m) >= 0;
(D.glossary || []).forEach(e => { if (!gm(e[0])(allText)) warn.push(`glossary ${e[1]}: no popover mentions it`); });
notesAll.forEach(n => (n.terms || []).forEach(t => { if (!(D.glossary || []).some(e => gm(e[0])(t))) err.push(`note "${n.title}": term ${t} has no glossary entry`); }));
warn.forEach(w => console.log('warning:', w));
console.log('issues', err);
process.exit(err.length ? 1 : 0);
