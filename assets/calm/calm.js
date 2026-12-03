// «دقايق هدوء»: nothing typed here is sent or stored. Text lives in the page only until it is closed.
(function () {
  var AR = '٠١٢٣٤٥٦٧٨٩';
  function arNum(n) { return String(n).replace(/[0-9]/g, function (d) { return AR[+d]; }); }
  function fmt(sec) {
    sec = Math.max(0, Math.floor(sec || 0));
    var s = sec % 60;
    return arNum(Math.floor(sec / 60)) + ':' + arNum(s < 10 ? '0' + s : s);
  }
  var ICONS = '<svg class="i-play" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M16.5 5.2v13.6a.8.8 0 0 1-1.2.7L5 12.7a.8.8 0 0 1 0-1.4l10.3-6.8a.8.8 0 0 1 1.2.7z"/></svg>' +
              '<svg class="i-pause" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><rect x="6" y="5" width="4" height="14" rx="1.2"/><rect x="14" y="5" width="4" height="14" rx="1.2"/></svg>';

  var lists = Array.prototype.slice.call(document.querySelectorAll('.calm-list'));
  var audios = Array.prototype.slice.call(document.querySelectorAll('.calm-track audio'));

  // One player design for every track: play button, progress bar and time.
  lists.forEach(function (l) { l.classList.add('is-enhanced'); });
  audios.forEach(function (a) {
    var li = a.closest('.calm-track');
    var title = (li.querySelector('b') || {}).textContent || '';
    var total = parseFloat(li.getAttribute('data-dur')) || 0;
    a.removeAttribute('controls');

    var btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'calm-play';
    btn.innerHTML = ICONS;
    btn.setAttribute('aria-label', 'شغّل ' + title);
    li.insertBefore(btn, li.firstChild);

    var dur = li.querySelector('.calm-track-dur');
    if (dur) {
      var eq = document.createElement('span');
      eq.className = 'calm-eq';
      eq.setAttribute('aria-hidden', 'true');
      eq.innerHTML = '<i></i><i></i><i></i>';
      dur.insertBefore(eq, dur.firstChild);
    }

    var bar = document.createElement('div');
    bar.className = 'calm-bar';
    var cur = document.createElement('span');
    cur.className = 'calm-time';
    cur.textContent = fmt(0);
    var seek = document.createElement('input');
    seek.type = 'range';
    seek.className = 'calm-seek';
    seek.min = '0';
    seek.max = String(Math.round(total) || 100);
    seek.step = '1';
    seek.value = '0';
    seek.setAttribute('aria-label', 'مكان التشغيل في ' + title);
    var end = document.createElement('span');
    end.className = 'calm-time';
    end.textContent = fmt(total);
    bar.appendChild(cur); bar.appendChild(seek); bar.appendChild(end);
    li.appendChild(bar);

    var pending = null;
    function paint() {
      var d = a.duration && isFinite(a.duration) ? a.duration : total;
      var t = a.currentTime || 0;
      if (d && String(Math.round(d)) !== seek.max) seek.max = String(Math.round(d));
      seek.value = String(Math.floor(t));
      seek.style.setProperty('--p', (d ? Math.min(100, t / d * 100) : 0) + '%');
      seek.setAttribute('aria-valuetext', fmt(t) + ' من ' + fmt(d));
      cur.textContent = fmt(t);
      if (d) end.textContent = fmt(d);
    }

    btn.addEventListener('click', function () {
      if (a.paused) {
        li.classList.add('is-loading');
        var p = a.play();
        if (p && p.catch) p.catch(function () { li.classList.remove('is-loading'); });
      } else {
        a.pause();
      }
    });
    seek.addEventListener('input', function () {
      var v = parseFloat(seek.value) || 0;
      if (a.readyState === 0) {
        pending = v;
        a.preload = 'metadata';
        a.load();
        cur.textContent = fmt(v);
        seek.style.setProperty('--p', (total ? v / total * 100 : 0) + '%');
        return;
      }
      try { a.currentTime = v; } catch (e) {}
      paint();
    });
    a.addEventListener('play', function () {
      audios.forEach(function (o) { if (o !== a && !o.paused) o.pause(); });
      li.classList.add('is-playing');
      li.classList.remove('is-paused');
      btn.setAttribute('aria-label', 'إيقاف مؤقت ' + title);
    });
    a.addEventListener('playing', function () { li.classList.remove('is-loading'); });
    a.addEventListener('pause', function () {
      li.classList.remove('is-playing', 'is-loading');
      if (a.currentTime > 0 && !a.ended) li.classList.add('is-paused');
      btn.setAttribute('aria-label', 'شغّل ' + title);
    });
    a.addEventListener('ended', function () {
      li.classList.remove('is-playing', 'is-paused');
      a.currentTime = 0;
      paint();
    });
    a.addEventListener('timeupdate', paint);
    a.addEventListener('loadedmetadata', function () {
      if (pending !== null) { try { a.currentTime = pending; } catch (e) {} pending = null; }
      paint();
    });
    paint();
  });

  // Category & search filter for the music library (60 tracks)
  var filterBtns = Array.prototype.slice.call(document.querySelectorAll('.calm-filter'));
  var searchInput = document.getElementById('calm-search');
  var statusEl = document.getElementById('calm-filter-status');
  var moodTracks = Array.prototype.slice.call(document.querySelectorAll('#calm-minute-list .calm-track'));
  var activeCat = 'general_calm';

  function norm(s) {
    return (s || '').toLowerCase()
      .replace(/[أإآ]/g, 'ا')
      .replace(/ة/g, 'ه')
      .replace(/ى/g, 'ي')
      .replace(/[\u064B-\u0652]/g, '')
      .trim();
  }

  function applyFilter() {
    if (!moodTracks.length) return;
    var q = searchInput ? norm(searchInput.value) : '';
    var shown = 0;
    moodTracks.forEach(function (li) {
      var cat = li.getAttribute('data-cat') || '';
      var hay = norm(li.getAttribute('data-search') || li.textContent);
      var matchCat = q ? true : (activeCat === 'all' || cat === activeCat);
      var matchQ = !q || hay.indexOf(q) !== -1;
      var visible = matchCat && matchQ;
      li.hidden = !visible;
      if (visible) shown++;
    });
    if (statusEl) {
      if (q) {
        statusEl.textContent = shown ? ('عدد المقطوعات المطابقة: ' + arNum(shown)) : 'ما لقيناش شعور بالاسم ده — جرّب كلمة تانية أو اختار تصنيف من فوق.';
      } else {
        statusEl.textContent = 'يعرض ' + arNum(shown) + ' مقطوعة هادية.';
      }
    }
  }

  filterBtns.forEach(function (btn) {
    btn.addEventListener('click', function () {
      activeCat = btn.getAttribute('data-cat') || 'all';
      if (searchInput && searchInput.value) searchInput.value = '';
      filterBtns.forEach(function (b) {
        var on = b === btn;
        b.classList.toggle('is-active', on);
        b.setAttribute('aria-pressed', on ? 'true' : 'false');
      });
      applyFilter();
    });
  });

  if (searchInput) searchInput.addEventListener('input', applyFilter);
  applyFilter();

  var box = document.getElementById('calm-text');
  var count = document.getElementById('calm-count');
  function update() { if (count) count.textContent = box.value.length ? box.value.length + ' حرف' : ''; }
  if (box) box.addEventListener('input', update);
  document.querySelectorAll('.calm-chip').forEach(function (chip) {
    chip.addEventListener('click', function () {
      if (!box) return;
      var add = chip.getAttribute('data-insert') || '';
      box.value = box.value ? box.value.replace(/\s*$/, ' ') + add : add;
      box.focus();
      box.setSelectionRange(box.value.length, box.value.length);
      update();
    });
  });
  var clear = document.getElementById('calm-clear');
  if (clear) clear.addEventListener('click', function () {
    if (box && box.value && window.confirm('تمسح الكلام اللي كتبته؟')) { box.value = ''; update(); box.focus(); }
  });
})();
