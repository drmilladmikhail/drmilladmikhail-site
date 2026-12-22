// Pre-recorded narration for the published article pages in the rollout.
(function () {
  'use strict';
  var route = location.pathname.match(/^\/(en\/)?articles\/([a-z0-9-]+)\/(?:index\.html)?$/);
  if (!route) return;
  var english = !!route[1];
  var key = (english ? 'en-' : '') + route[2];
  var newNarration = !english && (key === 'anxiety-during-pregnancy' || key === 'intrusive-thoughts-vs-ocd');
  var recorded = new Set(["compulsive-sexual-behavior", "anxious-avoidant-attraction", "build-resilience", "build-self-confidence", "burnout-signs-recovery", "cbt-explained", "child-phone-gaming-limits", "comparing-yourself-to-others", "couples-counseling", "dealing-with-angry-partner", "dealing-with-jealous-partner", "dealing-with-lying-partner", "dealing-with-narcissistic-partner", "dealing-with-stingy-partner", "does-therapy-work", "early-red-flags-love-bombing", "emotional-communication-couples", "emotionally-abusive-partner", "en-anxious-avoidant-attraction", "en-burnout-signs-recovery", "en-cbt-explained", "en-dealing-with-narcissistic-partner", "en-early-red-flags-love-bombing", "en-first-days-after-breakup", "en-four-attachment-styles", "en-grief-after-losing-loved-one", "en-helping-someone-in-abusive-relationship", "en-life-satisfaction", "en-marital-silence", "en-money-fights-couples", "en-panic-attack-what-to-do", "en-people-pleasing-saying-no", "en-procrastination-not-laziness", "en-psychiatrist-vs-psychologist", "en-sadness-vs-depression", "en-telling-children-about-divorce", "en-why-is-it-hard-to-leave", "en-why-we-choose-the-same-person", "exam-anxiety-thanaweya", "family-interference-marriage", "first-days-after-breakup", "first-year-of-marriage", "four-attachment-styles", "grief-after-losing-loved-one", "helping-someone-in-abusive-relationship", "life-satisfaction", "logotherapy-meaning", "marital-silence", "money-fights-couples", "online-therapy-vs-in-person", "overthinking-before-sleep", "panic-attack-what-to-do", "partner-with-addiction", "partner-with-anxiety-ocd", "partner-with-depression", "people-pleasing-saying-no", "perfectionism-never-good-enough", "postpartum-depression", "procrastination-not-laziness", "psychiatrist-vs-psychologist", "psychological-immune-system", "quick-temper-anger", "sadness-vs-depression", "self-criticism-harsh-inner-voice", "sexual-health-and-desire", "social-anxiety-nervous-around-people", "stingy-or-limited-means", "stubborn-teenager-talk-without-fighting", "telling-children-about-divorce", "trauma-after-hard-event", "trust-again-after-toxic-relationship", "why-is-it-hard-to-leave", "why-we-choose-the-same-person", "yelling-at-kids-regret"]);
  if (!newNarration && !recorded.has(key)) return;

  var box = document.querySelector('.listen');
  if (!box && english) {
    var anchor = document.querySelector('.post .post-hero') || document.querySelector('.post .post-meta');
    if (!anchor) return;
    box = document.createElement('div');
    box.className = 'listen';
    anchor.after(box);
  }
  if (!box) return;

  var title = document.createElement('strong');
  title.id = 'article-audio-label';
  title.textContent = english ? 'Listen to this article' : 'استمع لهذا المقال';
  title.style.flexBasis = '100%';

  var audio = document.createElement('audio');
  audio.controls = true;
  audio.preload = 'none';
  audio.dir = 'ltr';
  audio.style.width = '100%';
  audio.style.minHeight = '48px';
  audio.setAttribute('aria-labelledby', title.id);
  audio.src = '/assets/article-audio/' + key + (newNarration ? '-narration' : '') + '.mp3';

  var rate = box.querySelector('.listen-rate');
  if (!rate && english) {
    rate = document.createElement('label');
    rate.className = 'listen-rate';
    rate.append('Speed');
    var speed = document.createElement('select');
    [[0.85, 'Slower'], [1, 'Normal'], [1.2, 'Faster']].forEach(function (item) {
      speed.appendChild(new Option(item[1], item[0], item[0] === 1));
    });
    speed.value = '1';
    rate.appendChild(speed);
  }
  var select = rate && rate.querySelector('select');
  if (select) select.addEventListener('change', function () {
    audio.playbackRate = Number(select.value) || 1;
  });

  var status = document.createElement('p');
  status.className = 'listen-msg';
  status.setAttribute('role', 'status');
  audio.addEventListener('error', function () {
    status.textContent = english
      ? 'Audio is unavailable right now. Try reloading the page or continue reading.'
      : 'الصوت مش متاح دلوقتي. جرّب تحدّث الصفحة، أو كمّل قراية المقال.';
  });

  if (newNarration) {
    var style = document.createElement('link');
    style.rel = 'stylesheet';
    style.href = '/assets/article-narration.css?v=1';
    document.head.appendChild(style);
    var heading = document.createElement('div');
    heading.className = 'new-narration-head';
    var play = document.createElement('button');
    play.type = 'button';
    play.className = 'btn new-narration-play';
    play.textContent = 'استمع للمقال';
    title.textContent = 'النسخة الصوتية للمقال';
    title.className = 'new-narration-label';
    var credit = document.createElement('span');
    credit.className = 'new-narration-credit';
    credit.textContent = 'قراءة بصوت مولّد';
    play.addEventListener('click', function () {
      status.textContent = '';
      if (!audio.paused) { audio.pause(); return; }
      var request = audio.play();
      if (request) request.catch(function (error) {
        if (error.name !== 'AbortError') status.textContent = 'الصوت مش متاح دلوقتي. جرّب تاني، أو كمّل قراية المقال.';
      });
    });
    audio.addEventListener('play', function () { play.textContent = 'إيقاف مؤقت'; });
    audio.addEventListener('pause', function () { play.textContent = 'استمع للمقال'; });
    audio.addEventListener('ended', function () { play.textContent = 'استمع للمقال'; });
    heading.append(play, credit, title);
    box.replaceChildren(heading, audio);
  } else {
    box.replaceChildren(title, audio);
  }
  if (rate) box.appendChild(rate);
  box.appendChild(status);
  box.hidden = false;
})();

