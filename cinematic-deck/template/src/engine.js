/* cinematic-deck engine. Reads window.DECK (deck.js) and window.ROUTES (routes.js).
   Nothing in this file is specific to one presentation. Put content in deck.js only. */
(function () {
  'use strict';

  var NS = 'http://www.w3.org/2000/svg';
  var D = window.DECK, W = D.world, SC = D.scenes, M = D.meta || {};
  var RTL = (M.dir || 'rtl') === 'rtl';
  var WW = W.w || 1600, WH = W.h || 900;
  var L = Object.assign({
    part: 'بخش {n} از {t}', note: 'نکته', tech: 'تکنیک', arch: 'جایگاه در معماری', risk: 'ریسک‌ها',
    close: 'بستن', gloss: 'این اصطلاحات یعنی چه', decision: 'تصمیم {n}', rec: 'پیشنهاد', topic: 'موضوع', hint: 'برای شروع کلیک کنید یا کلید فاصله را بزنید',
    tableHead: ['تکنیک', 'کار', 'معادل ساده']
  }, M.labels || {});
  var DIG = '۰۱۲۳۴۵۶۷۸۹';
  function num(n) { return M.digits === 'latin' ? String(n) : String(n).replace(/\d/g, function (d) { return DIG[d]; }); }
  function fill(s, o) { return s.replace(/\{(\w+)\}/g, function (_, k) { return o[k]; }); }

  function el(tag, attrs, parent, text) {
    var e = document.createElementNS(NS, tag);
    if (attrs) for (var k in attrs) if (attrs[k] !== undefined && attrs[k] !== null) e.setAttribute(k, attrs[k]);
    if (text !== undefined) e.textContent = text;
    if (parent) parent.appendChild(e);
    return e;
  }
  function g(attrs, parent) { return el('g', attrs, parent); }
  /* text with RTL-safe anchors: 'start' always means the left edge, 'end' the right edge */
  function txt(parent, x, y, s, cls, extra) {
    var a = { x: x, y: y, 'text-anchor': 'middle', 'class': cls, direction: RTL ? 'rtl' : 'ltr' };
    if (extra) for (var k in extra) a[k] = extra[k];
    if (RTL) {
      if (a['text-anchor'] === 'end') a['text-anchor'] = 'start';
      else if (a['text-anchor'] === 'start') a['text-anchor'] = 'end';
    }
    return el('text', a, parent, s);
  }
  function vis(o, cls) {
    var a = { 'class': cls };
    if (o.f) a['data-f'] = o.f;
    if (o.nf) a['data-nf'] = o.nf;
    if (o.k) a['data-k'] = o.k;
    return a;
  }

  /* ------------------------------------------------------------------ */
  /* build the map                                                       */
  /* ------------------------------------------------------------------ */

  var svg = document.getElementById('map');
  svg.setAttribute('viewBox', '0 0 ' + WW + ' ' + WH);
  var particleLayer, noteLayer, nodesById = {}, pathsById = {};
  var COLORS = { red: '#ff5468', amber: '#f4b545', green: '#36d99a', blue: '#5aa9ff', user: '#7fbcff', usb: '#f4b545', gray: '#7f93b2', violet: '#b48cff' };

  function midOf(pts) {
    var best = -1, m = pts[0], dir = [1, 0];
    for (var i = 0; i < pts.length - 1; i++) {
      var a = pts[i], b = pts[i + 1], len = Math.abs(b[0] - a[0]) + Math.abs(b[1] - a[1]);
      if (len > best) { best = len; m = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2]; dir = [Math.sign(b[0] - a[0]), Math.sign(b[1] - a[1])]; }
    }
    return { p: m, d: dir };
  }
  function zoneAt(pt) {
    var best = null;
    (W.zones || []).forEach(function (z) {
      if (z.gate === false) return;
      if (pt[0] >= z.x && pt[0] <= z.x + z.w && pt[1] >= z.y && pt[1] <= z.y + z.h && (!best || z.w * z.h < best.w * best.h)) best = z;
    });
    return best;
  }
  /* where an arrow leaves its source zone, pushed 15px out into the gap between zones */
  function gateOf(pts) {
    var z = zoneAt(pts[0]); if (!z) return null;
    for (var i = 0; i < pts.length - 1; i++) {
      var a = pts[i], b = pts[i + 1], d = [Math.sign(b[0] - a[0]), Math.sign(b[1] - a[1])];
      var lim = d[0] > 0 ? z.x + z.w : d[0] < 0 ? z.x : d[1] > 0 ? z.y + z.h : z.y;
      var v = d[0] ? a[0] : a[1], v2 = d[0] ? b[0] : b[1];
      if ((v - lim) * (v2 - lim) <= 0 && v !== lim) return d[0] ? [lim + d[0] * 15, a[1]] : [a[0], lim + d[1] * 15];
    }
    return null;
  }

  /* ---- symbols placed on an arrow (sym) or freely (marks) ---- */
  var SYM = {
    diode: function (p, x, y, ang, c) {
      var s = g({ 'class': 'sym-diode', transform: 'translate(' + x + ',' + y + ') rotate(' + ang + ')' }, p);
      el('circle', { r: 18, stroke: COLORS[c] }, s);
      el('path', { d: 'M-7,-9 L-7,9 L7,0 Z', fill: COLORS[c] }, s);
      el('rect', { x: 7, y: -10, width: 3, height: 20, fill: COLORS[c] }, s);
    },
    usb: function (p, x, y) {
      var s = g({ 'class': 'sym-usb', transform: 'translate(' + x + ',' + y + ')' }, p);
      el('rect', { x: -16, y: -9, width: 24, height: 18, rx: 4 }, s);
      el('rect', { x: 8, y: -5, width: 9, height: 10, rx: 1.5 }, s);
    },
    gate: function (p, x, y) {
      var s = g({ 'class': 'sym-gate' }, p);
      el('rect', { x: x - 10, y: y - 10, width: 20, height: 20, rx: 4 }, s);
      el('path', { d: 'M' + (x - 6) + ',' + (y - 3) + ' L' + (x + 6) + ',' + (y - 3) + ' M' + (x - 6) + ',' + (y + 3) + ' L' + (x + 6) + ',' + (y + 3) + ' M' + x + ',' + (y - 6) + ' L' + x + ',' + (y - 3) + ' M' + (x - 3) + ',' + (y - 3) + ' L' + (x - 3) + ',' + (y + 3) + ' M' + (x + 3) + ',' + (y - 3) + ' L' + (x + 3) + ',' + (y + 3) + ' M' + x + ',' + (y + 3) + ' L' + x + ',' + (y + 6) }, s);
    },
    x: function (p, x, y, r) {
      r = r || 16;
      var s = g({ 'class': 'sym-x' }, p);
      el('circle', { cx: x, cy: y, r: r }, s);
      var k = r * .45;
      el('path', { d: 'M' + (x - k) + ',' + (y - k) + ' L' + (x + k) + ',' + (y + k) + ' M' + (x + k) + ',' + (y - k) + ' L' + (x - k) + ',' + (y + k) }, s);
    },
    lock: function (p, x, y, open) {
      var s = g({ 'class': 'sym-lock ' + (open ? 'open' : 'closed') }, p);
      el('rect', { x: x - 9, y: y - 2, width: 18, height: 14, rx: 2 }, s);
      el('path', { d: 'M' + (x - 6) + ',' + (y - 2) + ' L' + (x - 6) + ',' + (y - 8) + ' C' + (x - 6) + ',' + (y - 16) + ' ' + (x + 6) + ',' + (y - 16) + ' ' + (x + 6) + ',' + (open ? (y - 12) : (y - 8)) + (open ? '' : ' L' + (x + 6) + ',' + (y - 2)) }, s);
    },
    check: function (p, x, y) {
      var s = g({ 'class': 'sym-check' }, p);
      el('circle', { cx: x, cy: y, r: 11 }, s);
      el('path', { d: 'M' + (x - 5) + ',' + y + ' L' + (x - 1) + ',' + (y + 4) + ' L' + (x + 6) + ',' + (y - 5) }, s);
    },
    globe: function (p, x, y) {
      var s = g({ 'class': 'sym-globe' }, p);
      el('circle', { cx: x, cy: y, r: 9 }, s);
      el('path', { d: 'M' + (x - 9) + ',' + y + ' L' + (x + 9) + ',' + y + ' M' + x + ',' + (y - 9) + ' C' + (x - 6) + ',' + (y - 4) + ' ' + (x - 6) + ',' + (y + 4) + ' ' + x + ',' + (y + 9) + ' M' + x + ',' + (y - 9) + ' C' + (x + 6) + ',' + (y - 4) + ' ' + (x + 6) + ',' + (y + 4) + ' ' + x + ',' + (y + 9) }, s);
    },
    warn: function (p, x, y) {
      var s = g({ 'class': 'sym-warn' }, p);
      el('path', { d: 'M' + x + ',' + (y - 9) + ' L' + (x + 9) + ',' + (y + 7) + ' L' + (x - 9) + ',' + (y + 7) + ' Z' }, s);
      el('path', { 'class': 'in', d: 'M' + x + ',' + (y - 3) + ' L' + x + ',' + (y + 2) + ' M' + x + ',' + (y + 4.5) + ' L' + x + ',' + (y + 5) }, s);
    }
  };

  /* ---- icons: components that are not plain boxes. Each fits its w x h box ---- */
  var ICON = {
    cloud: function (p, n) {
      var x0 = n.x - n.w / 2, y0 = n.y - n.h / 2, sx = n.w / 400, sy = n.h / 116;
      var d = 'M50,104 C0,104 0,48 52,46 C60,8 130,0 160,30 C190,-6 280,-2 292,38 C340,26 380,56 362,84 C400,90 398,116 370,116 L68,116 C56,116 50,110 50,104 Z';
      el('path', { d: d, transform: 'translate(' + x0 + ',' + y0 + ') scale(' + sx + ',' + sy + ')' }, p);
      txt(p, n.x, n.y + 14, n.label || '', 'ilabel big');
    },
    users: function (p, n) {
      [[-15, 8], [15, 8], [0, -9]].forEach(function (c) {
        var x = n.x + c[0], y = n.y + c[1] - 8;
        el('circle', { cx: x, cy: y - 12, r: 8 }, p);
        el('path', { d: 'M' + (x - 13) + ',' + (y + 14) + ' C' + (x - 13) + ',' + (y - 2) + ' ' + (x + 13) + ',' + (y - 2) + ' ' + (x + 13) + ',' + (y + 14) }, p);
      });
      txt(p, n.x, n.y + n.h / 2 - 4, n.label || '', 'ilabel');
    },
    person: function (p, n) {
      el('circle', { cx: n.x, cy: n.y - 14, r: 7 }, p);
      el('path', { d: 'M' + (n.x - 11) + ',' + (n.y + 8) + ' C' + (n.x - 11) + ',' + (n.y - 5) + ' ' + (n.x + 11) + ',' + (n.y - 5) + ' ' + (n.x + 11) + ',' + (n.y + 8) + ' Z' }, p);
      txt(p, n.x, n.y + n.h / 2 + 2, n.label || '', 'ilabel');
    },
    shield: function (p, n) {
      var x = n.x, t = n.y - n.h / 2, hw = n.w / 2;
      el('path', { d: 'M' + x + ',' + t + ' L' + (x + hw) + ',' + (t + 8) + ' L' + (x + hw) + ',' + (t + 28) + ' C' + (x + hw) + ',' + (t + 42) + ' ' + (x + 12) + ',' + (t + 50) + ' ' + x + ',' + (t + 56) + ' C' + (x - 12) + ',' + (t + 50) + ' ' + (x - hw) + ',' + (t + 42) + ' ' + (x - hw) + ',' + (t + 28) + ' L' + (x - hw) + ',' + (t + 8) + ' Z' }, p);
      txt(p, n.x, n.y + n.h / 2 + 18, n.label || '', 'ilabel');
    },
    rack: function (p, n) {
      var count = n.count || 12, gap = 3.5, wd = (n.w - gap * (count - 1)) / count;
      for (var i = 0; i < count; i++) el('rect', { x: n.x - n.w / 2 + i * (wd + gap), y: n.y - 8, width: wd, height: 16, rx: 2 }, p);
      txt(p, n.x, n.y + n.h / 2 + 18, n.label || '', 'ilabel');
    },
    db: function (p, n) {
      var x0 = n.x - n.w / 2, x1 = n.x + n.w / 2, t = n.y - n.h / 2 + 8, b = n.y + n.h / 2 - 8, ry = 8;
      el('path', { d: 'M' + x0 + ',' + t + ' L' + x0 + ',' + b + ' A' + (n.w / 2) + ',' + ry + ' 0 0 0 ' + x1 + ',' + b + ' L' + x1 + ',' + t }, p);
      el('ellipse', { cx: n.x, cy: t, rx: n.w / 2, ry: ry }, p);
      txt(p, n.x, n.y + 8, n.label || '', 'ilabel');
    }
  };

  function buildWorld(root) {
    var defs = el('defs', null, root);
    var f = el('filter', { id: 'glow', x: '-200%', y: '-200%', width: '500%', height: '500%' }, defs);
    el('feGaussianBlur', { stdDeviation: '2.6', result: 'b' }, f);
    var m = el('feMerge', null, f); el('feMergeNode', { 'in': 'b' }, m); el('feMergeNode', { 'in': 'SourceGraphic' }, m);
    var pat = el('pattern', { id: 'dots', width: 24, height: 24, patternUnits: 'userSpaceOnUse' }, defs);
    el('circle', { cx: 2, cy: 2, r: 1, fill: '#16233a' }, pat);
    Object.keys(COLORS).forEach(function (c) {
      var mk = el('marker', { id: 'ar-' + c, viewBox: '0 0 10 10', refX: 9, refY: 5, markerWidth: 11, markerHeight: 11, markerUnits: 'userSpaceOnUse', orient: 'auto' }, defs);
      el('path', { d: 'M0,0 L10,5 L0,10 Z', fill: COLORS[c] }, mk);
    });
    el('rect', { x: -3000, y: -3000, width: 9000, height: 9000, fill: 'url(#dots)' }, root);

    var w = g({ 'class': 'world' }, root);
    var api = { el: el, g: g, txt: txt, sym: SYM, colors: COLORS, routes: window.ROUTES, world: w, defs: defs, vis: vis };

    /* frames: outer boundaries such as a datacenter or a company */
    (W.frames || []).forEach(function (fr) {
      var fg = g(vis(fr, 'frame' + (fr.tone ? ' tone-' + fr.tone : '')), w);
      el('rect', { x: fr.x, y: fr.y, width: fr.w, height: fr.h, rx: 18 }, fg);
      if (fr.label) txt(fg, fr.x + fr.w - 15, fr.y - 10, fr.label, '', { 'text-anchor': RTL ? 'end' : 'start' });
    });

    /* zones: rise like walls when their flag turns on */
    (W.zones || []).forEach(function (z) {
      var zg = g(vis(z, 'zone tone-' + (z.tone || 'blue')), w);
      el('rect', { 'class': 'wall', x: z.x, y: z.y, width: z.w, height: z.h, rx: 12 }, zg);
      if (RTL) {
        txt(zg, z.x + z.w - 12, z.y + 20, z.name || '', 'zname', { 'text-anchor': 'end' });
        if (z.label) el('text', { x: z.x + 12, y: z.y + 20, 'class': 'zlabel', 'text-anchor': 'start', direction: 'ltr' }, zg, z.label);
      } else {
        txt(zg, z.x + 12, z.y + 20, z.name || '', 'zname', { 'text-anchor': 'start' });
        if (z.label) el('text', { x: z.x + z.w - 12, y: z.y + 20, 'class': 'zlabel', 'text-anchor': 'end' }, zg, z.label);
      }
    });

    if (D.under) D.under(api);

    /* arrows */
    var lines = g({ 'class': 'lines' }, w);
    var syms = g({ 'class': 'syms' }, w);
    (W.manual || []).forEach(function (p) {
      var a = vis(p, 'ln ' + (p.c || 'gray') + (p.dash ? ' dash' : ''));
      a.d = p.d; a.id = 'p-' + p.id;
      if (p.arrow) a['marker-end'] = 'url(#ar-' + (p.c || 'gray') + ')';
      pathsById[p.id] = el('path', a, lines);
    });
    (W.rels || []).forEach(function (r) {
      var pts = window.ROUTES[r.id]; if (!pts) return;
      var d = 'M' + pts.map(function (v) { return v[0] + ',' + v[1]; }).join(' L');
      var a = vis(r, 'ln rel ' + r.c + ' draw' + (r.dash ? ' dash' : ''));
      a.d = d; a.id = 'p-' + r.id; a.pathLength = 1;
      if (!r.plain) a['marker-end'] = 'url(#ar-' + r.c + ')';
      pathsById[r.id] = el('path', a, lines);
      var mid = midOf(pts);
      if (r.gate) {
        var gp = gateOf(pts);
        if (gp) SYM.gate(g(vis(r, 'gate'), syms), gp[0], gp[1]);
      }
      if (r.sym) {
        var sg = g(vis(r, 'relsym'), syms), at = r.symAt || mid.p;
        if (r.sym === 'diode') SYM.diode(sg, at[0], at[1], Math.atan2(mid.d[1], mid.d[0]) * 180 / Math.PI, r.c);
        else SYM[r.sym](sg, at[0], at[1]);
      }
    });

    /* boxes */
    var nodes = g({ 'class': 'nodes' }, w);
    (W.nodes || []).forEach(function (n) {
      var ng = g(vis(n, 'node tone-' + (n.tone || 'base')), nodes);
      ng.id = 'n-' + n.id;
      el('rect', { 'class': 'box', x: n.x - n.w / 2, y: n.y - n.h / 2, width: n.w, height: n.h, rx: 10 }, ng);
      if (n.titleTop) {
        txt(ng, n.x, n.y - n.h / 2 + 22, n.t, 't');
        if (n.s) txt(ng, n.x, n.y + 10, n.s, 's', n.sNf ? { 'data-nf': n.sNf } : null);
      } else if (n.s) {
        txt(ng, n.x, n.y - 3, n.t, 't');
        txt(ng, n.x, n.y + 16, n.s, 's');
      } else {
        txt(ng, n.x, n.y + 5, n.t, 't');
      }
      nodesById[n.id] = ng;
      (n.badges || []).forEach(function (b, i) {
        var bx = (RTL ? n.x + n.w / 2 - 4 - i * 22 : n.x - n.w / 2 + 4 + i * 22), by = n.y - n.h / 2 + 4;
        SYM[b.sym || 'warn'](g(vis(b, 'badge tone-' + (b.tone || 'red')), nodes), bx, by);
      });
    });

    /* icons */
    var icons = g({ 'class': 'icons' }, w);
    (W.icons || []).forEach(function (n) {
      var ig = g(vis(n, 'icon ' + n.type + ' tone-' + (n.tone || 'base')), icons);
      ig.id = 'n-' + n.id;
      ICON[n.type](ig, n);
      nodesById[n.id] = ig;
    });

    /* free marks */
    var marks = g({ 'class': 'marks' }, w);
    (W.marks || []).forEach(function (mk) {
      var mg = g(vis(mk, 'mark tone-' + (mk.tone || 'red')), marks);
      if (mk.type === 'pill') {
        var pw = mk.w || 24 + mk.t.length * 7.5;
        el('rect', { x: mk.x - pw / 2, y: mk.y - 11, width: pw, height: 22, rx: 11, 'class': 'pill' }, mg);
        txt(mg, mk.x, mk.y + 4.5, mk.t, 'pilltext');
      } else if (mk.type === 'dashrect') {
        el('rect', { x: mk.x, y: mk.y, width: mk.w, height: mk.h, rx: 14, 'class': 'dashrect' }, mg);
      } else if (mk.type === 'shelf') {
        el('rect', { x: mk.x, y: mk.y, width: mk.w, height: mk.h, rx: 8, 'class': 'shelf' }, mg);
        txt(mg, RTL ? mk.x + mk.w - 12 : mk.x + 12, mk.y + mk.h / 2 + 5, mk.t, 'shelftext', { 'text-anchor': RTL ? 'end' : 'start' });
      } else if (mk.type === 'token') {
        el('rect', { x: mk.x - 11, y: mk.y - 11, width: 22, height: 22, rx: 4, 'class': 'tokenmark', filter: 'url(#glow)' }, mg);
      } else if (mk.type === 'lockopen') SYM.lock(mg, mk.x, mk.y, true);
      else SYM[mk.type](mg, mk.x, mk.y, mk.r);
      if (mk.move) mg.style.setProperty('--mx', mk.move[0] + 'px'), mg.style.setProperty('--my', mk.move[1] + 'px'), mg.setAttribute('data-move', mk.moveFlag);
    });

    /* side panels: a checklist that fills in, with an optional reject line */
    (W.panels || []).forEach(function (pn) { buildPanel(w, pn); });

    if (D.custom) D.custom(api);

    /* tags */
    var tl = g({ 'class': 'tags' }, w);
    (W.tags || []).forEach(function (t) {
      var tg = g({ 'class': 'tag ' + (t.c || 'blue') }, tl);
      tg.id = 't-' + t.id;
      var tt = el('text', { x: t.x, y: t.y + 4.5, 'text-anchor': 'middle' }, tg, t.t);
      tg._def = t; tg._text = tt;
    });

    particleLayer = g({ 'class': 'particles' }, w);
    noteLayer = g({ 'class': 'notes' }, w);
    return w;
  }

  function buildPanel(w, pn) {
    var b0 = g(vis(pn, 'panel'), w);
    if (pn.leader) el('path', { d: pn.leader, 'class': 'leader' }, b0);
    el('rect', { 'class': 'pbox', x: pn.x, y: pn.y, width: pn.w, height: pn.h, rx: 14 }, b0);
    var right = pn.x + pn.w - 15, left = pn.x + 20;
    txt(b0, RTL ? right : left, pn.y + 26, pn.title, 'ptitle', { 'text-anchor': RTL ? 'end' : 'start' });
    (pn.rows || []).forEach(function (r, i) {
      var y = pn.y + 62 + i * 38;
      var rg = g({ 'class': 'row' }, b0);
      var cx = RTL ? right - 10 : left + 10;
      el('circle', { cx: cx, cy: y - 4, r: 10 }, rg);
      txt(rg, RTL ? cx - 20 : cx + 20, y, r.v, '', { 'text-anchor': RTL ? 'end' : 'start' });
      if (r.k) el('text', { x: RTL ? left : right, y: y, 'class': 'k', 'text-anchor': RTL ? 'start' : 'end', direction: 'ltr' }, rg, r.k);
      var tk = g({ 'class': 'tick', 'data-f': pn.tickFlag || pn.f, style: 'transition-delay:' + (0.35 * i) + 's' }, b0);
      el('path', { d: 'M' + (cx - 6) + ',' + (y - 4) + ' L' + (cx - 1) + ',' + (y + 1) + ' L' + (cx + 7) + ',' + (y - 9) }, tk);
    });
    if (pn.reject) {
      var ry = pn.y + pn.h - 68;
      var rj = g({ 'class': 'rej', 'data-f': pn.reject.f }, b0);
      el('rect', { x: pn.x + 15, y: ry, width: pn.w - 30, height: 56, rx: 10 }, rj);
      var xx = RTL ? right - 14 : left + 14;
      el('path', { d: 'M' + (xx - 7) + ',' + (ry + 14) + ' L' + (xx + 7) + ',' + (ry + 28) + ' M' + (xx + 7) + ',' + (ry + 14) + ' L' + (xx - 7) + ',' + (ry + 28) }, rj);
      txt(rj, RTL ? xx - 20 : xx + 20, ry + 24, pn.reject.title, '', { 'text-anchor': RTL ? 'end' : 'start' });
      if (pn.reject.sub) txt(rj, RTL ? xx - 20 : xx + 20, ry + 45, pn.reject.sub, 'sub', { 'text-anchor': RTL ? 'end' : 'start' });
    }
  }

  /* tag backgrounds need the text width, so size them after fonts load */
  function sizeTags(root) {
    root.querySelectorAll('.tag').forEach(function (tg) {
      var t = tg.querySelector('text');
      var old = tg.querySelector('rect'); if (old) old.remove();
      var bb = t.getBBox();
      tg.insertBefore(el('rect', { x: bb.x - 10, y: bb.y - 4, width: bb.width + 20, height: bb.height + 8, rx: (bb.height + 8) / 2 }), t);
    });
  }

  /* ------------------------------------------------------------------ */
  /* state: every beat adds or removes flags. State is recomputed from   */
  /* the start, so going back is always exact.                           */
  /* ------------------------------------------------------------------ */

  var BEATS = [];
  SC.forEach(function (s, si) { s.beats.forEach(function (b, bi) { BEATS.push({ s: si, b: bi }); }); });

  function flagsAt(idx) {
    var f = new Set();
    for (var i = 0; i <= idx; i++) {
      var b = SC[BEATS[i].s].beats[BEATS[i].b];
      (b.off || []).forEach(function (x) { f.delete(x); });
      (b.on || []).forEach(function (x) { f.add(x); });
    }
    return f;
  }
  function tagScene(d, si) { return Array.isArray(d.s) ? d.s.indexOf(si) >= 0 : d.s === si; }

  function applyFlags(root, flags, sceneIdx, withFocus) {
    root.querySelectorAll('[data-f],[data-nf]').forEach(function (e) {
      var fv = e.getAttribute('data-f'), nf = e.getAttribute('data-nf');
      e.classList.toggle('on', (!fv || flags.has(fv)) && !(nf && flags.has(nf)));
    });
    root.querySelectorAll('[data-move]').forEach(function (e) { e.classList.toggle('moved', flags.has(e.getAttribute('data-move'))); });
    root.querySelectorAll('.tag').forEach(function (tg) {
      var d = tg._def || {};
      tg.classList.toggle('on', sceneIdx !== null && tagScene(d, sceneIdx) && flags.has(d.f));
    });
    var focus = withFocus && SC[sceneIdx] && SC[sceneIdx].focus;
    root.querySelectorAll('[data-k]').forEach(function (e) {
      e.classList.toggle('dim', !!focus && focus.indexOf(e.getAttribute('data-k')) < 0);
    });
    var cls = (root.getAttribute('class') || '').split(' ').filter(function (c) { return c && c.indexOf('f-') !== 0; });
    flags.forEach(function (x) { cls.push('f-' + x); });
    root.setAttribute('class', cls.join(' '));
  }

  /* ------------------------------------------------------------------ */
  /* camera: viewBox eased between scenes                                */
  /* ------------------------------------------------------------------ */

  var cam = [0, 0, WW, WH], camAnim = null;
  function ease(t) { return t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; }
  function setVB(v) { svg.setAttribute('viewBox', v.map(function (n) { return n.toFixed(1); }).join(' ')); }
  function moveCam(target, instant) {
    target = target || [0, 0, WW, WH];
    if (instant) { cam = target.slice(); setVB(cam); return; }
    var from = cam.slice(), t0 = performance.now(), dur = 1500;
    if (camAnim) cancelAnimationFrame(camAnim);
    (function step(now) {
      var t = Math.min(1, (now - t0) / dur), k = ease(t);
      cam = from.map(function (v, i) { return v + (target[i] - v) * k; });
      setVB(cam);
      if (t < 1) camAnim = requestAnimationFrame(step);
    })(t0);
  }

  /* ------------------------------------------------------------------ */
  /* particles on arrows                                                 */
  /* ------------------------------------------------------------------ */

  var FLOWS = D.flows || [];
  var parts = [], flowState = FLOWS.map(function () { return { last: 0, i: 0 }; });
  var curFlags = new Set(), curScene = 0;

  function spawn(path, color, dur, opt) {
    if (!path) return;
    var c = el('circle', { r: 3.6, fill: COLORS[color] || color, 'class': 'pt' }, particleLayer);
    parts.push({ el: c, path: path, len: path.getTotalLength(), t0: performance.now(), dur: dur, rev: opt.rev, lose: opt.lose && Math.random() < opt.lose ? .35 + Math.random() * .3 : 0, burst: opt.burst, cut: opt.cut, color: color, next: opt.next });
  }
  function burst(x, y, color) {
    var c = el('circle', { cx: x, cy: y, r: 4, 'class': 'burst', stroke: COLORS[color] || color }, particleLayer);
    var t0 = performance.now();
    (function step(now) {
      var t = (now - t0) / 700;
      if (t >= 1) { c.remove(); return; }
      c.setAttribute('r', 4 + 22 * t); c.setAttribute('opacity', 1 - t);
      requestAnimationFrame(step);
    })(t0);
  }
  function inScene(fl) { return !fl.sc || fl.sc.indexOf(curScene) >= 0; }

  function tick(now) {
    FLOWS.forEach(function (fl, i) {
      if (!curFlags.has(fl.f) || !inScene(fl)) return;
      var st = flowState[i];
      if (!st.start) st.start = now;
      if (fl.delay && now - st.start < fl.delay) return;
      if (now - st.last < (fl.every || 800)) return;
      st.last = now;
      if (fl.chain) {
        var segs = fl.p.map(function (id) { return pathsById[id]; });
        spawn(segs[0], fl.c, fl.dur || 1500, { rev: fl.rev, next: segs.slice(1) });
      } else {
        spawn(pathsById[fl.p[st.i++ % fl.p.length]], fl.c, fl.dur || 1500, { rev: fl.rev, lose: fl.lose, burst: fl.burst, cut: fl.cut });
      }
    });
    for (var i = parts.length - 1; i >= 0; i--) {
      var p = parts[i], t = (now - p.t0) / p.dur;
      var pos = p.path.getPointAtLength(p.len * (p.rev ? 1 - Math.min(t, 1) : Math.min(t, 1)));
      p.el.setAttribute('cx', pos.x); p.el.setAttribute('cy', pos.y);
      if (p.lose && t > p.lose) p.el.setAttribute('opacity', Math.max(0, 1 - (t - p.lose) * 8));
      if (p.cut && t >= p.cut) { burst(pos.x, pos.y, p.color); p.el.remove(); parts.splice(i, 1); continue; }
      if (t >= 1) {
        if (p.burst) burst(pos.x, pos.y, p.color);
        if (p.next && p.next.length) spawn(p.next[0], p.color, p.dur, { rev: p.rev, next: p.next.slice(1) });
        p.el.remove(); parts.splice(i, 1);
      }
    }
    tourTick(now);
    requestAnimationFrame(tick);
  }
  function clearParticles() {
    parts.forEach(function (p) { p.el.remove(); }); parts = [];
    flowState.forEach(function (s) { s.last = 0; s.start = 0; });
  }

  /* tours: one square token that follows a chain of arrows and lights each component it reaches */
  var TOURS = (D.tours || []).map(function (t) {
    var way = [];
    t.hops.forEach(function (h) {
      var pts = window.ROUTES[h[0]] || [];
      pts.forEach(function (v, i) { way.push([v[0], v[1], i === pts.length - 1 ? h[1] : null]); });
    });
    return { f: t.f, sc: t.sc, way: way, c: t.c || 'green', tok: null };
  });
  function tourTick(now) {
    TOURS.forEach(function (T) {
      var active = curFlags.has(T.f) && (!T.sc || T.sc.indexOf(curScene) >= 0);
      if (!active) { if (T.tok) { T.tok.el.remove(); T.tok = null; } return; }
      if (!T.tok) T.tok = { el: el('rect', { width: 18, height: 18, rx: 4, fill: COLORS[T.c], 'class': 'pt' }, particleLayer), seg: 0, t0: now, wait: 0 };
      var tk = T.tok, a = T.way[tk.seg], b = T.way[tk.seg + 1];
      if (!b) { if (now - tk.t0 > 1400) { tk.seg = 0; tk.t0 = now; } return; }
      var dist = Math.hypot(b[0] - a[0], b[1] - a[1]), dur = Math.max(380, dist / 0.42);
      var t = Math.max(0, Math.min(1, (now - tk.t0 - tk.wait) / dur)), k = ease(t);
      tk.el.setAttribute('x', a[0] + (b[0] - a[0]) * k - 9); tk.el.setAttribute('y', a[1] + (b[1] - a[1]) * k - 9);
      if (t >= 1) {
        if (b[2] && nodesById[b[2]]) {
          var n = nodesById[b[2]]; n.classList.add('lit');
          setTimeout(function () { n.classList.remove('lit'); }, 900);
        }
        tk.seg++; tk.t0 = now; tk.wait = b[2] ? 260 : 0;
      }
    });
  }

  /* ------------------------------------------------------------------ */
  /* "!" notes and popover (Floating UI)                                 */
  /* ------------------------------------------------------------------ */

  var pop = document.getElementById('pop'), activeIc = null;

  function renderNotes(si, bi) {
    noteLayer.innerHTML = '';
    (SC[si].notes || []).forEach(function (n) {
      var ic = g({ 'class': 'note-ic' + (bi >= (n.from || 0) ? ' on' : ''), transform: 'translate(' + n.x + ',' + n.y + ')' }, noteLayer);
      el('circle', { 'class': 'hit', r: 16 }, ic);
      el('circle', { 'class': 'dot', r: 9 }, ic);
      el('text', { x: 0, y: 4.2, 'text-anchor': 'middle' }, ic, '!');
      ic.addEventListener('click', function (ev) { ev.stopPropagation(); openPop(ic, n, si); });
    });
  }
  /* glossary: terms explained at the end of a popover. Each term is explained in the notes of the
     first scene whose popovers mention it, and again wherever a note lists it in n.terms */
  function termsIn(n) {
    var parts = [n.title].concat(n.note || [], n.tech || [], n.arch || [], n.risk || [], n.terms || []);
    (n.table || []).forEach(function (r) { parts = parts.concat(r); });
    var text = parts.join(' ');
    return (D.glossary || []).filter(function (e) {
      return /^[\x00-\x7f]+$/.test(e[0])
        ? new RegExp('(^|[^A-Za-z0-9_-])' + e[0].replace(/[.*+?^${}()|[\]\\\/]/g, '\\$&') + '($|[^A-Za-z0-9_-])').test(text)
        : text.indexOf(e[0]) >= 0;
    });
  }
  var HOME = {};
  SC.forEach(function (s, si) {
    (s.notes || []).forEach(function (n) { termsIn(n).forEach(function (e) { if (HOME[e[2]] === undefined) HOME[e[2]] = si; }); });
  });
  function glossFor(n, si) {
    var extra = termsIn({ title: '', terms: n.terms || [] }).map(function (e) { return e[2]; }), seen = {};
    return termsIn(n).filter(function (e) {
      if (seen[e[2]] || (HOME[e[2]] !== si && extra.indexOf(e[2]) < 0)) return false;
      seen[e[2]] = 1;
      return true;
    });
  }
  function li(arr) { return '<ul>' + arr.map(function (s) { return '<li>' + s + '</li>'; }).join('') + '</ul>'; }
  function openPop(ic, n, si) {
    if (activeIc === ic) { closePop(); return; }
    closePop();
    activeIc = ic; ic.classList.add('active');
    var h = '';
    if (n.table) {
      h += '<table><tr>' + (n.tableHead || L.tableHead).map(function (c) { return '<th>' + c + '</th>'; }).join('') + '</tr>' + n.table.map(function (r) {
        return '<tr>' + r.map(function (c) { return '<td>' + c + '</td>'; }).join('') + '</tr>';
      }).join('') + '</table>';
    }
    var riskHtml = n.risk ? '<div class="sec r"><b>' + (n.riskTitle || L.risk) + '</b>' + li(n.risk) + '</div>' : '';
    if (n.note) h += '<div class="sec"><b>' + L.note + '</b>' + li(n.note) + '</div>';
    if (n.riskFirst) h += riskHtml;
    if (n.tech) h += '<div class="sec t"><b>' + L.tech + '</b>' + li(n.tech) + '</div>';
    if (n.arch) h += '<div class="sec a"><b>' + L.arch + '</b>' + li(n.arch) + '</div>';
    if (!n.riskFirst) h += riskHtml;
    var gl = glossFor(n, si);
    if (gl.length) h += '<div class="sec g"><b>' + L.gloss + '</b><ul>' + gl.map(function (e) { return '<li><span class="gt">' + e[1] + '</span> ' + e[2] + '</li>'; }).join('') + '</ul></div>';
    var AN = D.anims || window.DECK_ANIMS || {}, keys = [].concat(n.anim || []).filter(function (k) { return AN[k]; });
    if (keys.length) {
      h = '<div class="pgrid"><div class="ptext">' + h + '</div><div class="panim">' + [].concat.apply([], keys.map(function (k) { return [].concat(AN[k]()); })).map(function (a) {
        return '<figure class="anim">' + (a.title ? '<figcaption class="at">' + a.title + '</figcaption>' : '') + a.svg + (a.cap ? '<p class="ac">' + a.cap + '</p>' : '') + '</figure>';
      }).join('') + '</div></div>';
    }
    pop.innerHTML = '<button class="x" aria-label="' + L.close + '">×</button><h4>' + n.title + '</h4>' + h;
    pop.classList.toggle('wide', !!n.wide);
    pop.classList.toggle('has-anim', keys.length > 0);
    pop.querySelector('.x').addEventListener('click', function (e) { e.stopPropagation(); closePop(); });
    if (keys.length) {
      var pw = pop.offsetWidth, ph = pop.offsetHeight;
      pop.style.left = Math.max(12, (innerWidth - pw) / 2) + 'px';
      pop.style.top = Math.max(12, (innerHeight - ph) / 2) + 'px';
      pop.classList.add('show');
      return;
    }
    var FU = window.FloatingUIDOM;
    FU.computePosition(ic.querySelector('.dot'), pop, {
      placement: RTL ? 'left' : 'right',
      middleware: [FU.offset(12), FU.flip({ fallbackPlacements: [RTL ? 'right' : 'left', 'bottom', 'top'] }), FU.shift({ padding: 14 })]
    }).then(function (r) { pop.style.left = r.x + 'px'; pop.style.top = r.y + 'px'; pop.classList.add('show'); });
  }
  function closePop() {
    pop.classList.remove('show');
    if (activeIc) activeIc.classList.remove('active');
    activeIc = null;
  }
  pop.addEventListener('click', function (e) { e.stopPropagation(); });

  /* ------------------------------------------------------------------ */
  /* header, footer, overlays                                            */
  /* ------------------------------------------------------------------ */

  document.title = M.title || '';
  document.documentElement.lang = M.lang || 'fa';
  document.documentElement.dir = RTL ? 'rtl' : 'ltr';
  document.querySelector('#ov-title .big').textContent = M.title || '';
  document.querySelector('#ov-title .sub').textContent = M.subtitle || '';
  document.querySelector('#ov-title .meta').textContent = M.meta || '';
  document.querySelector('#ov-title .hint').textContent = L.hint;
  document.querySelector('.brand').innerHTML = (M.brand || []).join('<br>');

  var hdr = document.getElementById('hdr'), kick = document.getElementById('kick'), h1 = document.getElementById('h1'), lede = document.getElementById('lede');
  var foot = document.getElementById('chips'), presenter = document.getElementById('presenter');

  SC.forEach(function (s, i) {
    var b = document.createElement('button');
    b.className = 'chip-s';
    b.innerHTML = s.short + '<span class="beats">' + s.beats.map(function () { return '<i></i>'; }).join('') + '</span>';
    b.addEventListener('click', function (e) { e.stopPropagation(); go(firstBeatOf(i)); });
    foot.appendChild(b);
  });
  function firstBeatOf(si) { for (var i = 0; i < BEATS.length; i++) if (BEATS[i].s === si) return i; return 0; }

  var shownScene = -1;
  function setHeader(si) {
    var s = SC[si];
    if (shownScene === si) return;
    shownScene = si;
    hdr.classList.add('out');
    setTimeout(function () {
      kick.textContent = si === 0 ? '' : fill(L.part, { n: num(si), t: num(SC.length - 1) });
      h1.textContent = s.title || '';
      lede.textContent = s.text || '';
      hdr.style.visibility = s.overlay === 'title' ? 'hidden' : 'visible';
      hdr.classList.remove('out');
    }, 380);
  }
  function updateFooter(idx) {
    var cur = BEATS[idx];
    foot.querySelectorAll('.chip-s').forEach(function (c, i) {
      c.classList.toggle('cur', i === cur.s);
      c.classList.toggle('done', i < cur.s);
      c.querySelectorAll('.beats i').forEach(function (d, j) { d.classList.toggle('on', i === cur.s && j <= cur.b); });
    });
    presenter.textContent = SC[cur.s].presenter || '';
  }

  /* compare overlay: the map at the end of two scenes, with a before/after slider */
  var CMP = D.compare;
  function buildCompare() {
    if (!CMP) return;
    var v = document.getElementById('cmp-view');
    v.querySelectorAll('svg').forEach(function (s) { s.remove(); });
    function snap(endScene, cls) {
      var idx = firstBeatOf(endScene) + SC[endScene].beats.length - 1;
      var s = document.createElementNS(NS, 'svg');
      s.setAttribute('viewBox', (CMP.cam || [0, 0, WW, WH]).join(' '));
      s.setAttribute('preserveAspectRatio', 'xMidYMid meet');
      s.setAttribute('class', cls + ' static');
      var src = svg.cloneNode(true);
      while (src.firstChild) s.appendChild(src.firstChild);
      s.querySelectorAll('.particles,.notes,.tags').forEach(function (x) { x.innerHTML = ''; });
      s.querySelectorAll('[id]').forEach(function (x) { if (x.id !== 'glow' && x.id !== 'dots' && x.id.indexOf('ar-') !== 0) x.removeAttribute('id'); });
      applyFlags(s, flagsAt(idx), null, false);
      return s;
    }
    var before = snap(CMP.before, 'before'), after = snap(CMP.after, 'after');
    var handle = document.getElementById('cmp-handle');
    v.insertBefore(after, handle); v.insertBefore(before, after);
  }
  (function slider() {
    var v = document.getElementById('cmp-view'), drag = false;
    function set(e) {
      var r = v.getBoundingClientRect();
      v.style.setProperty('--cut', (Math.max(0, Math.min(1, (e.clientX - r.left) / r.width)) * 100).toFixed(1) + '%');
    }
    v.addEventListener('pointerdown', function (e) { e.stopPropagation(); drag = true; v.setPointerCapture(e.pointerId); set(e); });
    v.addEventListener('pointermove', function (e) { if (drag) set(e); });
    v.addEventListener('pointerup', function () { drag = false; });
    v.addEventListener('click', function (e) { e.stopPropagation(); });
  })();

  function buildTables() {
    if (CMP) {
      document.querySelector('.cmp-lbl.b').textContent = CMP.labels[0];
      document.querySelector('.cmp-lbl.a').textContent = CMP.labels[1];
      document.getElementById('cmp-table').innerHTML = '<table class="grid"><tr><th>' + L.topic + '</th><th>' + CMP.labels[0] + '</th><th>' + CMP.labels[1] + '</th></tr>' + CMP.rows.map(function (r) {
        return '<tr><td>' + r[0] + '</td><td class="b">' + r[1] + '</td><td class="a">' + r[2] + '</td></tr>';
      }).join('') + '</table>';
    }
    if (D.card) {
      document.getElementById('opt-card').innerHTML = '<table class="grid">' + D.card.rows.map(function (r) {
        return '<tr>' + r.map(function (c) { return '<td>' + c + '</td>'; }).join('') + '</tr>';
      }).join('') + '</table>';
    }
    document.getElementById('cards').innerHTML = (D.decisions || []).map(function (d, i) {
      return '<div class="card" style="transition-delay:' + (0.12 * i) + 's"><div class="n">' + fill(L.decision, { n: num(i + 1) }) + '</div><h3>' + d.q + '</h3><ul>' +
        d.opts.map(function (o, j) {
          var t = Array.isArray(o) ? o[0] + '<span class="ex">' + o[1] + '</span>' : o;
          return '<li' + (j === d.rec ? ' class="rec"' : '') + '>' + (j === d.rec ? '<span class="rb">' + L.rec + '</span>' : '') + t + '</li>';
        }).join('') + '</ul>' + (d.note ? '<div class="cn">' + d.note + '</div>' : '') + '</div>';
    }).join('');
  }

  /* ------------------------------------------------------------------ */
  /* navigation                                                          */
  /* ------------------------------------------------------------------ */

  var idx = -1;
  function go(n, instant) {
    n = Math.max(0, Math.min(BEATS.length - 1, n));
    if (n === idx) return;
    var prev = idx;
    idx = n;
    var cur = BEATS[n], s = SC[cur.s];
    closePop();
    var sceneChanged = prev < 0 || BEATS[prev].s !== cur.s;
    curFlags = flagsAt(n);
    curScene = cur.s;
    if (sceneChanged || n < prev) clearParticles();
    applyFlags(svg, curFlags, cur.s, true);
    if (sceneChanged) moveCam(s.cam, instant);
    renderNotes(cur.s, cur.b);
    setHeader(cur.s);
    updateFooter(n);
    document.getElementById('ov-title').classList.toggle('on', s.overlay === 'title');
    document.getElementById('ov-compare').classList.toggle('on', s.overlay === 'compare');
    document.getElementById('ov-decide').classList.toggle('on', s.overlay === 'decide');
    document.getElementById('opt-card').classList.toggle('on', !!D.card && curFlags.has(D.card.f));
    if (s.overlay === 'compare') buildCompare();
    if (location.hash !== '#' + n) history.replaceState(null, '', '#' + n);
  }
  function next() { go(idx + 1); }
  function prev() { go(idx - 1); }

  document.getElementById('stage').addEventListener('click', function (e) {
    if (e.target.closest('.note-ic') || e.target.closest('#pop')) return;
    if (pop.classList.contains('show')) { closePop(); return; }
    next();
  });
  document.getElementById('bprev').addEventListener('click', function (e) { e.stopPropagation(); prev(); });
  document.getElementById('bnext').addEventListener('click', function (e) { e.stopPropagation(); next(); });
  var FWD = RTL ? 'ArrowLeft' : 'ArrowRight', BACK = RTL ? 'ArrowRight' : 'ArrowLeft';
  document.addEventListener('keydown', function (e) {
    if (e.key === FWD || e.key === ' ' || e.key === 'PageDown' || e.key === 'Enter') { e.preventDefault(); next(); }
    else if (e.key === BACK || e.key === 'PageUp' || e.key === 'Backspace') { e.preventDefault(); prev(); }
    else if (e.key === 'Home') go(0);
    else if (e.key === 'End') go(BEATS.length - 1);
    else if (e.key === 'Escape') closePop();
    else if (e.key === 'n' || e.key === 'N' || e.key === 'د') presenter.classList.toggle('show');
  });
  window.addEventListener('resize', closePop);

  buildWorld(svg);
  buildTables();
  var start = parseInt((location.hash || '').slice(1), 10);
  function boot() {
    sizeTags(svg);
    go(isNaN(start) ? 0 : start, true);
    requestAnimationFrame(tick);
  }
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(boot); else boot();

  window.__deck = { go: go, beats: BEATS, get idx() { return idx; }, issues: window.ISS };
})();
