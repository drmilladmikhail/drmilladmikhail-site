/* DMMA Music: one shared audio player for drmilladmikhail.com.
   Loaded by the music page (/calm/). It owns ONE <audio> element and a fixed bar at the bottom.

   Why the music keeps playing while you move around the site:
   every page of the site is a separate HTML file, so a normal link click would unload the page and stop
   the audio. While a track is loaded, this file takes over internal link clicks (and back/forward):
   it fetches the next page, swaps only its <main> into the current page and updates the address,
   title and menu. The header, footer, this bar and its <audio> element are never replaced, so playback
   continues. Page scripts of the new page run again; the site-wide ones (menu, helper, analytics) are not
   repeated. A page this layer can't swap safely (other language, special apps, scripts that need a fresh
   page) opens normally instead, and the music stops there.
   Nothing about the visitor is sent anywhere: favourites, recently played and volume live in localStorage. */
(function () {
  if (window.DMPlayer) return;            // already running in this document (page came back via the swap)
  var LS = { fav: 'dmm.fav', recent: 'dmm.recent', prefs: 'dmm.prefs', last: 'dmm.last' };
  function load(k, d) { try { var v = JSON.parse(localStorage.getItem(k)); return v == null ? d : v; } catch (e) { return d; } }
  function save(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} }
  var AR = '٠١٢٣٤٥٦٧٨٩';
  function ar(n) { return String(n).replace(/[0-9]/g, function (d) { return AR[d]; }); }
  function fmt(s) { s = Math.max(0, Math.floor(s || 0)); return ar(Math.floor(s / 60) + ':' + ('0' + s % 60).slice(-2)); }

  var ICON = {
    play: '<path d="M7.5 5.2v13.6a.8.8 0 0 0 1.2.7L19 12.7a.8.8 0 0 0 0-1.4L8.7 4.5a.8.8 0 0 0-1.2.7z"/>',
    pause: '<rect x="6.5" y="5" width="4" height="14" rx="1.2"/><rect x="13.5" y="5" width="4" height="14" rx="1.2"/>',
    next: '<path d="M5 6.2v11.6a.7.7 0 0 0 1.1.6l8.4-5.8a.7.7 0 0 0 0-1.2L6.1 5.6A.7.7 0 0 0 5 6.2z"/><rect x="16" y="5.5" width="2.6" height="13" rx="1"/>',
    prev: '<path d="M19 6.2v11.6a.7.7 0 0 1-1.1.6l-8.4-5.8a.7.7 0 0 1 0-1.2l8.4-5.8a.7.7 0 0 1 1.1.6z"/><rect x="5.4" y="5.5" width="2.6" height="13" rx="1"/>',
    shuffle: '<path d="M4 7h3.2c1.4 0 2.6.7 3.4 1.8l3.8 6.4c.8 1.1 2 1.8 3.4 1.8H20M4 17h3.2c1.4 0 2.6-.7 3.4-1.8M14.4 8.8c.8-1.1 2-1.8 3.4-1.8H20M17.5 4.5 20 7l-2.5 2.5M17.5 14.5 20 17l-2.5 2.5" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>',
    repeat: '<path d="M5 11V9.5A2.5 2.5 0 0 1 7.5 7H19M16.5 4.5 19 7l-2.5 2.5M19 13v1.5a2.5 2.5 0 0 1-2.5 2.5H5M7.5 19.5 5 17l2.5-2.5" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>',
    vol: '<path d="M4 9.5h3l4-3.5v12l-4-3.5H4z"/><path d="M14.5 9a4 4 0 0 1 0 6M17 6.5a7.5 7.5 0 0 1 0 11" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/>',
    mute: '<path d="M4 9.5h3l4-3.5v12l-4-3.5H4z"/><path d="m15 9.5 5 5m0-5-5 5" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/>',
    list: '<path d="M4 6.5h11M4 11.5h11M4 16.5h7" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/><path d="M16.5 14v5.2a1.8 1.8 0 1 1-1.2-1.7V12.5l4.2-1v2.2z"/>',
    close: '<path d="m6.5 6.5 11 11m0-11-11 11" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>',
    heart: '<path d="M12 20s-7.5-4.6-7.5-10A4.3 4.3 0 0 1 12 7.4 4.3 4.3 0 0 1 19.5 10c0 5.4-7.5 10-7.5 10z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/>',
    heartOn: '<path d="M12 20s-7.5-4.6-7.5-10A4.3 4.3 0 0 1 12 7.4 4.3 4.3 0 0 1 19.5 10c0 5.4-7.5 10-7.5 10z"/>'
  };
  function svg(name) { return '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false">' + ICON[name] + '</svg>'; }

  /* ---------- state ---------- */
  var library = {};        // id -> track {id, src, title, en, cat, catLabel, dur, art, n}
  var order = [];          // library ids in page order
  var queue = [], qi = -1, queueName = '';
  var prefs = load(LS.prefs, {}); prefs.vol = prefs.vol == null ? 0.9 : prefs.vol;
  var shuffle = !!prefs.shuffle, repeat = prefs.repeat || 'off';   // off | all | one
  var subs = {};
  function emit(ev, data) { (subs[ev] || []).slice().forEach(function (f) { try { f(data); } catch (e) {} }); }
  function on(ev, f) { (subs[ev] = subs[ev] || []).push(f); return function () { subs[ev] = (subs[ev] || []).filter(function (g) { return g !== f; }); }; }

  var audio = document.createElement('audio');
  audio.preload = 'metadata'; audio.setAttribute('playsinline', ''); audio.volume = prefs.vol;

  /* ---------- the bar ---------- */
  var bar = document.createElement('section');
  bar.className = 'dmm-player'; bar.id = 'dmm-player'; bar.hidden = true;
  bar.setAttribute('aria-label', 'مشغّل الموسيقى');
  bar.innerHTML =
    '<div class="dmm-p-progress" aria-hidden="true"><span></span></div>' +
    '<div class="dmm-p-row">' +
      '<div class="dmm-p-now"><img class="dmm-p-art" alt="" width="56" height="56"><div class="dmm-p-titles"><b class="dmm-p-title"></b><span class="dmm-p-en" lang="en" dir="ltr"></span></div>' +
        '<button type="button" class="dmm-p-fav" aria-pressed="false" aria-label="ضيفها للمفضلة">' + svg('heart') + '</button></div>' +
      '<div class="dmm-p-center">' +
        '<div class="dmm-p-controls">' +
          '<button type="button" class="dmm-p-shuffle dmm-p-opt" aria-pressed="false" aria-label="تشغيل عشوائي">' + svg('shuffle') + '</button>' +
          '<button type="button" class="dmm-p-prev" aria-label="المقطوعة اللي فاتت">' + svg('prev') + '</button>' +
          '<button type="button" class="dmm-p-play" aria-label="شغّل">' + svg('play') + '</button>' +
          '<button type="button" class="dmm-p-next" aria-label="المقطوعة الجاية">' + svg('next') + '</button>' +
          '<button type="button" class="dmm-p-repeat dmm-p-opt" aria-pressed="false" aria-label="التكرار: مقفول">' + svg('repeat') + '<i class="dmm-p-one" aria-hidden="true">١</i></button>' +
        '</div>' +
        '<div class="dmm-p-seek"><span class="dmm-p-cur">٠:٠٠</span><input type="range" class="dmm-p-range" min="0" max="100" step="1" value="0" aria-label="مكان التشغيل"><span class="dmm-p-dur">٠:٠٠</span></div>' +
      '</div>' +
      '<div class="dmm-p-side">' +
        '<div class="dmm-p-volume"><button type="button" class="dmm-p-mute" aria-label="اكتم الصوت">' + svg('vol') + '</button><input type="range" class="dmm-p-vol" min="0" max="1" step="0.05" aria-label="مستوى الصوت"></div>' +
        '<button type="button" class="dmm-p-listbtn" aria-expanded="false" aria-controls="dmm-queue" aria-label="قائمة التشغيل">' + svg('list') + '</button>' +
        '<button type="button" class="dmm-p-close" aria-label="اقفل المشغّل">' + svg('close') + '</button>' +
      '</div>' +
    '</div>' +
    '<div class="dmm-queue" id="dmm-queue" hidden><div class="dmm-q-head"><b>قائمة التشغيل</b><span class="dmm-q-name"></span>' +
      '<div class="dmm-q-opts"><button type="button" class="dmm-p-shuffle dmm-q-opt" aria-pressed="false">' + svg('shuffle') + '<span>عشوائي</span></button>' +
      '<button type="button" class="dmm-p-repeat dmm-q-opt" aria-pressed="false">' + svg('repeat') + '<span class="dmm-q-rep">تكرار</span></button>' +
      '<button type="button" class="dmm-p-close dmm-q-opt">' + svg('close') + '<span>اقفل المشغّل</span></button></div></div>' +
      '<ol class="dmm-q-list"></ol></div>' +
    '<p class="dmm-sr" aria-live="polite"></p>';
  bar.appendChild(audio);
  var $ = function (s) { return bar.querySelector(s); };
  var el = {
    art: $('.dmm-p-art'), title: $('.dmm-p-title'), en: $('.dmm-p-en'), fav: $('.dmm-p-fav'),
    play: $('.dmm-p-play'), prev: $('.dmm-p-prev'), next: $('.dmm-p-next'),
    range: $('.dmm-p-range'), cur: $('.dmm-p-cur'), dur: $('.dmm-p-dur'), prog: $('.dmm-p-progress span'),
    vol: $('.dmm-p-vol'), mute: $('.dmm-p-mute'), listbtn: $('.dmm-p-listbtn'), close: $('.dmm-p-close'),
    queue: $('.dmm-queue'), qlist: $('.dmm-q-list'), qname: $('.dmm-q-name'), sr: $('.dmm-sr')
  };
  var shuffleBtns = bar.querySelectorAll('.dmm-p-shuffle'), repeatBtns = bar.querySelectorAll('.dmm-p-repeat');
  function mount() { if (!bar.isConnected) document.body.appendChild(bar); }
  if (document.body) mount(); else document.addEventListener('DOMContentLoaded', mount);

  function cur() { return qi >= 0 ? library[queue[qi]] : null; }
  function showBar(v) {
    bar.hidden = !v;
    document.documentElement.classList.toggle('dmm-has-player', v);
    if (v) requestAnimationFrame(function () { document.documentElement.style.setProperty('--dmm-bar-h', bar.offsetHeight + 'px'); });
  }
  function paintToggles() {
    shuffleBtns.forEach(function (b) { b.setAttribute('aria-pressed', String(shuffle)); });
    var label = repeat === 'one' ? 'التكرار: المقطوعة دي' : repeat === 'all' ? 'التكرار: القائمة كلها' : 'التكرار: مقفول';
    repeatBtns.forEach(function (b) { b.setAttribute('aria-pressed', String(repeat !== 'off')); b.classList.toggle('is-one', repeat === 'one'); if (b.classList.contains('dmm-p-opt')) b.setAttribute('aria-label', label); });
    var r = $('.dmm-q-rep'); if (r) r.textContent = repeat === 'one' ? 'تكرار المقطوعة' : repeat === 'all' ? 'تكرار القائمة' : 'تكرار';
  }
  function paintTrack() {
    var t = cur(); if (!t) return;
    el.art.src = t.art || ''; el.title.textContent = t.title; el.en.textContent = t.en || '';
    el.dur.textContent = fmt(t.dur); el.range.max = String(Math.round(t.dur || 100));
    paintFav(); paintQueue();
    if ('mediaSession' in navigator && window.MediaMetadata) {
      try {
        navigator.mediaSession.metadata = new MediaMetadata({ title: t.title, artist: t.en ? t.en + ' · DMMA Music' : 'DMMA Music', album: 'دقايق هدوء',
          artwork: t.art ? [{ src: new URL(t.art, location.href).href, sizes: '192x192', type: 'image/webp' }] : [] });
      } catch (e) {}
    }
  }
  function paintPlay() {
    var playing = !audio.paused && !audio.ended;
    el.play.innerHTML = svg(playing ? 'pause' : 'play');
    var t = cur();
    el.play.setAttribute('aria-label', (playing ? 'إيقاف مؤقت' : 'شغّل') + (t ? ' ' + t.title : ''));
    bar.classList.toggle('is-playing', playing);
    if ('mediaSession' in navigator) try { navigator.mediaSession.playbackState = playing ? 'playing' : 'paused'; } catch (e) {}
  }
  function paintTime() {
    var t = cur(), d = (isFinite(audio.duration) && audio.duration) || (t && t.dur) || 0;
    if (!el.range.matches(':active')) el.range.value = String(Math.floor(audio.currentTime || 0));
    el.range.max = String(Math.round(d || 100));
    el.range.style.setProperty('--p', d ? (audio.currentTime / d * 100).toFixed(2) + '%' : '0%');
    el.prog.style.width = d ? (audio.currentTime / d * 100).toFixed(2) + '%' : '0';
    el.cur.textContent = fmt(audio.currentTime); el.dur.textContent = fmt(d);
    el.range.setAttribute('aria-valuetext', fmt(audio.currentTime) + ' من ' + fmt(d));
  }
  function paintFav() {
    var t = cur(), f = t && isFav(t.id);
    el.fav.innerHTML = svg(f ? 'heartOn' : 'heart');
    el.fav.setAttribute('aria-pressed', String(!!f));
    el.fav.setAttribute('aria-label', f ? 'شيلها من المفضلة' : 'ضيفها للمفضلة');
  }
  function paintQueue() {
    if (el.queue.hidden) return;
    el.qname.textContent = queueName ? '· ' + queueName : '';
    el.qlist.innerHTML = '';
    queue.forEach(function (id, i) {
      var t = library[id]; if (!t) return;
      var li = document.createElement('li'), b = document.createElement('button');
      b.type = 'button'; b.className = 'dmm-q-item' + (i === qi ? ' is-current' : '');
      if (i === qi) b.setAttribute('aria-current', 'true');
      b.innerHTML = '<img alt="" width="40" height="40" loading="lazy"><span><b></b><small lang="en" dir="ltr"></small></span><em></em>';
      b.querySelector('img').src = t.art || ''; b.querySelector('b').textContent = t.title;
      b.querySelector('small').textContent = t.en || ''; b.querySelector('em').textContent = fmt(t.dur);
      b.addEventListener('click', function () { playIndex(i); });
      li.appendChild(b); el.qlist.appendChild(li);
    });
    var c = el.qlist.querySelector('.is-current'); if (c && c.scrollIntoView) c.scrollIntoView({ block: 'nearest' });
  }

  /* ---------- favourites / recent ---------- */
  var favs = load(LS.fav, []);
  function isFav(id) { return favs.indexOf(id) > -1; }
  function toggleFav(id) {
    var i = favs.indexOf(id); if (i > -1) favs.splice(i, 1); else favs.unshift(id);
    save(LS.fav, favs); paintFav(); emit('fav', { id: id, on: i < 0, favs: favs.slice() });
    say(i < 0 ? 'اتضافت للمفضلة' : 'اتشالت من المفضلة');
    return i < 0;
  }
  function pushRecent(id) {
    var r = load(LS.recent, []).filter(function (x) { return x !== id; }); r.unshift(id); r = r.slice(0, 12);
    save(LS.recent, r); emit('recent', r.slice());
  }
  function say(t) { el.sr.textContent = ''; setTimeout(function () { el.sr.textContent = t; }, 30); }

  /* ---------- playback ---------- */
  var lastSave = 0;
  function playIndex(i, startAt) {
    if (i < 0 || i >= queue.length) return;
    qi = i; var t = cur();
    if (audio.getAttribute('src') !== t.src) { audio.src = t.src; }
    if (startAt) { var seekTo = startAt; audio.addEventListener('loadedmetadata', function f() { audio.removeEventListener('loadedmetadata', f); try { audio.currentTime = seekTo; } catch (e) {} }); }
    else if (audio.currentTime) try { audio.currentTime = 0; } catch (e) {}
    showBar(true); paintTrack(); paintTime();
    var p = audio.play(); if (p && p.catch) p.catch(function () { paintPlay(); });
    pushRecent(t.id); emit('track', t);
  }
  function playQueue(ids, start, name, startAt) {
    ids = ids.filter(function (id) { return library[id]; }); if (!ids.length) return;
    var first = ids[Math.max(0, Math.min(ids.length - 1, start || 0))];
    if (shuffle) { ids = shuffled(ids, first); start = 0; } else start = ids.indexOf(first);
    queue = ids; queueName = name || ''; playIndex(start, startAt);
  }
  function shuffled(ids, first) {
    var a = ids.filter(function (x) { return x !== first; });
    for (var i = a.length - 1; i > 0; i--) { var j = Math.floor(Math.random() * (i + 1)); var t = a[i]; a[i] = a[j]; a[j] = t; }
    return first ? [first].concat(a) : a;
  }
  function toggle() { if (!cur()) return; if (audio.paused) { var p = audio.play(); if (p && p.catch) p.catch(function () {}); } else audio.pause(); }
  function next(auto) {
    if (!queue.length) return;
    if (qi < queue.length - 1) return playIndex(qi + 1);
    if (repeat === 'all' || !auto) return playIndex(0);
    audio.pause(); try { audio.currentTime = 0; } catch (e) {} paintPlay();
  }
  function prev() {
    if (audio.currentTime > 4 || qi <= 0) { try { audio.currentTime = 0; } catch (e) {} return; }   // like other players: first tap restarts
    playIndex(qi - 1);
  }
  function setShuffle(v) {
    shuffle = v; prefs.shuffle = v; save(LS.prefs, prefs); paintToggles();
    var t = cur();
    if (t && queue.length > 1) {
      var base = v ? shuffled(queue, t.id) : order.filter(function (id) { return queue.indexOf(id) > -1; });
      queue = base; qi = queue.indexOf(t.id); paintQueue();
    }
    say(v ? 'التشغيل العشوائي شغال' : 'التشغيل العشوائي مقفول'); emit('mode', {});
  }
  function cycleRepeat() {
    repeat = repeat === 'off' ? 'all' : repeat === 'all' ? 'one' : 'off';
    prefs.repeat = repeat; save(LS.prefs, prefs); paintToggles();
    say(repeat === 'one' ? 'هتتكرر المقطوعة دي' : repeat === 'all' ? 'هتتكرر القائمة كلها' : 'التكرار مقفول');
  }

  audio.addEventListener('play', function () { paintPlay(); emit('state', {}); });
  audio.addEventListener('playing', function () { bar.classList.remove('is-loading'); emit('state', {}); });
  audio.addEventListener('waiting', function () { bar.classList.add('is-loading'); });
  audio.addEventListener('pause', function () { paintPlay(); emit('state', {}); saveLast(true); });
  audio.addEventListener('timeupdate', function () {
    paintTime(); emit('time', { t: audio.currentTime, d: audio.duration });
    if (Date.now() - lastSave > 4000) saveLast();
  });
  audio.addEventListener('loadedmetadata', paintTime);
  audio.addEventListener('ended', function () { if (repeat === 'one') { audio.currentTime = 0; audio.play(); } else next(true); });
  audio.addEventListener('error', function () { bar.classList.remove('is-loading'); say('المقطوعة دي مش راضية تشتغل دلوقتي. جرّب تاني بعد شوية.'); paintPlay(); emit('state', {}); });
  audio.addEventListener('volumechange', function () {
    el.vol.value = String(audio.muted ? 0 : audio.volume);
    el.vol.style.setProperty('--p', ((audio.muted ? 0 : audio.volume) * 100) + '%');
    el.mute.innerHTML = svg(audio.muted || audio.volume === 0 ? 'mute' : 'vol');
    el.mute.setAttribute('aria-label', audio.muted ? 'رجّع الصوت' : 'اكتم الصوت');
  });
  function saveLast(force) { var t = cur(); if (!t) return; lastSave = Date.now(); save(LS.last, { id: t.id, t: Math.floor(audio.currentTime || 0), at: Date.now(), q: queue, n: queueName }); }

  el.play.addEventListener('click', toggle);
  el.next.addEventListener('click', function () { next(false); });
  el.prev.addEventListener('click', prev);
  shuffleBtns.forEach(function (b) { b.addEventListener('click', function () { setShuffle(!shuffle); }); });
  repeatBtns.forEach(function (b) { b.addEventListener('click', cycleRepeat); });
  el.fav.addEventListener('click', function () { var t = cur(); if (t) toggleFav(t.id); });
  el.range.addEventListener('input', function () { el.range.style.setProperty('--p', (el.range.value / (el.range.max || 1) * 100) + '%'); el.cur.textContent = fmt(+el.range.value); });
  el.range.addEventListener('change', function () { try { audio.currentTime = +el.range.value; } catch (e) {} });
  el.vol.value = String(prefs.vol); el.vol.style.setProperty('--p', (prefs.vol * 100) + '%');
  el.vol.addEventListener('input', function () { audio.muted = false; audio.volume = +el.vol.value; prefs.vol = audio.volume; save(LS.prefs, prefs); });
  el.mute.addEventListener('click', function () { audio.muted = !audio.muted; });
  el.listbtn.addEventListener('click', function () {
    var open = el.queue.hidden; el.queue.hidden = !open; el.listbtn.setAttribute('aria-expanded', String(open));
    bar.classList.toggle('is-queue', open); if (open) paintQueue();
  });
  function closePlayer() {
    audio.pause(); el.queue.hidden = true; el.listbtn.setAttribute('aria-expanded', 'false'); bar.classList.remove('is-queue');
    showBar(false); emit('state', {}); emit('closed', {});
  }
  bar.querySelectorAll('.dmm-p-close').forEach(function (b) { b.addEventListener('click', closePlayer); });
  bar.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && !el.queue.hidden) { el.queue.hidden = true; el.listbtn.setAttribute('aria-expanded', 'false'); bar.classList.remove('is-queue'); el.listbtn.focus(); }
  });
  window.addEventListener('resize', function () { if (!bar.hidden) document.documentElement.style.setProperty('--dmm-bar-h', bar.offsetHeight + 'px'); });
  paintToggles(); paintPlay();

  if ('mediaSession' in navigator) {
    var ms = navigator.mediaSession;
    [['play', function () { audio.play(); }], ['pause', function () { audio.pause(); }], ['nexttrack', function () { next(false); }], ['previoustrack', prev],
     ['seekto', function (d) { if (d && d.seekTime != null) audio.currentTime = d.seekTime; }]].forEach(function (a) { try { ms.setActionHandler(a[0], a[1]); } catch (e) {} });
  }

  /* ---------- public API (used by the music page) ---------- */
  window.DMPlayer = {
    setLibrary: function (tracks) {
      order = []; tracks.forEach(function (t) { library[t.id] = t; order.push(t.id); });
      if (cur()) paintTrack();
    },
    track: function (id) { return library[id]; },
    playQueue: playQueue,
    playOne: function (id, ids, name) { var i = ids.indexOf(id); if (i < 0) { ids = [id]; i = 0; } playQueue(ids, i, name); },
    toggle: toggle, next: function () { next(false); }, prev: prev,
    seek: function (s) { try { audio.currentTime = s; } catch (e) {} },
    current: function () { var t = cur(); return t ? t.id : null; },
    isPlaying: function () { return !!cur() && !audio.paused && !audio.ended; },
    time: function () { return { t: audio.currentTime || 0, d: (isFinite(audio.duration) && audio.duration) || 0 }; },
    isFav: isFav, toggleFav: toggleFav, favs: function () { return favs.slice(); },
    recent: function () { return load(LS.recent, []); },
    shuffle: function () { return shuffle; }, setShuffle: setShuffle,
    on: on,
    resumeLast: function () {          // shows the last track paused where it stopped (no autoplay)
      var l = load(LS.last, null); if (!l || !library[l.id] || cur() || Date.now() - (l.at || 0) > 864e5) return false;
      queue = (l.q || [l.id]).filter(function (id) { return library[id]; }); if (queue.indexOf(l.id) < 0) queue = [l.id];
      qi = queue.indexOf(l.id); queueName = l.n || '';
      audio.src = library[l.id].src;
      audio.addEventListener('loadedmetadata', function f() { audio.removeEventListener('loadedmetadata', f); try { audio.currentTime = l.t || 0; } catch (e) {} paintTime(); });
      showBar(true); paintTrack(); paintPlay(); el.cur.textContent = fmt(l.t); el.range.value = String(l.t || 0);
      el.range.style.setProperty('--p', library[l.id].dur ? (l.t / library[l.id].dur * 100) + '%' : '0%');
      return true;
    },
    active: function () { return !!cur() && !bar.hidden; }
  };

  /* =====================================================================
     Site navigation that keeps the music playing (swaps <main> only)
     ===================================================================== */
  var GLOBAL = /\/assets\/(nav|helper|ga4)\.js$|\/calm\/player\.js$|cloudflareinsights/;
  function isGlobal(src) { var u = new URL(src, location.href); return GLOBAL.test(u.pathname) || /cloudflareinsights/.test(u.hostname + u.pathname); }
  var RUN_ONCE = /\/assets\/videos\.js$/;           // binds document-wide click handlers: once is enough
  var SAFE = /\/assets\/(share|depth3d|listen|glossary|library-search|quiz|quick-check|quick-quiz|daily|feelings|videos)\.js$|\/assets\/calm\/calm\.js$/;
  var ran = {};
  document.querySelectorAll('script[src]').forEach(function (s) { ran[new URL(s.src, location.href).pathname] = 1; });
  var curPath = location.pathname, busy = false;
  try { history.replaceState(Object.assign({}, history.state || {}, { dmm: 1, y: window.scrollY }), ''); } catch (e) {}
  if ('scrollRestoration' in history) history.scrollRestoration = 'manual';

  function eligibleLink(a, e) {
    if (!DMPlayer.active()) return false;                       // nothing loaded: the site behaves exactly as before
    if (e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return false;
    if (!a || !a.href || a.hasAttribute('download') || (a.target && a.target !== '_self') || a.closest('#dmm-player')) return false;
    var u = new URL(a.href, location.href);
    if (u.origin !== location.origin || !/^https?:$/.test(u.protocol)) return false;
    if (u.pathname === location.pathname && u.search === location.search) return false;   // same page / #anchor
    if (/\.[a-z0-9]{2,5}$/i.test(u.pathname) && !/\.html?$/i.test(u.pathname)) return false; // files (pdf, m4a, xml…)
    return true;
  }
  document.addEventListener('click', function (e) {
    var a = e.target && e.target.closest ? e.target.closest('a[href]') : null;
    if (!eligibleLink(a, e)) return;
    e.preventDefault();
    go(a.href, true);
  });
  window.addEventListener('popstate', function (e) {
    if (location.pathname === curPath) return;                   // only the #hash changed
    go(location.href, false, e.state && e.state.y);
  });

  function hard(url) { location.assign(url); }
  function key(href) { var u = new URL(href, location.href); return u.pathname + u.search; }

  function go(url, push, restoreY) {
    if (busy) return; busy = true;
    document.documentElement.classList.add('dmm-nav-loading');
    if (push) try { history.replaceState(Object.assign({}, history.state || {}, { dmm: 1, y: window.scrollY }), ''); } catch (e) {}
    fetch(url, { credentials: 'same-origin', headers: { 'X-Requested-With': 'dmm-music' } }).then(function (r) {
      var ct = r.headers.get('content-type') || '';
      if (!r.ok || ct.indexOf('text/html') < 0 || new URL(r.url).origin !== location.origin) throw new Error('not html');
      return r.text().then(function (t) { return { html: t, url: r.url }; });
    }).then(function (res) {
      var doc = new DOMParser().parseFromString(res.html, 'text/html');
      var nmain = doc.querySelector('main#main'), html = doc.documentElement;
      if (!nmain || !doc.querySelector('header.topbar') || !document.querySelector('main#main') ||
          html.getAttribute('lang') !== document.documentElement.getAttribute('lang') || html.getAttribute('dir') !== document.documentElement.getAttribute('dir')) throw new Error('layout');
      var scripts = [].slice.call(doc.querySelectorAll('script[src]')).map(function (s) { return new URL(s.getAttribute('src'), res.url).href; });
      var bad = scripts.filter(function (src) { var p = new URL(src).pathname; return !isGlobal(src) && !SAFE.test(p); });
      if (bad.length) throw new Error('scripts');
      return swap(doc, res.url, scripts, push, url).then(function () { afterSwap(res.url, restoreY); });
    }).catch(function () {
      if (push) hard(url); else location.reload();
    }).then(function () { busy = false; document.documentElement.classList.remove('dmm-nav-loading'); });
  }

  function swap(doc, finalUrl, scripts, push, asked) {
    // 1) stylesheets of the new page: add the missing ones first and wait for them, so nothing flashes unstyled
    var want = [].slice.call(doc.querySelectorAll('link[rel="stylesheet"]')).map(function (l) { return new URL(l.getAttribute('href'), finalUrl).href; });
    var have = [].slice.call(document.querySelectorAll('link[rel="stylesheet"]'));
    var haveKeys = have.map(function (l) { return key(l.href); });
    var waits = want.filter(function (h) { return haveKeys.indexOf(key(h)) < 0; }).map(function (h) {
      return new Promise(function (ok) {
        var l = document.createElement('link'); l.rel = 'stylesheet'; l.href = h;
        l.onload = l.onerror = ok; setTimeout(ok, 3000); document.head.appendChild(l);
      });
    });
    return Promise.all(waits).then(function () {
      var wantKeys = want.map(key);
      [].slice.call(document.querySelectorAll('link[rel="stylesheet"]')).forEach(function (l) {
        if (wantKeys.indexOf(key(l.href)) < 0 && !l.hasAttribute('data-dmm-keep')) l.remove();
      });
      document.querySelectorAll('style[data-dmm-page]').forEach(function (s) { s.remove(); });
      doc.head.querySelectorAll('style').forEach(function (s) { var c = document.createElement('style'); c.setAttribute('data-dmm-page', ''); c.textContent = s.textContent; document.head.appendChild(c); });

      // 2) leave the old page tidy: stop the read-aloud voice, let the 3D sphere stop, tell the music page
      try { window.speechSynthesis && speechSynthesis.cancel(); } catch (e) {}
      var oldMain = document.querySelector('main#main');
      oldMain.querySelectorAll('canvas').forEach(function (c) { try { c.dispatchEvent(new Event('webglcontextlost', { cancelable: true })); } catch (e) {} });
      window.dispatchEvent(new CustomEvent('dmm:pageleave'));

      // 3) swap <main>, the title, description, canonical, body class and the menu's current item
      var nmain = document.importNode(doc.querySelector('main#main'), true);
      oldMain.replaceWith(nmain);
      document.title = doc.title;
      [['meta[name="description"]', 'content'], ['link[rel="canonical"]', 'href']].forEach(function (p) {
        var a = document.querySelector(p[0]), b = doc.querySelector(p[0]); if (a && b) a.setAttribute(p[1], b.getAttribute(p[1]));
      });
      var keep = [].slice.call(document.body.classList).filter(function (c) { return /^dmm-/.test(c); });
      document.body.className = doc.body.className; keep.forEach(function (c) { document.body.classList.add(c); });
      var oa = document.querySelectorAll('header.topbar a'), na = doc.querySelectorAll('header.topbar a');
      if (oa.length === na.length) oa.forEach(function (a, i) { var v = na[i].getAttribute('aria-current'); if (v) a.setAttribute('aria-current', v); else a.removeAttribute('aria-current'); });
      document.querySelectorAll('header.topbar details[open]').forEach(function (d) { d.open = false; });
      // JSON data a page script reads (outside <main>), e.g. a test's settings
      doc.querySelectorAll('body > script[type="application/json"][id]').forEach(function (s) {
        if (s.id === 'site-news') return;
        var o = document.getElementById(s.id);
        if (o) o.textContent = s.textContent; else { var c = document.createElement('script'); c.type = 'application/json'; c.id = s.id; c.textContent = s.textContent; document.body.appendChild(c); }
      });
      if (push) history.pushState({ dmm: 1, y: 0 }, '', finalUrl === asked ? asked : finalUrl + (new URL(asked).hash || ''));
      curPath = location.pathname;

      // 4) run the new page's own scripts in order (site-wide ones are already running)
      return scripts.filter(function (src) { return !isGlobal(src); }).reduce(function (p, src) {
        return p.then(function () {
          var path = new URL(src).pathname;
          if (RUN_ONCE.test(path) && ran[path]) return;
          ran[path] = 1;
          return new Promise(function (ok) { var s = document.createElement('script'); s.src = src; s.async = false; s.onload = s.onerror = ok; document.body.appendChild(s); });
        });
      }, Promise.resolve());
    });
  }

  function afterSwap(url, restoreY) {
    var hash = location.hash && document.getElementById(decodeURIComponent(location.hash.slice(1)));
    if (restoreY != null) window.scrollTo(0, restoreY);
    else if (hash) hash.scrollIntoView();
    else window.scrollTo(0, 0);
    if (hash) window.dispatchEvent(new HashChangeEvent('hashchange'));
    var main = document.querySelector('main#main');
    var h1 = main && main.querySelector('h1');
    var target = h1 || main;
    if (target) { if (!target.hasAttribute('tabindex')) target.setAttribute('tabindex', '-1'); try { target.focus({ preventScroll: true }); } catch (e) { target.focus(); } }
    say('اتفتحت صفحة: ' + document.title);
  }
})();
