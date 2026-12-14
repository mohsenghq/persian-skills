/* Routes every relation of DECK.world with the arch-relations router (router.js) and validates
   it. Result: window.ROUTES[relId] = list of [x, y] points, from the edge of component `a` to the
   edge of component `b`. Every problem is pushed to ISS. ISS must stay empty.

   Routing groups: relations without `ctx` are routed together ("main"). Relations that share a
   `ctx` value are routed in their own group, which starts with the main arrows already placed,
   plus the extra obstacles of world.guards[ctx]. Use a ctx for alternatives that are never shown
   at the same time (option A / option B), so they can take the same corridor. */
(function (root) {
  var W = root.DECK.world;

  /* port usage per component is shared by all groups, so a later group picks free ports */
  var USAGE = {};
  function rectOf(n) { USAGE[n.id] = USAGE[n.id] || [0, 0, 0, 0]; return { x: n.x - n.w / 2, y: n.y - n.h / 2, w: n.w, h: n.h, u: USAGE[n.id] }; }
  function rectTL(n) { return { x: n.x, y: n.y, w: n.w, h: n.h, u: [0, 0, 0, 0] }; }

  function run(ctxId, comps, extra, rels, used) {
    var ctx = { id: ctxId, n: {}, o: [], e: [], used: used };
    comps.forEach(function (n) { ctx.n[n.id] = rectOf(n); ctx.o.push(ctx.n[n.id]); });
    extra.forEach(function (n) { ctx.o.push(rectTL(n)); });
    var out = {};
    rels.forEach(function (e) {
      var p = ctx.n[e.a], q = ctx.n[e.b];
      if (!p || !q) { ISS.push(ctxId + ': ' + e.id + ': unknown component ' + (!p ? e.a : e.b)); return; }
      var r = ROUTE(ctx, p, q);
      if (!r) { ISS.push(ctxId + ': ' + e.id + ': no route'); return; }
      var pts = r.pts, L = pts.length;
      if (!onB(pts[0], p)) ISS.push(ctxId + ': ' + e.id + ': start off edge');
      if (!onB(pts[L - 1], q)) ISS.push(ctxId + ': ' + e.id + ': end off edge');
      if (dv(pts[0], pts[1]).join() !== DR[r.s].join()) ISS.push(ctxId + ': ' + e.id + ': wrong exit direction');
      if (dv(pts[L - 2], pts[L - 1]).join() !== DR[r.t ^ 1].join()) ISS.push(ctxId + ': ' + e.id + ': wrong entry direction');
      for (var k = 0; k < L - 1; k++) {
        if (ctx.o.some(function (o) { return HIT(o, pts[k], pts[k + 1]); })) ISS.push(ctxId + ': ' + e.id + ': crosses a component');
        if (OVL(ctx.used, pts[k], pts[k + 1])) ISS.push(ctxId + ': ' + e.id + ': overlaps another arrow');
        MARK(ctx.used, pts[k], pts[k + 1]);
      }
      p.u[r.s]++; q.u[r.t]++;
      out[e.id] = pts;
    });
    var N = Object.keys(ctx.n);
    for (var i = 0; i < N.length; i++) for (var j = i + 1; j < N.length; j++) {
      var a = ctx.n[N[i]], b = ctx.n[N[j]];
      if (a.x < b.x + b.w && b.x < a.x + a.w && a.y < b.y + b.h && b.y < a.y + a.h) ISS.push(ctxId + ': components overlap ' + N[i] + ' / ' + N[j]);
    }
    return out;
  }

  /* components = boxes and icons, both centre based. obstacles and panels are top-left based */
  var comps = (W.nodes || []).concat(W.icons || []).concat((W.obstacles || []).filter(function (o) { return o.center; }));
  var extra = (W.obstacles || []).filter(function (o) { return !o.center; }).concat(W.panels || []);
  var groups = { main: [] };
  (W.rels || []).forEach(function (e) { var g = e.ctx || 'main'; (groups[g] = groups[g] || []).push(e); });
  var mainUsed = [];
  var all = run('main', comps, extra, groups.main, mainUsed);
  Object.keys(groups).forEach(function (g) {
    if (g === 'main') return;
    var r = run(g, comps, extra.concat((W.guards || {})[g] || []), groups[g], mainUsed.slice());
    Object.keys(r).forEach(function (k) { all[k] = r[k]; });
  });
  root.ROUTES = all;
})(typeof window !== 'undefined' ? window : globalThis);
