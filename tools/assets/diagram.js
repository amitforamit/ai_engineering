/* Zoomable, pannable, full-screen Mermaid diagrams.
 * Toolbar: − / + / reset / full screen. Drag to pan. Ctrl+scroll zooms (plain scroll in full screen).
 * Double-click resets. Keys in full screen: + − 0, Esc to exit. */
(function () {
  'use strict';
  var MIN = 0.2, MAX = 8, STEP = 1.25;

  function btn(label, title) {
    var b = document.createElement('button');
    b.type = 'button'; b.className = 'dg-btn'; b.textContent = label; b.title = title; b.setAttribute('aria-label', title);
    return b;
  }

  function enhance(pre) {
    if (pre.closest('.dg-wrap')) return;
    var svg = pre.querySelector('svg');
    if (!svg) return;

    var wrap = document.createElement('div'); wrap.className = 'dg-wrap';
    var bar = document.createElement('div'); bar.className = 'dg-bar';
    var view = document.createElement('div'); view.className = 'dg-view';
    var stage = document.createElement('div'); stage.className = 'dg-stage';
    var zout = btn('−', 'Zoom out'), zin = btn('+', 'Zoom in'), zreset = btn('⟲', 'Reset view'), zfull = btn('⛶', 'Full screen');
    var pct = document.createElement('span'); pct.className = 'dg-pct';
    var hint = document.createElement('span'); hint.className = 'dg-hint'; hint.textContent = 'Drag to pan · Ctrl+scroll to zoom';
    [zout, pct, zin, zreset, zfull].forEach(function (x) { bar.appendChild(x); });
    bar.appendChild(hint);

    pre.parentNode.insertBefore(wrap, pre);
    stage.appendChild(pre); view.appendChild(stage);
    wrap.appendChild(bar); wrap.appendChild(view);

    var s = 1, x = 0, y = 0;
    var origStyle = svg.getAttribute('style') || '';
    var vb = svg.viewBox && svg.viewBox.baseVal;
    function naturalSize(on) {    // full screen works on the diagram's real size, not the shrunk page size
      if (on && vb && vb.width) {
        svg.style.width = vb.width + 'px'; svg.style.height = vb.height + 'px'; svg.style.maxWidth = 'none';
      } else { svg.setAttribute('style', origStyle); }
    }
    function apply() {
      stage.style.transform = 'translate(' + x + 'px,' + y + 'px) scale(' + s + ')';
      pct.textContent = Math.round(s * 100) + '%';
      view.classList.toggle('dg-zoomed', s !== 1 || x !== 0 || y !== 0);
    }
    function isFull() { return document.fullscreenElement === wrap || wrap.classList.contains('dg-max'); }
    function fit() {             // fit the diagram to the viewport (used in full screen)
      var vw = view.clientWidth, vh = view.clientHeight;
      stage.style.transform = 'none';
      var w = stage.offsetWidth, h = stage.offsetHeight;
      if (!w || !h) { s = 1; x = 0; y = 0; return apply(); }
      s = Math.max(MIN, Math.min(MAX, Math.min(vw / w, vh / h) * 0.95));
      x = (vw - w * s) / 2; y = (vh - h * s) / 2; apply();
    }
    function reset() { if (isFull()) return fit(); s = 1; x = 0; y = 0; apply(); }
    function zoomAt(factor, cx, cy) {   // keep the point under (cx, cy) fixed
      var ns = Math.max(MIN, Math.min(MAX, s * factor));
      if (cx == null) { cx = view.clientWidth / 2; cy = view.clientHeight / 2; }
      x = cx - (cx - x) * (ns / s); y = cy - (cy - y) * (ns / s); s = ns; apply();
    }

    zin.addEventListener('click', function () { zoomAt(STEP); });
    zout.addEventListener('click', function () { zoomAt(1 / STEP); });
    zreset.addEventListener('click', reset);
    view.addEventListener('dblclick', reset);
    view.addEventListener('wheel', function (e) {
      if (!(e.ctrlKey || e.metaKey || isFull())) return;     // normal scrolling keeps working on the page
      e.preventDefault();
      var r = view.getBoundingClientRect();
      zoomAt(e.deltaY < 0 ? 1.1 : 1 / 1.1, e.clientX - r.left, e.clientY - r.top);
    }, { passive: false });

    // drag to pan (mouse, pen, touch)
    var drag = null;
    view.addEventListener('pointerdown', function (e) {
      if (e.button !== 0) return;
      drag = { px: e.clientX, py: e.clientY, x: x, y: y, moved: false };
      view.setPointerCapture(e.pointerId);
    });
    view.addEventListener('pointermove', function (e) {
      if (!drag) return;
      var dx = e.clientX - drag.px, dy = e.clientY - drag.py;
      if (!drag.moved && Math.abs(dx) + Math.abs(dy) < 3) return;
      drag.moved = true; view.classList.add('dg-dragging');
      x = drag.x + dx; y = drag.y + dy; apply();
    });
    function endDrag() { drag = null; view.classList.remove('dg-dragging'); }
    view.addEventListener('pointerup', endDrag);
    view.addEventListener('pointercancel', endDrag);

    // full screen: native API, with a CSS overlay fallback
    function enterFull() {
      if (wrap.requestFullscreen) {
        wrap.requestFullscreen().catch(function () { wrap.classList.add('dg-max'); onFullChange(); });
      } else { wrap.classList.add('dg-max'); onFullChange(); }
    }
    function exitFull() {
      if (document.fullscreenElement === wrap) document.exitFullscreen();
      else { wrap.classList.remove('dg-max'); onFullChange(); }
    }
    function onFullChange() {
      var f = isFull();
      wrap.classList.toggle('dg-full', f);
      zfull.textContent = f ? '✕' : '⛶';
      zfull.title = f ? 'Exit full screen (Esc)' : 'Full screen';
      hint.textContent = f ? 'Drag to pan · scroll to zoom · + − 0 keys · Esc to exit' : 'Drag to pan · Ctrl+scroll to zoom';
      naturalSize(f);
      requestAnimationFrame(function () { if (f) fit(); else { s = 1; x = 0; y = 0; apply(); } });
    }
    zfull.addEventListener('click', function () { isFull() ? exitFull() : enterFull(); });
    document.addEventListener('fullscreenchange', function () {
      if (document.fullscreenElement === wrap || (!document.fullscreenElement && wrap.classList.contains('dg-full'))) onFullChange();
    });
    document.addEventListener('keydown', function (e) {
      if (!isFull()) return;
      if (e.key === 'Escape' && wrap.classList.contains('dg-max')) exitFull();
      else if (e.key === '+' || e.key === '=') zoomAt(STEP);
      else if (e.key === '-') zoomAt(1 / STEP);
      else if (e.key === '0') fit();
    });
    window.addEventListener('resize', function () { if (isFull()) fit(); });
    apply();
  }

  window.enhanceDiagrams = function () {
    document.querySelectorAll('pre.mermaid').forEach(enhance);
  };
})();
