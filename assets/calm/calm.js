// «دقايق هدوء» (DMMA Music): the music library page. Playback itself is in player.js (one shared player).
// Nothing typed in the writing box is sent or stored. Favourites and recently played stay on this device only.
(function () {
  var page = document.querySelector('.calm-page');
  if (!page || page.hasAttribute('data-dmm-ready')) return;   // once per page, also when run again on the same page
  page.setAttribute('data-dmm-ready', '');
  var AR = '٠١٢٣٤٥٦٧٨٩';
  function arNum(n) { return String(n).replace(/[0-9]/g, function (d) { return AR[+d]; }); }
  function fmt(sec) { sec = Math.max(0, Math.floor(sec || 0)); var s = sec % 60; return arNum(Math.floor(sec / 60)) + ':' + arNum(s < 10 ? '0' + s : s); }
  function svg(p) { return '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false">' + p + '</svg>'; }
  var I_PLAY = svg('<path d="M7.5 5.2v13.6a.8.8 0 0 0 1.2.7L19 12.7a.8.8 0 0 0 0-1.4L8.7 4.5a.8.8 0 0 0-1.2.7z"/>');
  var I_PAUSE = svg('<rect x="6.5" y="5" width="4" height="14" rx="1.2"/><rect x="13.5" y="5" width="4" height="14" rx="1.2"/>');
  var I_HEART = svg('<path d="M12 20s-7.5-4.6-7.5-10A4.3 4.3 0 0 1 12 7.4 4.3 4.3 0 0 1 19.5 10c0 5.4-7.5 10-7.5 10z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/>');
  var I_HEART_ON = svg('<path d="M12 20s-7.5-4.6-7.5-10A4.3 4.3 0 0 1 12 7.4 4.3 4.3 0 0 1 19.5 10c0 5.4-7.5 10-7.5 10z"/>');

  var list = document.getElementById('calm-minute-list');
  var items = list ? Array.prototype.slice.call(list.querySelectorAll('.calm-track')) : [];
  var P = window.DMPlayer;
  var filterBtns = Array.prototype.slice.call(document.querySelectorAll('.calm-filter'));
  var searchInput = document.getElementById('calm-search');
  var statusEl = document.getElementById('calm-filter-status');
  var activeCat = 'general_calm';
  var byId = {};

  /* ---------- read the tracks from the page (the audio files stay exactly as written in the HTML) ---------- */
  var tracks = items.map(function (li) {
    var a = li.querySelector('audio'), src = a ? a.getAttribute('src') : li.getAttribute('data-src');
    var raw = ((li.querySelector('b') || {}).textContent || '').trim();
    var img = li.querySelector('.calm-thumb');
    var t = {
      id: (src || '').split('/').pop().replace(/\.[a-z0-9]+$/i, ''),
      src: src, n: +li.getAttribute('data-n') || 0,
      title: raw.replace(/^[٠-٩0-9]+\s*·\s*/, ''), label: raw,
      en: ((li.querySelector('[lang="en"]') || {}).textContent || '').trim(),
      cat: li.getAttribute('data-cat') || '',
      catLabel: ((li.querySelector('.calm-track-cat') || {}).textContent || '').trim(),
      dur: +li.getAttribute('data-dur') || 0,
      art: img ? img.getAttribute('src') : ''
    };
    byId[t.id] = li; li.setAttribute('data-id', t.id);
    return t;
  });
  if (!P || !tracks.length) return;   // no player (old browser / blocked script): the plain <audio> controls stay
  P.setLibrary(tracks);
  function trackOf(id) { for (var i = 0; i < tracks.length; i++) if (tracks[i].id === id) return tracks[i]; return null; }

  /* ---------- one card design for every track ---------- */
  list.classList.add('is-enhanced');
  items.forEach(function (li, i) {
    var t = tracks[i];
    var a = li.querySelector('audio'); if (a) { li.setAttribute('data-src', t.src); a.remove(); }   // the shared player is the only <audio>
    var thumb = li.querySelector('.calm-thumb');
    var art = document.createElement('div'); art.className = 'calm-art';
    if (thumb) art.appendChild(thumb);
    var eq = document.createElement('span'); eq.className = 'calm-eq'; eq.setAttribute('aria-hidden', 'true'); eq.innerHTML = '<i></i><i></i><i></i>';
    art.appendChild(eq);
    li.insertBefore(art, li.firstChild);

    var side = document.createElement('div'); side.className = 'calm-side';
    var fav = document.createElement('button'); fav.type = 'button'; fav.className = 'calm-fav';
    var play = document.createElement('button'); play.type = 'button'; play.className = 'calm-play';
    var dur = li.querySelector('.calm-track-dur');
    if (dur) side.appendChild(dur);
    side.appendChild(fav); side.appendChild(play);
    li.appendChild(side);

    var bar = document.createElement('div'); bar.className = 'calm-bar'; bar.hidden = true;
    bar.innerHTML = '<span class="calm-time">٠:٠٠</span><input type="range" class="calm-seek" min="0" step="1" value="0"><span class="calm-total"></span>';
    var seek = bar.querySelector('.calm-seek');
    seek.max = String(t.dur || 120); seek.setAttribute('aria-label', 'مكان التشغيل في ' + t.title);
    bar.querySelector('.calm-total').textContent = fmt(t.dur);
    li.appendChild(bar);

    play.addEventListener('click', function () {
      if (P.current() === t.id) { P.toggle(); return; }
      var ids = visibleIds(); if (ids.indexOf(t.id) < 0) ids = [t.id];
      P.playQueue(ids, ids.indexOf(t.id), currentName());
    });
    fav.addEventListener('click', function () { P.toggleFav(t.id); });
    seek.addEventListener('input', function () { seek.style.setProperty('--p', (seek.value / (seek.max || 1) * 100) + '%'); bar.querySelector('.calm-time').textContent = fmt(+seek.value); });
    seek.addEventListener('change', function () { if (P.current() === t.id) P.seek(+seek.value); });
    paintFav(li, t);
  });

  function paintFav(li, t) {
    var b = li.querySelector('.calm-fav'), on = P.isFav(t.id);
    b.innerHTML = on ? I_HEART_ON : I_HEART; b.classList.toggle('is-on', on);
    b.setAttribute('aria-pressed', String(on)); b.setAttribute('aria-label', (on ? 'شيل من المفضلة: ' : 'ضيف للمفضلة: ') + t.title);
  }
  function paintCards() {
    var cid = P.current(), playing = P.isPlaying();
    tracks.forEach(function (t, i) {
      var li = items[i], mine = t.id === cid;
      li.classList.toggle('is-current', mine);
      li.classList.toggle('is-playing', mine && playing);
      li.classList.toggle('is-paused', mine && !playing);
      var b = li.querySelector('.calm-play');
      b.innerHTML = mine && playing ? I_PAUSE : I_PLAY;
      b.setAttribute('aria-label', (mine && playing ? 'إيقاف مؤقت ' : 'شغّل ') + t.title);
      li.querySelector('.calm-bar').hidden = !mine;
      if (mine) li.setAttribute('aria-current', 'true'); else li.removeAttribute('aria-current');
    });
    paintTime();
  }
  function paintTime() {
    var cid = P.current(); if (!cid || !byId[cid]) return;
    var li = byId[cid], seek = li.querySelector('.calm-seek'), tm = P.time();
    var d = tm.d || +li.getAttribute('data-dur') || 0;
    if (document.activeElement !== seek) { seek.max = String(Math.round(d)); seek.value = String(Math.floor(tm.t)); }
    seek.style.setProperty('--p', d ? (tm.t / d * 100).toFixed(2) + '%' : '0%');
    seek.setAttribute('aria-valuetext', fmt(tm.t) + ' من ' + fmt(d));
    li.querySelector('.calm-time').textContent = fmt(tm.t);
    li.querySelector('.calm-total').textContent = fmt(d);
  }

  /* ---------- moods, favourites, search ---------- */
  function norm(s) {
    return (s || '').toLowerCase()
      .replace(/[أإآ]/g, 'ا').replace(/ة/g, 'ه').replace(/ى/g, 'ي')
      .replace(/[ً-ْـ]/g, '').replace(/[،,؛;.:!?؟&\/()«»"'-]+/g, ' ').replace(/\s+/g, ' ').trim();
  }
  // a feeling typed in other words also finds its name on the page (keys and values already normalised)
  var SAME = {
    'نوم': 'ارق', 'سهر': 'ارق', 'تعب': 'ارهاق', 'تعبان': 'ارهاق', 'مرهق': 'ارهاق', 'استنزاف': 'ارهاق',
    'زعل': 'حزن', 'زعلان': 'حزن', 'حزين': 'حزن', 'لوحدي': 'وحده', 'وحيد': 'وحده', 'خايف': 'خوف', 'رعب': 'خوف', 'هلع': 'خوف',
    'قلقان': 'قلق', 'متوتر': 'توتر', 'مضغوط': 'ضغط', 'هادي': 'هدوء', 'استرخاء': 'هدوء', 'راحه': 'هدوء',
    'ثقه': 'تقدير الذات', 'الثقه بالنفس': 'تقدير الذات', 'self esteem': 'i am enough',
    'sleep': 'restlessness', 'insomnia': 'restlessness', 'tired': 'exhaustion', 'sad': 'sadness', 'lonely': 'loneliness'
  };
  function hit1(hay, w) { return hay.indexOf(w) > -1 || (SAME[w] !== undefined && hay.indexOf(SAME[w]) > -1); }
  // «والفقد» also finds «الفقد»: a leading و (and) is dropped when the whole word isn't found
  function hit(hay, w) { return hit1(hay, w) || (w.length > 3 && w.charAt(0) === 'و' && hit1(hay, w.slice(1))); }
  function matches(hay, q) { return hit(hay, q) || q.split(' ').every(function (w) { return hit(hay, w); }); }
  function currentName() {
    var q = searchInput && searchInput.value.trim();
    if (q) return 'نتائج «' + q + '»';
    var b = filterBtns.filter(function (x) { return x.getAttribute('data-cat') === activeCat; })[0];
    return b ? (b.querySelector('b') || b).textContent.trim() : '';
  }
  function visibleIds() {
    return Array.prototype.slice.call(list.querySelectorAll('.calm-track')).filter(function (li) { return !li.hidden; })
      .map(function (li) { return li.getAttribute('data-id'); });
  }
  var actions = document.querySelector('.dmm-actions'), playAll = document.getElementById('dmm-play-all');
  function applyFilter() {
    var q = searchInput ? norm(searchInput.value) : '';
    var favs = P.favs(), shown = 0;
    tracks.forEach(function (t, i) {
      var li = items[i];
      var hay = norm((li.getAttribute('data-search') || '') + ' ' + li.textContent);
      var inCat = q ? true : activeCat === 'all' || (activeCat === 'favorites' ? favs.indexOf(t.id) > -1 : t.cat === activeCat);
      var vis = inCat && (!q || matches(hay, q));
      li.hidden = !vis; if (vis) shown++;
    });
    // favourites show newest first; every other view keeps the page order
    if (activeCat === 'favorites' && !q) favs.slice().reverse().forEach(function (id) { if (byId[id]) list.insertBefore(byId[id], list.firstChild); });
    else items.forEach(function (li) { list.appendChild(li); });
    if (statusEl) {
      if (q) statusEl.textContent = shown ? 'عدد المقطوعات المطابقة: ' + arNum(shown) : 'ما لقيناش شعور بالاسم ده. جرّب كلمة تانية (قلق، وحدة، أرق، إرهاق…) أو اختار تصنيف من فوق.';
      else if (activeCat === 'favorites') statusEl.textContent = shown ? 'في المفضلة ' + arNum(shown) + ' مقطوعة.' : 'لسه مفيش مقطوعات في المفضلة. دوس على القلب جنب أي مقطوعة.';
      else statusEl.textContent = 'يعرض ' + arNum(shown) + ' مقطوعة هادية.';
    }
    if (actions) actions.hidden = shown === 0;
    if (playAll) playAll.textContent = activeCat === 'all' && !q ? 'شغّل كل المقطوعات' : 'شغّل: ' + currentName();
  }
  function setCat(cat) {
    activeCat = cat;
    filterBtns.forEach(function (b) { var on = b.getAttribute('data-cat') === cat; b.classList.toggle('is-active', on); b.setAttribute('aria-pressed', on ? 'true' : 'false'); });
    applyFilter();
  }
  filterBtns.forEach(function (btn) {
    btn.addEventListener('click', function () { if (searchInput && searchInput.value) searchInput.value = ''; setCat(btn.getAttribute('data-cat') || 'all'); });
  });
  if (searchInput) searchInput.addEventListener('input', applyFilter);

  var favBtn = document.querySelector('.dmm-mood-fav');
  function paintFavMood() {
    var n = P.favs().filter(function (id) { return byId[id]; }).length;
    if (favBtn) { favBtn.hidden = false; favBtn.querySelector('.calm-filter-n').textContent = arNum(n) + ' مقطوعة'; }
  }

  function startList(shuffleIt) {
    var ids = visibleIds(); if (!ids.length) return;
    if (P.shuffle() !== shuffleIt) P.setShuffle(shuffleIt);
    P.playQueue(ids, shuffleIt ? Math.floor(Math.random() * ids.length) : 0, currentName());
  }
  var catPlay = document.getElementById('dmm-cat-play'), catShuffle = document.getElementById('dmm-cat-shuffle');
  if (catPlay) catPlay.addEventListener('click', function () { startList(false); });
  if (catShuffle) catShuffle.addEventListener('click', function () { startList(true); });
  if (playAll) { playAll.hidden = false; playAll.addEventListener('click', function () { startList(false); }); }

  /* ---------- recently played ---------- */
  var recentBox = document.getElementById('dmm-recent'), recentList = recentBox && recentBox.querySelector('.dmm-recent-list');
  function paintRecent() {
    if (!recentBox) return;
    var ids = P.recent().filter(function (id) { return byId[id]; }).slice(0, 8);
    recentBox.hidden = !ids.length; recentList.innerHTML = '';
    ids.forEach(function (id, i) {
      var t = trackOf(id);
      var li = document.createElement('li'), b = document.createElement('button');
      b.type = 'button'; b.className = 'dmm-recent-item';
      b.innerHTML = '<img alt="" width="48" height="48" loading="lazy"><span><b></b><small lang="en" dir="ltr"></small></span>';
      b.querySelector('img').src = t.art; b.querySelector('b').textContent = t.title; b.querySelector('small').textContent = t.en;
      b.setAttribute('aria-label', 'شغّل ' + t.title);
      b.addEventListener('click', function () { P.playQueue(ids, i, 'سمعتها قريب'); });
      li.appendChild(b); recentList.appendChild(li);
    });
  }

  /* ---------- follow the shared player (and stop following when the page is swapped away) ---------- */
  var offs = [
    P.on('track', paintCards),
    P.on('state', paintCards),
    P.on('time', paintTime),
    P.on('closed', paintCards),
    P.on('fav', function (d) { var li = byId[d.id]; if (li) paintFav(li, trackOf(d.id)); paintFavMood(); if (activeCat === 'favorites') applyFilter(); }),
    P.on('recent', paintRecent)
  ];
  window.addEventListener('dmm:pageleave', function off() { offs.forEach(function (f) { f(); }); window.removeEventListener('dmm:pageleave', off); });

  // a feeling can be opened straight from a link: /calm/#cat=sadness_loss_loneliness
  var m = /cat=([a-z_]+)/.exec(location.hash);
  if (m && filterBtns.some(function (b) { return b.getAttribute('data-cat') === m[1]; })) setCat(m[1]); else applyFilter();
  paintFavMood(); paintRecent();
  if (!P.active()) P.resumeLast();
  paintCards();

  /* ---------- writing while listening (unchanged) ---------- */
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