// «استمع لهذا المقال»: reads the article aloud with the device's own Arabic voice (Web Speech API).
// Free, no server, nothing is sent anywhere. Hidden on devices that can't speak.
(function () {
  var box = document.querySelector('.listen');
  var body = document.querySelector('.post-body');
  if (!box || box.querySelector('audio') || !body || !('speechSynthesis' in window) || !window.SpeechSynthesisUtterance) return;
  var synth = window.speechSynthesis;
  var btn = box.querySelector('.listen-btn'), label = box.querySelector('.listen-label');
  var stopBtn = box.querySelector('.listen-stop'), msg = box.querySelector('.listen-msg');
  var rateSel = box.querySelector('select');
  var chunks = [], i = 0, state = 'idle', voice = null, gen = 0;

  function pickVoice() {
    var vs = synth.getVoices() || [];
    var ar = vs.filter(function (v) { return /^ar(-|_|$)/i.test(v.lang); });
    var pref = ['ar-EG', 'ar-SA', 'ar-AE', 'ar-XA'];
    for (var p = 0; p < pref.length; p++) {
      var hit = ar.filter(function (v) { return v.lang.replace('_', '-').toLowerCase() === pref[p].toLowerCase(); })[0];
      if (hit) return hit;
    }
    return ar[0] || null;
  }
  function textChunks() {
    var title = (document.querySelector('.post h1') || {}).textContent || '';
    var parts = [title];
    body.querySelectorAll('h2, p, li, td').forEach(function (el) {
      if (el.closest('figure')) return;
      var t = el.textContent.replace(/\s+/g, ' ').trim();
      if (t) parts.push(t);
    });
    // short pieces: some browsers stop long utterances after ~15 seconds
    var out = [];
    parts.forEach(function (t) {
      t.replace(/([.!؟?،:])\s+/g, '$1\n').split('\n').forEach(function (s) {
        while (s.length > 220) { var cut = s.lastIndexOf(' ', 220); if (cut < 80) cut = 220; out.push(s.slice(0, cut)); s = s.slice(cut); }
        if (s.trim()) out.push(s.trim());
      });
    });
    return out;
  }
  function setState(s) {
    state = s;
    btn.setAttribute('aria-pressed', s === 'playing' ? 'true' : 'false');
    label.textContent = s === 'playing' ? 'إيقاف مؤقت' : (s === 'paused' ? 'كمّل الاستماع' : 'استمع لهذا المقال');
    stopBtn.hidden = s === 'idle';
    box.classList.toggle('is-playing', s === 'playing');
  }
  function speakNext() {
    if (state !== 'playing') return;
    if (i >= chunks.length) { setState('idle'); i = 0; msg.textContent = 'خلص المقال. شكراً إنك سمعت 🌿'; return; }
    var g = gen, u = new SpeechSynthesisUtterance(chunks[i]);
    u.lang = voice ? voice.lang : 'ar-EG';
    if (voice) u.voice = voice;
    u.rate = parseFloat(rateSel.value) || 1;
    u.onend = function () { if (g !== gen) return; i++; speakNext(); };
    u.onerror = function (e) { if (g === gen && e.error !== 'interrupted' && e.error !== 'canceled') { i++; speakNext(); } };
    synth.speak(u);
  }
  function init() {
    voice = pickVoice();
    box.hidden = false;
  }
  btn.addEventListener('click', function () {
    msg.textContent = '';
    if (state === 'playing') { synth.pause(); setState('paused'); return; }
    if (state === 'paused') { setState('playing'); synth.resume(); if (!synth.speaking) speakNext(); return; }
    if (!voice) voice = pickVoice();
    chunks = textChunks(); i = 0;
    gen++; synth.cancel(); setState('playing'); speakNext();
    if (!voice) msg.textContent = 'لو مسمعتش صوت عربي، نزّل صوت عربي من إعدادات الموبايل (إمكانية الوصول ← تحويل النص لكلام).';
  });
  stopBtn.addEventListener('click', function () { gen++; setState('idle'); synth.cancel(); i = 0; });
  rateSel.addEventListener('change', function () {
    if (state === 'playing') { gen++; synth.cancel(); speakNext(); }
  });
  window.addEventListener('pagehide', function () { synth.cancel(); });
  if ((synth.getVoices() || []).length) init();
  else { synth.addEventListener ? synth.addEventListener('voiceschanged', init, { once: true }) : (synth.onvoiceschanged = init); setTimeout(function () { if (box.hidden) init(); }, 1500); }
})();
