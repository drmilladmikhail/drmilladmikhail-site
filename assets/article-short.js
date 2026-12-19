// Only entries explicitly verified public and embeddable appear on article pages.
(() => {
  'use strict';
  const route = location.pathname.match(/^\/(en\/)?articles\/([a-z0-9-]+)\/(?:index\.html)?$/);
  const post = document.querySelector('main .post');
  const audio = post?.querySelector('.listen');
  if (!route || !audio || audio.hidden) return;

  const en = Boolean(route[1]);
  const words = en ? {
    heading: 'Listen or watch', hint: 'Listen to the full article or watch a short video about it.', tag: 'Arabic video',
    play: 'Watch the video', close: 'Close the video', unavailable: 'The video can’t play here right now.',
    read: 'You can still listen or read the article below.', open: 'Open on YouTube'
  } : {
    heading: 'اسمع المقال أو شوفه', hint: 'اسمع المقال كامل، أو اتفرّج على فيديو قصير عن فكرته.', tag: 'فيديو المقال',
    play: 'اتفرّج على الفيديو', close: 'اقفل الفيديو', unavailable: 'الفيديو مش متاح هنا دلوقتي.',
    read: 'تقدر تسمع المقال أو تكمّل قرايته تحت.', open: 'افتحه على يوتيوب'
  };
  const source = 'https://www.youtube-nocookie.com';
  let api;
  function videoAPI() {
    if (typeof window.YT?.Player === 'function') return Promise.resolve(window.YT);
    if (api) return api;
    api = new Promise((resolve, reject) => {
      const script = document.createElement('script');
      const timer = setTimeout(() => { script.remove(); reject(new Error('YouTube API timed out')); }, 10000);
      const prev = window.onYouTubeIframeAPIReady;
      window.onYouTubeIframeAPIReady = () => {
        clearTimeout(timer);
        if (typeof prev === 'function') prev();
        if (typeof window.YT?.Player === 'function') resolve(window.YT);
        else reject(new Error('YouTube API did not start'));
      };
      script.async = true;
      script.src = 'https://www.youtube.com/iframe_api';
      script.onerror = () => { clearTimeout(timer); script.remove(); reject(new Error('YouTube API blocked')); };
      document.head.append(script);
    }).catch(error => { api = undefined; throw error; });
    return api;
  }
  function make(tag, cls, text) {
    const node = document.createElement(tag);
    if (cls) node.className = cls;
    if (text) node.textContent = text;
    return node;
  }
  function timestamp(value) {
    if (typeof value !== 'string' || !/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$/.test(value)) return NaN;
    const n = Date.parse(value);
    return Number.isFinite(n) && new Date(n).toISOString().replace('.000Z', 'Z') === value ? n : NaN;
  }
  function released(row) {
    const after = timestamp(row?.notBefore), verified = timestamp(row?.verifiedAt);
    return row?.privacyStatus === 'public' && row.embeddable === true &&
      row.channelId === 'UCTR2Y82KQ3743gUk6GgsIgA' && /^[A-Za-z0-9_-]{11}$/.test(row.id) &&
      typeof row.title === 'string' && row.title.length > 0 && row.title.length <= 160 &&
      Number.isInteger(row.seconds) && row.seconds > 0 && row.seconds <= 180 &&
      verified >= after && verified <= Date.now();
  }
  function render(row) {
    const label = make('div', 'article-media-intro');
    label.append(make('h2', 'article-media-heading', words.heading), make('p', 'article-media-hint', words.hint));
    const section = make('section', 'article-short');
    section.setAttribute('aria-label', words.tag);
    const toggle = make('button', 'article-short-toggle');
    toggle.type = 'button';
    toggle.setAttribute('aria-expanded', 'false');
    toggle.setAttribute('aria-controls', 'article-short-player');
    const poster = make('img', 'article-short-poster');
    poster.alt = ''; poster.width = 120; poster.height = 90;
    poster.loading = 'lazy'; poster.decoding = 'async'; poster.referrerPolicy = 'no-referrer';
    poster.addEventListener('error', () => { poster.hidden = true; toggle.classList.add('article-short-no-poster'); }, {once:true});
    poster.src = `https://i.ytimg.com/vi/${row.id}/hqdefault.jpg`;
    const locale = en ? 'en-US' : 'ar-EG';
    const display = new Intl.NumberFormat(locale).format(row.seconds);
    const copy = make('span', 'article-short-copy');
    const title = make('span', 'article-short-title', row.title);
    title.lang = 'ar'; title.dir = 'rtl';
    const action = make('span', 'article-short-hint', words.play);
    copy.append(make('span', 'article-short-label', `${words.tag} · ${display}${en ? ' sec' : ' ثانية'}`), title, action);
    const icon = make('span', 'article-short-icon', '▶');
    icon.setAttribute('aria-hidden', 'true');
    toggle.append(poster, copy, icon);
    const stage = make('div', 'article-short-stage');
    stage.id = 'article-short-player'; stage.hidden = true;
    const feedback = make('div', 'article-short-feedback');
    feedback.setAttribute('role', 'status');
    const link = make('a', 'article-short-link', words.open);
    link.href = `https://www.youtube.com/shorts/${row.id}`;
    link.target = '_blank'; link.rel = 'noopener noreferrer';
    section.append(toggle, stage, feedback);
    audio.before(label); audio.after(section);

    let open = false, run = 0, player, observer, timer, iframe;
    function clearPlayer() {
      clearTimeout(timer); observer?.disconnect(); observer = undefined;
      try { player?.destroy(); } catch (_) { /* the player may not have loaded */ }
      player = undefined; iframe = undefined;
      stage.replaceChildren(); stage.hidden = true;
    }
    function fail(generation, canOpenOnYouTube) {
      if (generation !== run) return;
      close();
      feedback.append(make('p', '', `${words.unavailable} ${words.read}`));
      if (canOpenOnYouTube) feedback.append(link);
    }
    function close() {
      ++run; open = false; clearPlayer(); feedback.replaceChildren();
      toggle.setAttribute('aria-expanded', 'false'); action.textContent = words.play; icon.textContent = '▶';
    }
    toggle.addEventListener('click', async () => {
      if (open) { close(); return; }
      open = true;
      const generation = ++run;
      feedback.replaceChildren();
      toggle.setAttribute('aria-expanded', 'true'); action.textContent = words.close; icon.textContent = '×';
      try {
        const YT = await videoAPI();
        if (generation !== run) return;
        const params = new URLSearchParams({enablejsapi:'1', playsinline:'1', origin:location.origin, rel:'0', hl:en ? 'en' : 'ar'});
        iframe = make('iframe', 'article-short-frame');
        iframe.title = row.title;
        iframe.referrerPolicy = 'strict-origin-when-cross-origin';
        iframe.allow = 'autoplay; encrypted-media; picture-in-picture; fullscreen'; iframe.allowFullscreen = true;
        iframe.src = `${source}/embed/${row.id}?${params}`;
        stage.append(iframe); stage.hidden = false;
        // No automatic playback unless the user clicked and most of the player is in view.
        stage.scrollIntoView({block:'center'});
        timer = setTimeout(() => fail(generation, true), 12000);
        player = new YT.Player(iframe, {events:{
          onReady(event) {
            if (generation !== run) return;
            if (!('IntersectionObserver' in window)) { clearTimeout(timer); return; }
            observer = new IntersectionObserver(entries => {
              if (generation !== run || !entries.some(entry => entry.intersectionRatio > 0.5)) return;
              observer.disconnect();
              event.target.playVideo();
            }, {threshold:[0.55]});
            observer.observe(iframe);
          },
          onStateChange(event) {
            if (generation === run && (event.data === YT.PlayerState.PLAYING || event.data === YT.PlayerState.PAUSED || event.data === YT.PlayerState.CUED)) clearTimeout(timer);
          },
          onAutoplayBlocked() { if (generation === run) clearTimeout(timer); },
          onError(event) { fail(generation, ![100, 101, 150].includes(event.data)); }
        }});
      } catch (_) { fail(generation, true); }
    });
  }
  fetch('/assets/article-shorts.json', {cache:'no-cache', credentials:'same-origin'})
    .then(response => response.ok ? response.json() : null)
    .then(manifest => {
      const rows = manifest?.version === 1 ? manifest.articles : null;
      const row = rows && Object.prototype.hasOwnProperty.call(rows, route[2]) ? rows[route[2]] : null;
      if (!released(row)) return;
      // Leave the original audio and article layout intact if this stylesheet is unavailable.
      const css = make('link'); css.rel = 'stylesheet'; css.href = '/assets/article-short.css';
      css.addEventListener('load', () => render(row), {once:true});
      document.head.append(css);
    }).catch(() => { /* fail closed */ });
})();
