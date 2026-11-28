// «استمع لهذا المقال»: reads the article aloud with the device's own Arabic voice (Web Speech API).
// Free, no server, nothing is sent anywhere. Hidden on devices that can't speak.
(function () {
  var box = document.querySelector('.listen');
  var body = document.querySelector('.post-body');
  if (!box || !body || !('speechSynthesis' in window) || !window.SpeechSynthesisUtterance) return;
  var synth = window.speechSynthesis;
  var btn = box.querySelector('.listen-btn'), label = box.querySelector('.listen-label');
  var stopBtn = box.querySelector('.listen-stop'), msg = box.querySelector('.listen-msg');
  var rateSel = box.querySelector('select');
  var chunks = [], i = 0, state = 'idle', voice = null, gen = 0, live = null, started = false, watch = 0;
  // iPhone mutes read-aloud when the silent switch is on, and in-app browsers (Facebook, Instagram) are flaky
  var IOS = /iPad|iPhone|iPod/.test(navigator.userAgent) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
  var IN_APP = /FBAN|FBAV|FB_IAB|Instagram|Messenger/i.test(navigator.userAgent);
  var NO_VOICE = 'الجهاز ده مفيهوش صوت عربي يقرا بيه. نزّل صوت عربي من الإعدادات (على الموبايل: إمكانية الوصول ← تحويل النص لكلام)، أو جرّب من موبايل تاني.';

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
  function stopMsg(text) { gen++; synth.cancel(); setState('idle'); i = 0; msg.textContent = text; }
  function speakNext() {
    if (state !== 'playing') return;
    if (i >= chunks.length) { setState('idle'); i = 0; msg.textContent = 'خلص المقال. شكراً إنك سمعت 🌿'; return; }
    var g = gen, u = new SpeechSynthesisUtterance(chunks[i]);
    live = u; // keep a reference: Chrome drops unreferenced utterances and then never fires onend
    u.lang = voice ? voice.lang : 'ar-EG';
    if (voice) u.voice = voice;
    u.rate = parseFloat(rateSel.value) || 1;
    u.onstart = function () { if (g === gen) { started = true; clearTimeout(watch); } };
    u.onend = function () { if (g !== gen) return; i++; speakNext(); };
    u.onerror = function (e) {
      if (g !== gen || e.error === 'interrupted' || e.error === 'canceled') return;
      if (!started) { stopMsg(NO_VOICE); return; } // nothing ever played: no usable voice on this device
      i++; speakNext();
    };
    if (synth.paused) synth.resume(); // a pause left over from before blocks new speech in Chrome
    synth.speak(u);
  }
  function init() {
    voice = pickVoice();
    box.hidden = false;
  }
  function start(fromStart) {
    if (fromStart) { chunks = textChunks(); i = 0; started = false; }
    gen++;
    var busy = synth.speaking || synth.pending;
    synth.cancel();
    setState('playing');
    // Chrome can swallow a speak() made in the same instant as cancel(); wait a moment only when something was playing
    if (busy) setTimeout(speakNext, 120); else speakNext();
    clearTimeout(watch);
    if (!started) watch = setTimeout(function () { if (state === 'playing' && !started && !synth.speaking) stopMsg(NO_VOICE); }, 4000);
  }
  btn.addEventListener('click', function () {
    msg.textContent = '';
    // pause = stop after remembering the sentence we're on; pause()/resume() are unreliable on Android and iPhone
    if (state === 'playing') { gen++; synth.cancel(); setState('paused'); return; }
    if (state === 'paused') { start(false); return; }
    if (!voice) voice = pickVoice();
    start(true);
    if (!voice) msg.textContent = 'لو مسمعتش صوت عربي، نزّل صوت عربي من إعدادات الموبايل (إمكانية الوصول ← تحويل النص لكلام).';
    else if (IOS) msg.textContent = IN_APP
      ? 'لو مش سامع صوت: اقفل الوضع الصامت في الآيفون، وافتح المقال في Safari (من ⋯ فوق ← فتح في المتصفح).'
      : 'لو مش سامع صوت: اقفل الوضع الصامت في الآيفون وعلّي الصوت.';
  });
  stopBtn.addEventListener('click', function () { gen++; setState('idle'); synth.cancel(); i = 0; });
  rateSel.addEventListener('change', function () {
    if (state === 'playing') start(false);
  });
  window.addEventListener('pagehide', function () { synth.cancel(); });
  if ((synth.getVoices() || []).length) init();
  else { synth.addEventListener ? synth.addEventListener('voiceschanged', init, { once: true }) : (synth.onvoiceschanged = init); setTimeout(function () { if (box.hidden) init(); }, 1500); }
})();
