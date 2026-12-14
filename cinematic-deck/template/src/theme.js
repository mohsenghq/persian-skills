(function () {
  var root = document.documentElement, KEY = 'deck-theme';
  var q = (location.search.match(/[?&]theme=(light|dark)/) || [])[1];
  var saved = null; try { saved = localStorage.getItem(KEY); } catch (e) {}
  if ((q || saved) === 'light') root.classList.add('light');
  function set(light) {
    root.classList.toggle('light', light);
    try { localStorage.setItem(KEY, light ? 'light' : 'dark'); } catch (e) {}
    document.dispatchEvent(new CustomEvent('deck:theme', { detail: light ? 'light' : 'dark' }));
  }
  function toggle() { set(!root.classList.contains('light')); }
  window.deckTheme = { set: set, toggle: toggle };
  document.addEventListener('keydown', function (e) {
    if ((e.key === 't' || e.key === 'T' || e.key === 'ف') && !e.ctrlKey && !e.metaKey && !e.altKey && !/input|textarea/i.test(e.target.tagName)) toggle();
  });
  document.addEventListener('DOMContentLoaded', function () {
    var prev = document.getElementById('bprev'), b = document.createElement('button');
    b.className = 'navb'; b.id = 'themeb'; b.title = 'روشن یا تیره (T)';
    b.innerHTML = '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round">' +
      '<g class="sun"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></g>' +
      '<path class="moon" d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5z"/></svg>';
    b.addEventListener('click', function (e) { e.stopPropagation(); toggle(); b.blur(); });
    if (prev && prev.parentNode) prev.parentNode.insertBefore(b, prev);
    else { b.style.cssText = 'position:fixed;left:12px;bottom:12px;z-index:30'; document.body.appendChild(b); }
  });
})();
