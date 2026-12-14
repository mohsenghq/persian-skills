/* anims.js: animated figures shown beside the text of a popover (note.anim = ['key', ...]).
   Each entry returns { title, svg, cap } or an array of them. Plain SVG + SMIL: offline, restarts
   whenever the popover opens. Helpers: an (animate), vis (show between two loop fractions),
   draw (stroke a path), tx / ltr (text), line, box, dot, poly, plen, rng, gauss.
   Keep one loop of 8 to 10 s, viewBox 320 wide, text-anchor middle (RTL safe).
   Replace the sample below with figures for this deck, or leave M empty. */
window.DECK_ANIMS = (function () {
  var B = '#5aa9ff', V = '#b48cff', G = '#36d99a', A = '#f4b545', R = '#ff5468', I = '#e6eefb', I2 = '#8fa3c0', L = '#2a3d5e';
  function r(n) { return Math.round(n * 1000) / 1000; }
  function svg(body, h, id) {
    return '<svg viewBox="0 0 320 ' + (h || 180) + '" xmlns="http://www.w3.org/2000/svg">' +
      '<defs><marker id="ah' + id + '" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="6" markerHeight="6" orient="auto"><path d="M0,0 L8,4 L0,8 Z" fill="' + I2 + '"/></marker></defs>' + body + '</svg>';
  }
  function an(attr, vals, kt, T, extra) {
    return '<animate attributeName="' + attr + '" values="' + vals + '" keyTimes="' + kt + '" dur="' + T + 's" repeatCount="indefinite"' + (extra || '') + '/>';
  }
  function vis(t0, t1, T) {
    t0 = Math.max(t0, .01); t1 = Math.min(t1, .95);
    return an('opacity', '0;0;1;1;0;0', '0;' + r(t0) + ';' + r(t0 + .02) + ';' + r(t1) + ';' + r(t1 + .02) + ';1', T);
  }
  function draw(len, t0, t1, T) {
    return an('stroke-dashoffset', len + ';' + len + ';0;0;' + len, '0;' + r(Math.max(t0, .01)) + ';' + r(t1) + ';.96;1', T);
  }
  function tx(x, y, s, size, fill, extra) {
    return '<text x="' + x + '" y="' + y + '" font-size="' + (size || 10) + '" fill="' + (fill || I2) + '" text-anchor="middle"' + (extra || '') + '>' + s + '</text>';
  }
  function ltr(x, y, s, size, fill, extra) { return tx(x, y, s, size, fill, ' direction="ltr"' + (extra || '')); }
  function line(x1, y1, x2, y2, c, w, extra) {
    return '<line x1="' + x1 + '" y1="' + y1 + '" x2="' + x2 + '" y2="' + y2 + '" stroke="' + c + '" stroke-width="' + (w || 1.4) + '"' + (extra || '') + '/>';
  }
  function box(x, y, w, h, c, label, extra, size) {
    return '<rect x="' + x + '" y="' + y + '" width="' + w + '" height="' + h + '" rx="5" fill="#0f1d33" stroke="' + c + '" stroke-width="1.3"' + (extra || '') + '/>' +
      (label ? ltr(x + w / 2, y + h / 2 + 3.5, label, size || 9.5, I) : '');
  }
  function poly(pts) { return pts.map(function (p) { return r(p[0]) + ',' + r(p[1]); }).join(' '); }
  function plen(pts) { var s = 0; for (var i = 1; i < pts.length; i++) s += Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]); return Math.ceil(s) + 2; }
  function rng(seed) { return function () { seed = (seed * 16807) % 2147483647; return (seed - 1) / 2147483646; }; }
  function gauss(rn) { return Math.sqrt(-2 * Math.log(rn() + 1e-9)) * Math.cos(2 * Math.PI * rn()); }
  function dot(x, y, rad, c, extra, inner) { return '<circle cx="' + r(x) + '" cy="' + r(y) + '" r="' + rad + '" fill="' + c + '"' + (extra || '') + '>' + (inner || '') + '</circle>'; }

  var M = {};

  function series() {
    var rn = rng(21), v = [];
    for (var i = 0; i < 40; i++) v.push((i < 22 ? 0 : 1.1) + gauss(rn) * .9);
    return v;
  }
  M.ewma = function () {
    var T = 9, v = series(), X = function (i) { return 15 + i * 7.3; }, Y = function (y) { return 95 - y * 18; }, b = '';
    b += line(15, Y(1.1), 305, Y(1.1), R, 1, ' stroke-dasharray="4 3"') + ltr(300, Y(1.1) - 4, 'UCL', 9, R) + line(15, Y(0), 305, Y(0), L, 1);
    v.forEach(function (y, i) { b += dot(X(i), Y(y), 2, I2); });
    var z = 0, pts = [], alarm = -1;
    v.forEach(function (y, i) { z = .2 * y + .8 * z; pts.push([X(i), Y(z)]); if (alarm < 0 && z > 1.1) alarm = i; });
    var len = plen(pts);
    b += '<polyline points="' + poly(pts) + '" fill="none" stroke="' + B + '" stroke-width="2" stroke-dasharray="' + len + '">' + draw(len, .05, .8, T) + '</polyline>';
    if (alarm >= 0) {
      var ta = .05 + .75 * alarm / 39;
      b += '<circle cx="' + X(alarm) + '" cy="' + Y(1.1) + '" r="7" fill="none" stroke="' + R + '" stroke-width="2" opacity="0">' + vis(ta, .95, T) + '</circle>';
    }
    b += line(X(22), 20, X(22), 140, A, 1, ' stroke-dasharray="2 3"') + tx(X(22), 152, 'شروع رانش', 9, A);
    b += ltr(110, 170, 'z(t) = λ·x(t) + (1 − λ)·z(t−1)', 10, I);
    return { title: 'EWMA', svg: svg(b, 178, 'ewm'),
      cap: 'میانگین متحرک نمایی به نمونه تازه وزن λ و به گذشته وزن باقیمانده را می‌دهد. نویز صاف می‌شود و رانش کوچک ولی پایدار پس از چند نمونه از حد کنترل UCL عبور می‌کند.' };
  };
  return M;
})();
