/* Course progress tracker.
 * With the local server running (python tools/course_server.py) every change is saved in
 * curriculum/course.db (SQLite) and mirrored to curriculum/progress.csv + session-progress.csv.
 * Opened directly as a file, changes are kept in this browser and moved into the DB
 * automatically the next time you open the site through the server. */
(function () {
  'use strict';
  var LS_KEY = 'courseProgress.v1';
  // Through the server: same-origin '/api'. Opened as a file: try the server on its default port.
  var API = /^https?:$/.test(location.protocol) ? '/api' : 'http://127.0.0.1:8765/api';
  var LABEL = { not_started: 'Not started', started: 'Started', partial: 'Partly done', completed: 'Completed' };
  var ICON = { not_started: '○', started: '▶', partial: '◐', completed: '✓' };

  function pad(n) { return (n < 10 ? '0' : '') + n; }
  function localIso(withTime) {
    var d = new Date();
    var s = d.getFullYear() + '-' + pad(d.getMonth() + 1) + '-' + pad(d.getDate());
    return withTime ? s + 'T' + pad(d.getHours()) + ':' + pad(d.getMinutes()) + ':' + pad(d.getSeconds()) : s;
  }
  function lsAll() { try { return JSON.parse(localStorage.getItem(LS_KEY) || '{}'); } catch (e) { return {}; } }
  function lsPut(all) { try { localStorage.setItem(LS_KEY, JSON.stringify(all)); return true; } catch (e) { return false; } }

  function fetchTimeout(url, ms) {
    var ctl = window.AbortController ? new AbortController() : null;
    var t = setTimeout(function () { if (ctl) ctl.abort(); }, ms);
    return fetch(url, { cache: 'no-store', signal: ctl ? ctl.signal : undefined })
      .then(function (r) { clearTimeout(t); return r; }, function (e) { clearTimeout(t); throw e; });
  }
  var modePromise = null;
  function mode() {
    if (!modePromise) {
      var check = API
        ? fetchTimeout(API + '/health', 1500).then(function (r) { return r.ok ? 'db' : 'local'; })
            .catch(function () { return 'local'; })
        : Promise.resolve('local');
      modePromise = check.then(function (m) { return m === 'db' ? syncLocal().then(function () { return m; }) : m; });
    }
    return modePromise;
  }
  function post(path, body) {
    return fetch(API + path, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) })
      .then(function (r) { if (!r.ok) throw new Error('HTTP ' + r.status); return r.json(); });
  }
  function syncLocal() {   // move browser-only progress into the DB
    var all = lsAll(), ids = Object.keys(all);
    if (!ids.length) return Promise.resolve();
    return Promise.all(ids.map(function (id) { return post('/progress/' + encodeURIComponent(id) + '/import', all[id]); }))
      .then(function () { lsPut({}); }).catch(function () { /* keep local copy, retry next time */ });
  }
  function getAll() {
    return mode().then(function (m) {
      return m === 'db' ? fetch(API + '/progress', { cache: 'no-store' }).then(function (r) { return r.json(); }) : lsAll();
    });
  }
  function localApply(id, body) {
    var all = lsAll();
    var rec = all[id] || { session_id: id, status: 'not_started' };
    if (body.kind) rec.kind = body.kind;
    if (body.title) rec.title = body.title;
    var day = body.date || localIso(false);
    if (body.status === 'reset') {
      rec.status = 'not_started'; rec.started_on = null; rec.partial_on = null; rec.completed_on = null;
    } else if (body.status) {
      rec.status = body.status; rec[body.status + '_on'] = day;
      if (!rec.started_on) rec.started_on = day;
    }
    if (Object.prototype.hasOwnProperty.call(body, 'notes')) rec.notes = body.notes;
    rec.updated_at = localIso(true);
    all[id] = rec; lsPut(all);
    return rec;
  }
  function update(id, body) {
    return mode().then(function (m) {
      return m === 'db' ? post('/progress/' + encodeURIComponent(id), body) : localApply(id, body);
    });
  }
  function modeNote(el, m) {
    el.className = 'st-mode ' + (m === 'db' ? 'st-db' : 'st-local');
    el.textContent = m === 'db'
      ? 'Saved to the course DB (curriculum/course.db).'
      : 'Saved in this browser only. Start the course server (python tools/course_server.py) to store progress in the course DB; progress saved here moves there automatically the next time this page finds the server.';
  }
  function datesText(rec) {
    var p = [];
    if (rec.started_on) p.push('Started ' + rec.started_on);
    if (rec.partial_on) p.push('Partly done ' + rec.partial_on);
    if (rec.completed_on) p.push('Completed ' + rec.completed_on);
    return p.join(' · ');
  }
  function el(tag, attrs, text) {
    var e = document.createElement(tag);
    for (var k in attrs || {}) e.setAttribute(k, attrs[k]);
    if (text != null) e.textContent = text;
    return e;
  }

  /* ---------- per-session widget ---------- */
  function renderWidget(box) {
    var id = box.getAttribute('data-session');
    var meta = { kind: box.getAttribute('data-kind'), title: box.getAttribute('data-title') };
    box.innerHTML = '';
    var r1 = el('div', { 'class': 'st-row' });
    var badge = el('span', { 'class': 'st-badge' }); var dates = el('span', { 'class': 'st-dates' });
    r1.appendChild(el('strong', {}, 'Session ' + id + ':')); r1.appendChild(badge); r1.appendChild(dates);
    var r2 = el('div', { 'class': 'st-row' });
    var lab = el('label', {}, 'Date '); var date = el('input', { type: 'date', 'class': 'st-date' }); date.value = localIso(false);
    lab.appendChild(date); r2.appendChild(lab);
    [['started', '▶ Started'], ['partial', '◐ Partly done'], ['completed', '✓ Completed'], ['reset', '↺ Reset']].forEach(function (b) {
      var btn = el('button', { type: 'button', 'data-s': b[0], 'class': 'st-btn st-btn-' + b[0] }, b[1]); r2.appendChild(btn);
    });
    var r3 = el('div', { 'class': 'st-row' });
    var note = el('input', { type: 'text', 'class': 'st-note', maxlength: '5000', placeholder: 'Note: what\'s left, what was hard, questions…' });
    var save = el('button', { type: 'button', 'class': 'st-btn' }, 'Save note');
    r3.appendChild(note); r3.appendChild(save);
    var mnote = el('div', { 'class': 'st-mode' });
    box.appendChild(r1); box.appendChild(r2); box.appendChild(r3); box.appendChild(mnote);

    function show(rec) {
      rec = rec || { status: 'not_started' };
      var s = rec.status || 'not_started';
      badge.className = 'st-badge st-' + s; badge.textContent = ICON[s] + ' ' + LABEL[s];
      dates.textContent = datesText(rec);
      if (document.activeElement !== note) note.value = rec.notes || '';
      box.querySelectorAll('.st-btn[data-s]').forEach(function (b) { b.classList.toggle('st-active', b.getAttribute('data-s') === s); });
    }
    function act(body) {
      body.kind = meta.kind; body.title = meta.title;
      return update(id, body).then(show).catch(function (e) { mnote.textContent = 'Could not save: ' + e.message; });
    }
    r2.addEventListener('click', function (ev) {
      var s = ev.target.getAttribute && ev.target.getAttribute('data-s');
      if (!s) return;
      if (s === 'reset' && !confirm('Reset this session to "Not started" and clear its dates?')) return;
      act({ status: s, date: date.value || localIso(false) });
    });
    save.addEventListener('click', function () { act({ notes: note.value }); });
    note.addEventListener('keydown', function (ev) { if (ev.key === 'Enter') act({ notes: note.value }); });
    mode().then(function (m) { modeNote(mnote, m); });
    getAll().then(function (all) { show(all[id]); });
  }

  /* ---------- "My progress" dashboard ---------- */
  function renderDashboard(app) {
    var sessions = window.COURSE_SESSIONS || [];
    var root = app.getAttribute('data-root') || '';
    var kinds = { day: 'Daily sessions', sd: 'System design', lab: 'Azure labs' };
    app.innerHTML = '';
    var mnote = el('div', { 'class': 'st-mode' }); app.appendChild(mnote);
    var cards = el('div', { 'class': 'pg-cards' }); app.appendChild(cards);
    var next = el('p', { 'class': 'pg-next' }); app.appendChild(next);
    var bar = el('div', { 'class': 'pg-filters' });
    var fk = el('select'); [['', 'All types'], ['day', kinds.day], ['sd', kinds.sd], ['lab', kinds.lab]].forEach(function (o) { var op = el('option', { value: o[0] }, o[1]); fk.appendChild(op); });
    var fs = el('select'); [['', 'Any status']].concat(Object.keys(LABEL).map(function (k) { return [k, LABEL[k]]; })).forEach(function (o) { fs.appendChild(el('option', { value: o[0] }, o[1])); });
    var fq = el('input', { type: 'search', placeholder: 'Search topic…' });
    bar.appendChild(fk); bar.appendChild(fs); bar.appendChild(fq); app.appendChild(bar);
    var table = el('table', { 'class': 'pg-table' });
    table.innerHTML = '<thead><tr><th>ID</th><th>Session</th><th>Group</th><th>Status</th><th>Dates</th><th>Note</th></tr></thead>';
    var tb = el('tbody'); table.appendChild(tb); app.appendChild(table);
    var data = {};

    function draw() {
      cards.innerHTML = '';
      Object.keys(kinds).forEach(function (k) {
        var list = sessions.filter(function (s) { return s.kind === k; });
        var done = list.filter(function (s) { return (data[s.id] || {}).status === 'completed'; }).length;
        var part = list.filter(function (s) { var st = (data[s.id] || {}).status; return st === 'started' || st === 'partial'; }).length;
        var pct = list.length ? Math.round(100 * done / list.length) : 0;
        var c = el('div', { 'class': 'pg-card' });
        c.appendChild(el('div', { 'class': 'pg-k' }, kinds[k]));
        c.appendChild(el('div', { 'class': 'pg-v' }, done + ' / ' + list.length));
        var b = el('div', { 'class': 'pg-bar' }); var f = el('span'); f.style.width = pct + '%'; b.appendChild(f); c.appendChild(b);
        c.appendChild(el('div', { 'class': 'pg-s' }, pct + '% completed · ' + part + ' in progress'));
        cards.appendChild(c);
      });
      var nx = sessions.filter(function (s) { return s.kind === 'day' && (data[s.id] || {}).status !== 'completed'; })[0];
      next.innerHTML = '';
      if (nx) {
        next.appendChild(document.createTextNode('Next up: '));
        if (nx.url) next.appendChild(el('a', { href: root + nx.url }, nx.id + ' · ' + nx.title));
        else next.appendChild(el('strong', {}, nx.id + ' · ' + nx.title + ' (lesson not written yet)'));
      } else next.textContent = 'All daily sessions completed. 🎉';

      var k = fk.value, st = fs.value, q = fq.value.toLowerCase();
      tb.innerHTML = '';
      sessions.forEach(function (s) {
        var rec = data[s.id] || { status: 'not_started' };
        var status = rec.status || 'not_started';
        if (k && s.kind !== k) return;
        if (st && status !== st) return;
        if (q && (s.id + ' ' + s.title + ' ' + (s.group || '')).toLowerCase().indexOf(q) < 0) return;
        var tr = el('tr');
        tr.appendChild(el('td', {}, s.id));
        var tdt = el('td'); if (s.url) tdt.appendChild(el('a', { href: root + s.url }, s.title)); else tdt.textContent = s.title; tr.appendChild(tdt);
        tr.appendChild(el('td', {}, s.group || ''));
        var tds = el('td'); var sel = el('select', { 'class': 'st-' + status });
        Object.keys(LABEL).forEach(function (v) { var op = el('option', { value: v }, ICON[v] + ' ' + LABEL[v]); if (v === status) op.selected = true; sel.appendChild(op); });
        sel.addEventListener('change', function () {
          var v = sel.value;
          update(s.id, { status: v === 'not_started' ? 'reset' : v, date: localIso(false), kind: s.kind, title: s.title })
            .then(function (r) { data[s.id] = r; draw(); });
        });
        tds.appendChild(sel); tr.appendChild(tds);
        tr.appendChild(el('td', { 'class': 'pg-d' }, datesText(rec)));
        tr.appendChild(el('td', { 'class': 'pg-n' }, rec.notes || ''));
        tb.appendChild(tr);
      });
    }
    [fk, fs].forEach(function (x) { x.addEventListener('change', draw); });
    fq.addEventListener('input', draw);
    mode().then(function (m) { modeNote(mnote, m); });
    getAll().then(function (all) { data = all || {}; draw(); });
  }

  document.addEventListener('DOMContentLoaded', function () {
    document.querySelectorAll('.session-tracker').forEach(renderWidget);
    var app = document.getElementById('progress-app');
    if (app) renderDashboard(app);
  });
  window.CourseProgress = { getAll: getAll, update: update, mode: mode };
})();
