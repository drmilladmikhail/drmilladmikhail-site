/* خريطة العلاقة — couples test.
   Each person gets a secret link (#t=...). Answers go to the database through rmap_* functions,
   which compare them there; the page only ever receives the summary, never the partner's answers. */
(function () {
  'use strict';
  var URL_ = 'https://putqeswsycwyxxrdcmyh.supabase.co';
  var KEY = 'sb_publishable_Yg7WovbSlye0T9CV8PHbYw_zBuhFR11';
  var root = document.getElementById('rmap');
  if (!root) return;

  var db = null;
  function api(fn, args) {
    if (window.RMAP_MOCK) return window.RMAP_MOCK(fn, args || {});
    if (!db && window.supabase && window.supabase.createClient) {
      db = window.supabase.createClient(URL_, KEY, { auth: { persistSession: false } });
    }
    if (!db) return Promise.reject(new Error('offline'));
    return db.rpc(fn, args || {}).then(function (r) {
      if (r.error) throw r.error;
      return r.data;
    });
  }

  /* ---------- helpers & lifecycle ---------- */
  var AR = '٠١٢٣٤٥٦٧٨٩';
  function ar(n) { return String(n).replace(/\d/g, function (d) { return AR[d]; }); }
  function reducedMotion() {
    return !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);
  }

  var cleanups = [];
  function onLeave(fn) { cleanups.push(fn); }
  function clearEffects() {
    while (cleanups.length) {
      try { cleanups.pop()(); } catch (e) {}
    }
  }

  function el(tag, attrs, kids) {
    var n = document.createElement(tag);
    if (attrs) Object.keys(attrs).forEach(function (k) {
      var v = attrs[k];
      if (v === null || v === undefined || v === false) return;
      if (k === 'text') n.textContent = v;
      else if (k === 'class') n.className = v;
      else if (k === 'html') n.innerHTML = v; /* only ever used with constant markup (icons) */
      else if (k.slice(0, 2) === 'on' && typeof v === 'function') n.addEventListener(k.slice(2), v);
      else n.setAttribute(k, v === true ? '' : String(v));
    });
    (kids || []).forEach(function (c) {
      if (c === null || c === undefined || c === false) return;
      n.appendChild(typeof c === 'string' ? document.createTextNode(c) : c);
    });
    return n;
  }

  function ls(k, v) {
    try {
      if (v === undefined) return JSON.parse(localStorage.getItem(k) || 'null');
      if (v === null) localStorage.removeItem(k); else localStorage.setItem(k, JSON.stringify(v));
    } catch (e) { return null; }
  }

  function show(nodes, opts) {
    opts = opts || {};
    clearEffects();
    root.classList.toggle('rm-wide', !!opts.wide);
    root.textContent = '';
    var screen = el('div', { class: 'rm-screen' });
    nodes.forEach(function (n) { if (n) screen.appendChild(n); });
    root.appendChild(screen);
    if (!opts.noScroll) window.scrollTo(0, 0);
    var h = opts.focusSelector ? root.querySelector(opts.focusSelector) : root.querySelector('h1, h2');
    if (h) {
      h.setAttribute('tabindex', '-1');
      h.focus({ preventScroll: true });
    }
  }

  function fmtCode(c) { c = String(c || ''); return c.length === 8 ? c.slice(0, 4) + '-' + c.slice(4) : c; }
  function pageUrl(q) { return location.origin + location.pathname + (q ? '#' + q : ''); }

  function copy(text, done) {
    function finish() { if (done) done(); }
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(finish, function () { fallbackCopy(text, finish); });
    } else {
      fallbackCopy(text, finish);
    }
  }
  function fallbackCopy(text, done) {
    try {
      var ta = document.createElement('textarea');
      ta.value = text;
      ta.setAttribute('readonly', '');
      ta.style.cssText = 'position:fixed;opacity:0;top:-9999px;left:-9999px';
      document.body.appendChild(ta);
      ta.select();
      var ok = document.execCommand('copy');
      document.body.removeChild(ta);
      if (ok && done) done();
    } catch (e) {}
  }

  /* ---------- inline SVG icons (thin line icons, zero emojis) ---------- */
  var I = {
    back: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 6l6 6-6 6"/></svg>',
    next: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M15 6l-6 6 6 6"/></svg>',
    check: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>',
    clock: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="8.5"/><path d="M12 7.5V12l3 2"/></svg>',
    lock: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="5" y="11" width="14" height="9.5" rx="2.5"/><path d="M8.5 11V8a3.5 3.5 0 0 1 7 0v3"/></svg>',
    link: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10 14a4 4 0 0 0 5.7 0l3-3a4 4 0 0 0-5.7-5.7l-1 1"/><path d="M14 10a4 4 0 0 0-5.7 0l-3 3a4 4 0 0 0 5.7 5.7l1-1"/></svg>',
    copy: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="9" y="9" width="11" height="11" rx="2.5"/><path d="M5 15V6a2 2 0 0 1 2-2h9"/></svg>',
    wa: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 11.8a8.8 8.8 0 0 1-13 7.7L3 21l1.4-4.6A8.8 8.8 0 1 1 21 11.8z"/></svg>',
    two: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="8.5" cy="8.5" r="3"/><circle cx="16.5" cy="15.5" r="3"/><path d="M3.5 19.5c0-2.8 2.2-4.5 5-4.5M20.5 4.5c0 2.8-2.2 4.5-4.8 4.5"/></svg>',
    map: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 6l5-2 6 2 5-2v14l-5 2-6-2-5 2z"/><path d="M9 4v14M15 6v14"/></svg>',
    shield: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3l7 3v5.5c0 4.6-3 8.3-7 9.5-4-1.2-7-4.9-7-9.5V6z"/><path d="M9.5 12l1.8 1.8 3.5-3.6"/></svg>',
    heart: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 20s-7-4.4-7-10a4 4 0 0 1 7-2.6A4 4 0 0 1 19 10c0 5.6-7 10-7 10z"/></svg>',
    print: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M7 8V4h10v4"/><rect x="4" y="8" width="16" height="9" rx="2"/><path d="M7 14h10v6H7z"/></svg>',
    share: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="18" cy="5.5" r="2.5"/><circle cx="6" cy="12" r="2.5"/><circle cx="18" cy="18.5" r="2.5"/><path d="M8.3 10.9l7.4-4.2M8.3 13.1l7.4 4.2"/></svg>',
    phone: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6.5 4h3l1.5 4-2 1.5a11 11 0 0 0 5.5 5.5L16 13l4 1.5v3a2 2 0 0 1-2.2 2A15.5 15.5 0 0 1 4.5 6.2 2 2 0 0 1 6.5 4z"/></svg>',
    chevron: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 9l6 6 6-6"/></svg>',
    spark: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3l1.8 5.2L19 10l-5.2 1.8L12 17l-1.8-5.2L5 10l5.2-1.8z"/></svg>',
    flag: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 21V4m0 0h11l-2.5 4L17 12H6"/></svg>',
    safe: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14"/><circle cx="12" cy="12" r="7.5"/></svg>'
  };

  function icon(name, cls) { return el('span', { class: cls || '', html: I[name] }); }

  var HERO_ART = '<svg role="img" aria-label="دايرتين متداخلتين بتمثل إنت وشريكك والمساحة المشتركة بينكم" viewBox="0 0 320 176">' +
    '<g stroke="#ffffff" stroke-opacity="0.07" stroke-width="1">' +
    '<path d="M16 44H304M16 88H304M16 132H304M64 16V160M160 16V160M256 16V160"/></g>' +
    '<circle cx="122" cy="88" r="64" fill="#2f6f62" fill-opacity="0.72" stroke="#5bc2ac" stroke-opacity="0.45" stroke-width="1.5"/>' +
    '<circle cx="198" cy="88" r="64" fill="#b9862a" fill-opacity="0.62" stroke="#f0cd85" stroke-opacity="0.55" stroke-width="1.5"/>' +
    '<path d="M160 36.2a64 64 0 0 1 0 103.6a64 64 0 0 1 0-103.6z" fill="#f4f6f3" fill-opacity="0.95"/>' +
    '<text x="225" y="93" text-anchor="middle" fill="#ffffff" font-size="14" font-weight="700">إنت</text>' +
    '<text x="95" y="93" text-anchor="middle" fill="#ffffff" font-size="14" font-weight="700">شريكك</text>' +
    '<g transform="translate(152 60)" stroke="#b4532a" stroke-width="2.1" fill="none" stroke-linecap="round" stroke-linejoin="round">' +
    '<path d="M3 24V2h11l-2.6 4.2L14 10.4H3"/></g>' +
    '<circle cx="160" cy="112" r="10.5" fill="#2f6f62"/>' +
    '<path d="M155.5 112l3 3.2 6-6.4" stroke="#ffffff" stroke-width="2" fill="none" stroke-linecap="round" stroke-linejoin="round"/>' +
    '</svg>';

  function failBox(msg) {
    return el('div', { class: 'rm-card rm-stack rm-center' }, [
      el('h2', { class: 'rm-h2', text: 'حصلت مشكلة' }),
      el('p', { class: 'rm-muted', text: msg || 'مش قادرين نوصل للسيرفر دلوقتي. اتأكد من النت وجرّب تاني.' }),
      el('button', { class: 'rm-btn rm-primary', type: 'button', text: 'جرّب تاني', onclick: function () { location.reload(); } })
    ]);
  }

  /* ---------- content ---------- */
  var C = null, ITEMS = [];
  var KIND = { solid: 'أرض صلبة', treasure: 'كنز مستخبي', safe: 'اختلاف آمن', mine: 'لغم' };
  var KIND_ICON = { solid: 'check', treasure: 'spark', safe: 'safe', mine: 'flag' };
  var KIND_DESC = {
    solid: 'متفقين هنا، وكل واحد متوقع من التاني نفس الاختيار. دي مساحة أمان حقيقية بينكم.',
    treasure: 'متفقين في اختياراتكم أكتر ما كل واحد كان فاكر. شاركوا النتيجة دي مع بعض.',
    safe: 'مختلفين في الموقف، بس كل واحد فاهم التاني وواعي بالاختلاف من غير مفاجآت.',
    mine: 'اختلفتوا هنا، وكل واحد كان متوقع إجابة غير اللي شريكه اختارها. اقرأوا دليل التفكيك بهدوء.'
  };

  function loadContent() {
    return fetch('/assets/rmap-content.json', { cache: 'no-cache' }).then(function (r) {
      if (!r.ok) throw new Error('content');
      return r.json();
    }).then(function (c) {
      C = c; ITEMS = [];
      c.axes.forEach(function (ax) { ax.items.forEach(function (it) { ITEMS.push({ ax: ax, it: it }); }); });
    });
  }
  function axisById(id) { for (var i = 0; i < C.axes.length; i++) if (C.axes[i].id === id) return C.axes[i]; return null; }
  function itemById(id) { for (var i = 0; i < ITEMS.length; i++) if (ITEMS[i].it.id === id) return ITEMS[i].it; return null; }

  /* ---------- state ---------- */
  /* The secret link lives in the #fragment (never sent to servers), and is wiped from the address bar
     right away so analytics never record it. It is kept on this device instead. */
  var params = new URLSearchParams(location.hash.slice(1) || location.search);
  var token = params.get('t') || ls('rmap.token');
  if (token && !/^[a-f0-9]{48}$/.test(token)) token = null;
  if (token) ls('rmap.token', token);
  if (location.hash || location.search) history.replaceState(null, '', location.pathname);
  function setToken(t) { token = t; ls('rmap.token', t); }
  function draftKey() { return 'rmap.draft.' + (token || '').slice(0, 12); }

  /* ---------- views ---------- */
  function home() {
    show([
      el('section', { class: 'rm-hero' }, [
        el('div', { class: 'rm-hero-art', html: HERO_ART }),
        el('p', { class: 'rm-kicker', text: 'خريطة العلاقة · اختبار التوافق للاتنين' }),
        el('h1', null, ['فين بتتفقوا؟', el('br'), 'وفين الألغام؟']),
        el('p', { text: 'كل واحد يجاوب لوحده على ٤٥ موقف من الحياة اليومية، وبعدين تطلع لكم خريطة واضحة فيها نقط قوتكم، والخلافات المتوقعة، وإزاي تتكلموا فيها من غير خناق.' })
      ]),
      el('ul', { class: 'rm-feats' }, [
        el('li', null, [
          el('span', { class: 'rm-feat-ico', html: I.two }),
          el('div', null, [
            el('b', { text: 'كل واحد يجاوب لوحده' }),
            el('small', { text: 'مفيش تأثير على إجابات التاني' })
          ])
        ]),
        el('li', null, [
          el('span', { class: 'rm-feat-ico', html: I.map }),
          el('div', null, [
            el('b', { text: 'خريطة وحلول عملية' }),
            el('small', { text: '٩ محاور وجمل تبدأوا بيها الكلام' })
          ])
        ]),
        el('li', null, [
          el('span', { class: 'rm-feat-ico', html: I.shield }),
          el('div', null, [
            el('b', { text: 'إجاباتك محدش يشوفها' }),
            el('small', { text: 'بيطلع الملخص المشترك بس' })
          ])
        ])
      ]),
      el('div', { class: 'rm-dock' }, [
        el('button', { class: 'rm-btn rm-primary', type: 'button', onclick: nameView }, ['ابدأ واعمل كود دعوة', icon('next')]),
        el('button', { class: 'rm-btn rm-ghost', type: 'button', text: 'معايا كود من شريكي', onclick: function () { joinView(''); } }),
        el('p', { class: 'rm-small rm-muted rm-center', style: 'margin:0', text: 'حوالي ٢٠ دقيقة لكل واحد. أداة للحوار والوعي، مش تشخيص ولا بديل عن العلاج.' })
      ])
    ], { wide: true });
  }

  function nameField(id) {
    return el('div', { class: 'rm-field' }, [
      el('label', { for: id, text: 'اسمك أو اسم الدلع (اختياري)' }),
      el('input', { id: id, type: 'text', maxlength: '30', autocomplete: 'given-name', placeholder: 'مثلاً: نور' }),
      el('p', { class: 'rm-small rm-muted', style: 'margin:0', text: 'هيظهر لشريكك في التقرير بس. ممكن تسيبه فاضي.' })
    ]);
  }

  function topBack(fn) {
    return el('div', { class: 'rm-top' }, [
      el('button', { class: 'rm-round', type: 'button', 'aria-label': 'رجوع', html: I.back, onclick: fn }),
      el('span')
    ]);
  }

  function nameView() {
    var err = el('p', { class: 'rm-error', role: 'alert' });
    var btn = el('button', { class: 'rm-btn rm-primary', type: 'submit' }, ['اعمل الكود', icon('next')]);
    var inp = nameField('rm-name');
    var form = el('form', { class: 'rm-card rm-stack', onsubmit: function (e) {
      e.preventDefault(); btn.disabled = true; err.textContent = '';
      api('rmap_create', { p_name: form.querySelector('#rm-name').value }).then(function (r) {
        if (!r || !r.token) throw new Error('x');
        setToken(r.token); ls(draftKey(), null);
        route();
      }).catch(function () { btn.disabled = false; err.textContent = 'مقدرناش نعمل الكود. اتأكد من النت وجرّب تاني.'; });
    } }, [
      el('h1', { class: 'rm-h1', text: 'قبل ما نبدأ' }),
      el('p', { class: 'rm-muted', style: 'margin:0', text: 'هنعمل كود دعوة خاص بيكم انتو الاتنين، وكل واحد هيدخل برابطه الخاص.' }),
      el('p', { class: 'rm-small', role: 'note', style: 'margin:0;font-weight:600;line-height:1.8', text: 'لو إنت أو شريكك عملتوا كود قبل كده، متعملش كود جديد. افتح رابطك الخاص، أو ادخل بكود شريكك.' }),
      inp, err, btn
    ]);
    show([topBack(home), form]);
  }

  function extractCode(raw) {
    var s = String(raw || '');
    var m = s.match(/join=([A-Za-z0-9-]{4,12})/i);
    if (m) s = m[1];
    return s.toUpperCase().replace(/[^A-Z0-9]/g, '').slice(0, 8);
  }

  function joinView(code) {
    var err = el('p', { class: 'rm-error', role: 'alert' });
    var btn = el('button', { class: 'rm-btn rm-primary', type: 'submit' }, ['ادخل وابدأ', icon('next')]);
    var initial = extractCode(code);
    var boxes = [];
    var otpRow = el('div', { class: 'rm-otp', role: 'group', 'aria-labelledby': 'rm-code-lbl' });

    function readBoxes() {
      return boxes.map(function (b) { return b.value.toUpperCase().replace(/[^A-Z0-9]/g, '').slice(0, 1); }).join('');
    }
    function syncBoxStyle(b) {
      b.classList.toggle('filled', b.value.length > 0);
    }
    function fillFrom(startIdx, str) {
      var chars = extractCode(str);
      if (!chars) return;
      var pos = startIdx;
      if (chars.length >= 6 || String(str || '').indexOf('join=') !== -1 || String(str || '').indexOf('-') !== -1) {
        pos = 0;
      }
      for (var k = 0; k < chars.length && pos + k < 8; k++) {
        boxes[pos + k].value = chars[k];
        syncBoxStyle(boxes[pos + k]);
      }
      var nextFocus = Math.min(pos + chars.length, 7);
      if (readBoxes().length === 8) {
        var nameInput = document.getElementById('rm-jname');
        if (nameInput) nameInput.focus();
      } else {
        boxes[nextFocus].focus();
      }
      err.textContent = '';
    }

    for (var idx = 0; idx < 8; idx++) {
      if (idx === 4) otpRow.appendChild(el('span', { class: 'rm-otp-dash', 'aria-hidden': 'true', text: '-' }));
      (function (pos) {
        var box = el('input', {
          id: pos === 0 ? 'rm-code' : null,
          class: 'rm-otp-box',
          type: 'text',
          maxlength: '8',
          autocomplete: 'off',
          autocapitalize: 'characters',
          spellcheck: 'false',
          inputmode: 'text',
          'aria-label': 'الحرف ' + ar(pos + 1) + ' من ٨ في كود الدعوة',
          value: initial[pos] || ''
        });
        syncBoxStyle(box);

        box.addEventListener('input', function () {
          var raw = box.value;
          var clean = raw.toUpperCase().replace(/[^A-Z0-9]/g, '');
          if (clean.length > 1) {
            box.value = '';
            fillFrom(pos, raw);
            return;
          }
          box.value = clean;
          syncBoxStyle(box);
          err.textContent = '';
          if (clean && pos < 7) boxes[pos + 1].focus();
        });

        box.addEventListener('keydown', function (e) {
          if (e.key === 'Backspace') {
            if (box.value) {
              box.value = '';
              syncBoxStyle(box);
            } else if (pos > 0) {
              boxes[pos - 1].value = '';
              syncBoxStyle(boxes[pos - 1]);
              boxes[pos - 1].focus();
            }
            e.preventDefault();
          } else if (e.key === 'ArrowLeft' && pos > 0) {
            e.preventDefault();
            boxes[pos - 1].focus();
          } else if (e.key === 'ArrowRight' && pos < 7) {
            e.preventDefault();
            boxes[pos + 1].focus();
          }
        });

        box.addEventListener('paste', function (e) {
          var text = (e.clipboardData || window.clipboardData).getData('text');
          if (!text) return;
          e.preventDefault();
          fillFrom(pos, text);
        });

        box.addEventListener('focus', function () { box.select(); });
        boxes.push(box);
        otpRow.appendChild(box);
      })(idx);
    }

    var form = el('form', { class: 'rm-card rm-stack', onsubmit: function (e) {
      e.preventDefault();
      var c = readBoxes();
      if (c.length < 8) {
        err.textContent = 'اكتب أو الصق الكود الكامل (٨ حروف وأرقام).';
        for (var j = 0; j < 8; j++) { if (!boxes[j].value) { boxes[j].focus(); break; } }
        return;
      }
      btn.disabled = true; err.textContent = '';
      api('rmap_join', { p_code: c, p_name: form.querySelector('#rm-jname').value }).then(function (r) {
        if (r && r.token) { setToken(r.token); ls(draftKey(), null); return route(); }
        btn.disabled = false;
        err.textContent = r && r.error === 'full'
          ? 'الكود ده اتستخدم قبل كده من شخصين. لو الكود ده بتاعك، افتح الرابط الخاص بيك.'
          : 'الكود ده مش صحيح أو انتهى. اتأكد منه مع شريكك.';
      }).catch(function () { btn.disabled = false; err.textContent = 'مقدرناش نوصل للسيرفر. جرّب تاني.'; });
    } }, [
      el('h1', { class: 'rm-h1', text: 'ادخل بكود شريكك' }),
      el('div', { class: 'rm-otp-wrap' }, [
        el('div', { class: 'rm-otp-head' }, [
          el('label', { id: 'rm-code-lbl', for: 'rm-code', text: 'كود الدعوة (٨ خانات)' }),
          el('span', { class: 'rm-otp-hint', text: 'تقدر تلصق الكود أو الرابط مباشرة' })
        ]),
        otpRow
      ]),
      nameField('rm-jname'), err, btn
    ]);
    show([topBack(function () { params = new URLSearchParams(''); home(); }), form]);
  }

  function personRow(ok, who, line) {
    return el('div', { class: 'rm-person' }, [
      el('span', { class: 'rm-dot ' + (ok ? 'ok' : 'wait'), html: ok ? I.check : I.clock }),
      el('div', null, [el('b', { text: who }), el('span', { text: line })])
    ]);
  }

  function inviteBlock(st) {
    var joinUrl = pageUrl('join=' + st.code);
    var formatted = fmtCode(st.code);
    var msg = 'تعالى نعمل اختبار «خريطة العلاقة» مع بعض. كل واحد بيجاوب لوحده، وبعدين بتطلع لنا خريطة فيها نقط قوتنا والخلافات اللي محتاجين نتكلم فيها.\nادخل من هنا: ' + joinUrl + '\nأو اكتب الكود: ' + formatted;

    var copyCodeBtn = el('button', { class: 'rm-copy', type: 'button', onclick: function () {
      copy(formatted, function () {
        copyCodeBtn.textContent = 'اتنسخ الكود';
        setTimeout(function () {
          copyCodeBtn.textContent = '';
          copyCodeBtn.appendChild(icon('copy'));
          copyCodeBtn.appendChild(document.createTextNode('انسخ الكود'));
        }, 1800);
      });
    } }, [icon('copy'), 'انسخ الكود']);

    var copyLinkBtn = el('button', { class: 'rm-copy', type: 'button', onclick: function () {
      copy(joinUrl, function () {
        copyLinkBtn.textContent = 'اتنسخ الرابط';
        setTimeout(function () {
          copyLinkBtn.textContent = '';
          copyLinkBtn.appendChild(icon('link'));
          copyLinkBtn.appendChild(document.createTextNode('انسخ الرابط'));
        }, 1800);
      });
    } }, [icon('link'), 'انسخ الرابط']);

    return el('section', { class: 'rm-ticket', 'aria-label': 'تذكرة كود الدعوة' }, [
      el('div', { class: 'rm-ticket-accent', 'aria-hidden': 'true' }),
      el('div', { class: 'rm-ticket-top' }, [
        el('div', { class: 'rm-ticket-meta' }, [
          el('span', { class: 'rm-ticket-tag' }, [icon('link'), 'تذكرة دعوة الشريك']),
          el('span', { class: 'rm-ticket-sub', text: 'صالحة ٩٠ يوم' })
        ]),
        el('div', { class: 'rm-code-box' }, [
          el('b', { text: formatted }),
          el('div', { class: 'rm-code-actions' }, [copyCodeBtn, copyLinkBtn])
        ])
      ]),
      el('div', { class: 'rm-ticket-tear', 'aria-hidden': 'true' }, [el('span'), el('span')]),
      el('div', { class: 'rm-ticket-bottom' }, [
        el('a', { class: 'rm-btn rm-primary', href: 'https://wa.me/?text=' + encodeURIComponent(msg), target: '_blank', rel: 'noopener' }, [icon('wa'), 'ابعت الدعوة على واتساب'])
      ])
    ]);
  }

  function privateLinkNote() {
    var b = el('button', { class: 'rm-link-btn', type: 'button', text: 'انسخ رابطك الخاص', onclick: function () {
      copy(pageUrl('t=' + token), function () {
        b.textContent = 'الرابط الخاص اتنسخ';
        setTimeout(function () { b.textContent = 'انسخ رابطك الخاص'; }, 2200);
      });
    } });
    return el('p', { class: 'rm-small rm-muted rm-center', style: 'margin:0' }, [
      'رابطك الخاص هو اللي بيرجّعك لنتيجتك. احفظه عندك ومتبعتهوش لحد. ', b
    ]);
  }

  function inviteView(st) {
    var draft = ls(draftKey());
    var started = draft && draft.answers && Object.keys(draft.answers).length;
    show([
      el('div', { class: 'rm-stack rm-center', style: 'padding:4px 8px 6px' }, [
        el('span', { class: 'rm-icon', html: I.link }),
        el('h1', { class: 'rm-h1', text: st.slot === 1 ? 'ابعت الكود لشريكك' : 'أهلاً بيك' }),
        el('p', { class: 'rm-muted', style: 'margin:0;line-height:1.8', text: st.slot === 1
          ? 'أول ما يدخل بالكود، الاتنين تقدروا تجاوبوا في نفس الوقت أو في أوقات مختلفة. وكل واحد بيجاوب لوحده.'
          : 'دخلت مع ' + (st.partner_name || 'شريكك') + '. جاوب لوحدك وبصراحة، مفيش إجابة صح وإجابة غلط.' })
      ]),
      st.slot === 1 ? inviteBlock(st) : null,
      el('section', { class: 'rm-card rm-people', 'aria-label': 'حالة الاتنين' }, [
        personRow(true, st.name ? 'إنت (' + st.name + ')' : 'إنت', started ? 'بدأت تجاوب' : 'جاهز تبدأ'),
        personRow(st.partner_done, st.partner_name || 'شريكك',
          !st.partner_joined ? 'مستنيينه يدخل بالكود' : (st.partner_done ? 'خلّص إجاباته' : 'دخل، ولسه بيجاوب'))
      ]),
      el('div', { class: 'rm-stack' }, [
        el('button', { class: 'rm-btn rm-dark', type: 'button', onclick: function () { quiz(st); } }, [started ? 'كمّل إجاباتك' : 'ابدأ إجاباتك دلوقتي', icon('next')]),
        privateLinkNote()
      ])
    ]);
  }

  /* ---------- quiz (smooth animated progress + 350ms auto-advance + 1/2/3 shortcuts) ---------- */
  var STEP = [
    { t: 'إنت هتعمل إيه؟', h: 'مفيش إجابة صح وإجابة غلط. اختار الأقرب ليك.', label: 'رأيك', c: '#2f6f62', s: '#eaf3f0' },
    { t: 'وشريكك… تفتكر هيختار إيه؟', h: 'خمّن بس، مش لازم تكون متأكد.', label: 'تخمينك لشريكك', c: '#7e5814', s: '#fbf4e4' },
    { t: 'الموضوع ده مهم ليك قد إيه؟', h: 'ده بيساعدنا نعرف أنهي اختلاف محتاج اهتمام أكتر.', label: 'الأهمية', c: '#18233a', s: '#eef1f6' }
  ];
  var WEIGHTS = ['مش فارق معايا كتير', 'مهم شوية', 'مهم جداً'];
  var MARKS = ['أ', 'ب', 'ج'];
  var KEY_MAP = { '1': 0, '١': 0, '2': 1, '٢': 1, '3': 2, '٣': 2 };

  function quiz(st) {
    var d = ls(draftKey()) || {};
    var answers = d.answers || {};
    var i = Math.min(Math.max(d.i || 0, 0), ITEMS.length);
    var step = Math.min(Math.max(d.step || 0, 0), 2);
    var busy = false, timer = null, lastSceneIdx = -1;
    var total = ITEMS.length;

    /* questions may be added while someone is mid-way: never skip an unanswered one */
    var first = ITEMS.findIndex(function (x) { var a = answers[x.it.id]; return !(a && a.w); });
    if (first >= 0 && first < i) { i = first; step = 0; }

    function save() { ls(draftKey(), { answers: answers, i: i, step: step }); }

    if (i >= total) return safetyView(st, answers);

    var backBtn = el('button', { class: 'rm-round', type: 'button', 'aria-label': 'السؤال اللي فات', html: I.back, onclick: prev });
    var countEl = el('span', { class: 'rm-count' });
    var laterBtn = el('button', { class: 'rm-link-btn', type: 'button', text: 'كمّل بعدين', onclick: function () { save(); route(); } });
    var barFill = el('i', { style: 'width:0%' });
    var barWrap = el('div', { class: 'rm-bar', role: 'progressbar', 'aria-label': 'التقدم', 'aria-valuemin': '0', 'aria-valuemax': String(total * 3), 'aria-valuenow': '0' }, [barFill]);
    var sceneSlot = el('div');
    var stepsSlot = el('div', { class: 'rm-steps', 'aria-hidden': 'true' });
    var qSlot = el('div', { class: 'rm-q' });
    var lockText = el('span');
    var lockEl = el('p', { class: 'rm-lock' }, [icon('lock'), lockText]);

    show([
      el('div', { class: 'rm-top' }, [backBtn, countEl, laterBtn]),
      barWrap,
      sceneSlot,
      stepsSlot,
      qSlot,
      lockEl
    ]);

    function onKeyDown(e) {
      if (busy || e.metaKey || e.ctrlKey || e.altKey) return;
      var tag = e.target && e.target.tagName;
      if (tag === 'INPUT' || tag === 'TEXTAREA') return;
      if (Object.prototype.hasOwnProperty.call(KEY_MAP, e.key)) {
        e.preventDefault();
        pick(KEY_MAP[e.key]);
      }
    }
    document.addEventListener('keydown', onKeyDown);
    onLeave(function () {
      document.removeEventListener('keydown', onKeyDown);
      if (timer) { clearTimeout(timer); timer = null; }
    });

    function renderStep(isInitial) {
      if (i >= total) return safetyView(st, answers);
      var cur = ITEMS[i], ax = cur.ax, it = cur.it, S = STEP[step];
      var a = answers[it.id] || {};
      var picked = step === 0 ? a.me : step === 1 ? a.guess : (a.w ? a.w - 1 : undefined);
      var opts = step === 2 ? WEIGHTS : it.o;
      var doneSteps = i * 3 + step;
      var pct = Math.round((doneSteps / (total * 3)) * 100);

      backBtn.disabled = i === 0 && step === 0;
      countEl.textContent = 'الموقف ' + ar(i + 1) + ' من ' + ar(total);
      barWrap.setAttribute('aria-valuenow', String(doneSteps));
      barFill.style.width = pct + '%';

      root.style.setProperty('--rm-accent', S.c);
      root.style.setProperty('--rm-accent-s', S.s);

      if (lastSceneIdx !== i) {
        lastSceneIdx = i;
        sceneSlot.textContent = '';
        sceneSlot.appendChild(el('section', { class: 'rm-scene rm-q-anim' }, [
          el('div', { class: 'rm-scene-top' }, [
            el('span', { class: 'rm-chip', text: ax.name }),
            el('span', { text: 'تخيّل الموقف ده' })
          ]),
          ax.art ? el('img', { src: ax.art, alt: '', width: '320', height: '130', style: 'display:block;width:100%;height:auto;border-radius:14px;margin:8px 0' }) : null,
          el('p', { text: it.s })
        ]));
      }

      stepsSlot.textContent = '';
      STEP.forEach(function (x, k) {
        stepsSlot.appendChild(el('div', { class: k < step ? 'done' : (k === step ? 'now' : '') }, [el('i'), x.label]));
      });

      var list = el('div', { class: 'rm-opts', role: 'radiogroup', 'aria-labelledby': 'rm-qt' });
      opts.forEach(function (t, k) {
        var on = picked === k;
        list.appendChild(el('button', {
          class: 'rm-opt',
          type: 'button',
          role: 'radio',
          'aria-checked': on ? 'true' : 'false',
          onclick: function () { pick(k); }
        }, [
          el('span', { class: 'm', html: on ? I.check : null, text: on ? null : (step === 2 ? ar(k + 1) : MARKS[k]) }),
          el('span', { class: 'rm-opt-txt', text: step === 1 ? '«' + t + '»' : t }),
          el('span', { class: 'rm-key', 'aria-hidden': 'true', text: String(k + 1) })
        ]));
      });

      qSlot.textContent = '';
      var qTitle = el('h2', { id: 'rm-qt', text: S.t });
      qSlot.appendChild(el('div', { class: 'rm-q-anim' }, [
        ax.shared && step === 0 ? el('p', { class: 'rm-shared', text: 'إجابتك على المواقف دي هتظهر لشريكك في «دليل الصلح»، عشان يعرف يصالحك صح.' }) : null,
        qTitle,
        el('p', { style: 'margin:4px 0 16px;font-size:14px;color:var(--rm-muted)', text: S.h }),
        list
      ]));

      lockText.textContent = ax.shared ? 'باقي إجاباتك محدش هيشوفها' : 'شريكك مش هيشوف إجاباتك';

      if (!isInitial) {
        qTitle.setAttribute('tabindex', '-1');
        qTitle.focus({ preventScroll: true });
      }
    }

    function pick(k) {
      if (busy) return;
      busy = true;
      var id = ITEMS[i].it.id, a = answers[id] || {};
      if (step === 0) a.me = k; else if (step === 1) a.guess = k; else a.w = k + 1;
      answers[id] = a;

      var btns = qSlot.querySelectorAll('.rm-opt');
      btns.forEach(function (b, n) {
        var active = n === k;
        b.setAttribute('aria-checked', active ? 'true' : 'false');
        var mark = b.querySelector('.m');
        if (mark) {
          if (active) {
            mark.textContent = '';
            mark.innerHTML = I.check;
          } else {
            mark.textContent = step === 2 ? ar(n + 1) : MARKS[n];
          }
        }
      });

      timer = setTimeout(function () {
        timer = null;
        if (step < 2) step++; else { step = 0; i++; }
        save();
        busy = false;
        renderStep(false);
      }, 350);
    }

    function prev() {
      if (busy) return;
      if (step > 0) step--; else if (i > 0) { i--; step = 2; }
      save();
      renderStep(false);
    }

    renderStep(true);
  }

  function safetyView(st, answers) {
    var res = {};
    var items = C.safety.items;
    var sendBtn = el('button', { class: 'rm-btn rm-primary', type: 'button', disabled: true }, ['ابعت إجاباتي', icon('next')]);
    var err = el('p', { class: 'rm-error', role: 'alert' });
    function refresh() { sendBtn.disabled = items.some(function (q) { return res[q.id] === undefined; }); }

    var box = el('section', { class: 'rm-card' }, items.map(function (q) {
      var group = el('div', { class: 'rm-yn', role: 'radiogroup', 'aria-label': q.s });
      ['أيوه', 'لأ', 'مش عايز أجاوب'].forEach(function (t, k) {
        group.appendChild(el('button', {
          class: 'rm-opt',
          type: 'button',
          role: 'radio',
          'aria-checked': 'false',
          text: t,
          onclick: function () {
            res[q.id] = k;
            group.querySelectorAll('.rm-opt').forEach(function (b, n) { b.setAttribute('aria-checked', n === k ? 'true' : 'false'); });
            refresh();
          }
        }));
      });
      return el('div', { class: 'rm-safe-q' }, [el('p', { text: q.s }), group]);
    }));

    sendBtn.addEventListener('click', function () {
      sendBtn.disabled = true; err.textContent = '';
      var flag = items.some(function (q) { return res[q.id] === 0; });
      api('rmap_submit', { p_token: token, p_answers: answers, p_safety: flag }).then(function (r) {
        if (!r || !r.ok) throw new Error('x');
        ls(draftKey(), null);
        route();
      }).catch(function () { sendBtn.disabled = false; err.textContent = 'مقدرناش نبعت الإجابات. إجاباتك محفوظة على الجهاز ده، جرّب تاني.'; });
    });

    root.style.setProperty('--rm-accent', '#18233a');
    root.style.setProperty('--rm-accent-s', '#eef1f6');
    show([
      el('div', { class: 'rm-top' }, [
        el('button', { class: 'rm-round', type: 'button', 'aria-label': 'رجوع للأسئلة', html: I.back, onclick: function () {
          ls(draftKey(), { answers: answers, i: ITEMS.length - 1, step: 2 }); quiz(st);
        } }),
        el('span', { class: 'rm-count', text: 'خطوة أخيرة' }),
        el('span')
      ]),
      el('div', { class: 'rm-stack' }, [
        el('h1', { class: 'rm-h1', text: 'أسئلة أمانك' }),
        el('p', { class: 'rm-muted', style: 'margin:0;line-height:1.8', text: C.safety.intro }),
        box, err, sendBtn
      ])
    ]);
  }

  /* ---------- after submit ---------- */
  function helpView() {
    show([el('div', { class: 'rm-stack' }, [
      el('div', { class: 'rm-stack rm-center', style: 'padding:4px 8px' }, [
        el('span', { class: 'rm-icon', html: I.shield }),
        el('h1', { class: 'rm-h1', text: 'سلامتك أهم حاجة' })
      ]),
      el('div', { class: 'rm-help' }, [
        el('p', { style: 'margin:0;line-height:1.85', text: 'شكراً على صراحتك. من إجاباتك، ممكن يكون في العلاقة خوف أو أذى، وده مش «خلاف عادي» يتحل باختبار. انت تستاهل تكون في أمان.' }),
        el('p', { style: 'margin:0;line-height:1.85', text: 'عشان كده مش هنعمل تقرير مشترك. وشريكك هيفضل شايف إنك لسه مخلّصتش، ومش هيعرف حاجة عن إجاباتك.' }),
        el('a', { class: 'tel', href: 'tel:16328' }, [
          el('span', null, [icon('phone'), 'الخط الساخن للدعم النفسي (مصر)']),
          el('bdi', { dir: 'ltr', text: '16328' })
        ]),
        el('a', { class: 'tel', href: 'tel:123' }, [
          el('span', null, [icon('phone'), 'الإسعاف (مصر)']),
          el('bdi', { dir: 'ltr', text: '123' })
        ]),
        el('a', { class: 'rm-btn rm-primary', href: '/help-now/' }, ['أرقام الدعم في باقي الدول', icon('next')]),
        el('p', { class: 'rm-small rm-muted', style: 'margin:0', text: 'لو في خطر دلوقتي، كلّم الطوارئ فوراً. وزرار «اخرج بسرعة» فوق بيقفل الصفحة لو حد دخل عليك.' })
      ]),
      deleteBlock('لو مسحت الاختبار، الرابط هيبطّل يشتغل عند شريكك كمان.')
    ])]);
  }

  function waitView(st) {
    show([
      el('div', { class: 'rm-stack rm-center', style: 'padding:4px 8px 6px' }, [
        el('div', { class: 'rm-wait-anim', 'aria-hidden': 'true' }, [
          el('span', { class: 'rm-wait-ring' }),
          el('span', { class: 'rm-wait-ring r2' }),
          el('span', { class: 'rm-wait-core', html: I.check })
        ]),
        el('h1', { class: 'rm-h1', text: 'إجاباتك وصلت' }),
        el('p', { class: 'rm-muted', style: 'margin:0;line-height:1.8', text: 'خريطتكم هتظهر أول ما ' + (st.partner_name || 'شريكك') + ' يخلّص. افتح رابطك الخاص في أي وقت.' })
      ]),
      st.slot === 1 && !st.partner_joined ? inviteBlock(st) : null,
      el('section', { class: 'rm-card rm-people', 'aria-label': 'حالة الاتنين' }, [
        personRow(true, st.name ? 'إنت (' + st.name + ')' : 'إنت', 'خلّصت إجاباتك'),
        personRow(false, st.partner_name || 'شريكك', st.partner_joined ? 'دخل، ولسه بيجاوب' : 'لسه مادخلش بالكود')
      ]),
      st.code ? el('p', { class: 'rm-small rm-center', style: 'margin:0;line-height:1.8' }, [
        'اتأكدوا إن شريكك على نفس الكود: ',
        el('b', { dir: 'ltr', text: fmtCode(st.code) })
      ]) : null,
      el('div', { class: 'rm-stack' }, [
        el('button', { class: 'rm-btn rm-outline', type: 'button', text: 'شوف لو خلّص', onclick: route }),
        privateLinkNote()
      ])
    ]);
    var t = setTimeout(function () { if (!document.hidden && root.querySelector('.rm-people')) route(); }, 30000);
    onLeave(function () { clearTimeout(t); });
  }

  function deleteBlock(warn) {
    var box = el('div', { class: 'rm-center rm-noprint' });
    var b = el('button', { class: 'rm-link-btn rm-danger', type: 'button', text: 'امسح الاختبار وكل الإجابات', onclick: function () {
      box.textContent = '';
      box.appendChild(el('div', { class: 'rm-card rm-stack' }, [
        el('p', { style: 'margin:0;font-weight:600', text: 'متأكد من المسح؟ هيتمسح الاختبار كله للاتنين، ومش هينفع يرجع. ' + (warn || '') }),
        el('div', { class: 'rm-row' }, [
          el('button', { class: 'rm-btn rm-outline rm-danger', type: 'button', text: 'أيوه، امسح', onclick: function () {
            api('rmap_delete', { p_token: token }).then(function () {
              ls(draftKey(), null); setToken(null);
              show([el('div', { class: 'rm-card rm-stack rm-center' }, [
                el('h1', { class: 'rm-h1', text: 'اتمسح' }),
                el('p', { class: 'rm-muted', text: 'الاختبار وكل الإجابات اتمسحوا.' }),
                el('a', { class: 'rm-btn rm-primary', href: '/' }, ['الصفحة الرئيسية'])
              ])]);
            }).catch(function () { box.textContent = 'مقدرناش نمسح دلوقتي. جرّب تاني.'; });
          } }),
          el('button', { class: 'rm-btn rm-outline', type: 'button', text: 'لأ', onclick: function () { box.textContent = ''; box.appendChild(b); } })
        ])
      ]));
    } });
    box.appendChild(b);
    return box;
  }

  /* ---------- report (count-up KPIs + interactive 9-axis map + expandable mines) ---------- */
  var REPAIR_LABEL = { repair1: 'اللي بيهدّي بعد الخناقة', repair2: 'أكتر جملة مريحة', repair3: 'أكتر حاجة بتعصّب وقت الزعل', repair4: 'مين يبدأ الصلح', repair5: 'إمتى يحس إن الموضوع خلص' };

  function animateCount(node, target) {
    if (reducedMotion() || target <= 0 || !window.requestAnimationFrame) {
      node.textContent = ar(target);
      return;
    }
    var start = null, dur = 680, rafId = 0;
    function step(ts) {
      if (!start) start = ts;
      var p = Math.min((ts - start) / dur, 1);
      var eased = 1 - Math.pow(1 - p, 3);
      node.textContent = ar(Math.round(eased * target));
      if (p < 1) rafId = requestAnimationFrame(step);
    }
    node.textContent = ar(0);
    rafId = requestAnimationFrame(step);
    onLeave(function () { if (rafId) cancelAnimationFrame(rafId); });
  }

  function reportView(st, R) {
    var me = R.slot, other = me === 1 ? 2 : 1;
    var myName = (R.names && R.names[me]) || 'إنت';
    var pName = (R.names && R.names[other]) || 'شريكك';
    var ids = C.axes.map(function (a) { return a.id; }).filter(function (id) { return R.axes[id]; });
    var count = { solid: 0, treasure: 0, safe: 0, mine: 0 };
    ids.forEach(function (id) { count[R.axes[id].k]++; });
    var mines = ids.filter(function (id) { return R.axes[id].k === 'mine'; })
      .sort(function (x, y) { return (R.axes[y].sev || 0) - (R.axes[x].sev || 0); });
    var safes = ids.filter(function (id) { return R.axes[id].k === 'safe'; });
    var strong = ids.filter(function (id) { return R.axes[id].k === 'solid' || R.axes[id].k === 'treasure'; });
    var date = new Date(R.at || Date.now()).toLocaleDateString('ar-EG', { year: 'numeric', month: 'long', day: 'numeric' });

    var activeFilter = 'all';
    var selectedAxis = mines.length ? mines[0] : ids[0];
    var sumButtons = {};
    var filterButtons = {};
    var tileButtons = {};
    var mineCardRefs = {};
    var detailBox = el('div', { class: 'rm-axis-detail', role: 'region', 'aria-live': 'polite' });

    var sumAnimate = [];
    var sumRow = el('div', { class: 'rm-sum' }, ['solid', 'treasure', 'safe', 'mine'].map(function (k) {
      var num = el('b', { text: ar(count[k]) });
      sumAnimate.push({ node: num, target: count[k] });
      var btn = el('button', {
        class: 'rm-sum-card',
        type: 'button',
        'aria-pressed': 'false',
        onclick: function () { setFilter(activeFilter === k ? 'all' : k); }
      }, [
        el('span', { class: 'rm-sum-dot k-' + k, 'aria-hidden': 'true' }),
        num,
        el('span', { text: KIND[k] })
      ]);
      sumButtons[k] = btn;
      return btn;
    }));

    var filterBar = el('div', { class: 'rm-map-filters', role: 'group', 'aria-label': 'تصفية المحاور' });
    [['all', 'الكل (' + ar(ids.length) + ')'], ['solid', KIND.solid], ['treasure', KIND.treasure], ['safe', KIND.safe], ['mine', KIND.mine]].forEach(function (pair) {
      var fk = pair[0];
      var fb = el('button', {
        class: 'rm-filter-btn',
        type: 'button',
        'aria-pressed': fk === 'all' ? 'true' : 'false',
        text: pair[1],
        onclick: function () { setFilter(fk); }
      });
      filterButtons[fk] = fb;
      filterBar.appendChild(fb);
    });

    var mapGrid = el('div', { class: 'rm-map' }, ids.map(function (id) {
      var k = R.axes[id].k;
      var ax = axisById(id);
      var tile = el('button', {
        class: 'rm-tile k-' + k,
        type: 'button',
        'aria-pressed': id === selectedAxis ? 'true' : 'false',
        onclick: function () { selectAxis(id); }
      }, [
        el('span', { class: 'rm-tile-top' }, [
          el('span', { class: 'rm-tile-ico', html: I[KIND_ICON[k]] }),
          el('span', { class: 'rm-tile-kind', text: KIND[k] })
        ]),
        el('span', { text: ax.name })
      ]);
      tileButtons[id] = tile;
      return tile;
    }));

    function setFilter(fk) {
      activeFilter = fk;
      Object.keys(sumButtons).forEach(function (k) {
        sumButtons[k].setAttribute('aria-pressed', fk === k ? 'true' : 'false');
      });
      Object.keys(filterButtons).forEach(function (k) {
        filterButtons[k].setAttribute('aria-pressed', fk === k ? 'true' : 'false');
      });
      ids.forEach(function (id) {
        var match = fk === 'all' || R.axes[id].k === fk;
        tileButtons[id].classList.toggle('is-dim', !match);
      });
      if (fk !== 'all' && R.axes[selectedAxis] && R.axes[selectedAxis].k !== fk) {
        for (var j = 0; j < ids.length; j++) {
          if (R.axes[ids[j]].k === fk) { selectAxis(ids[j]); break; }
        }
      }
    }

    function selectAxis(id) {
      selectedAxis = id;
      ids.forEach(function (x) {
        tileButtons[x].setAttribute('aria-pressed', x === id ? 'true' : 'false');
      });
      renderDetail(id);
    }

    function renderDetail(id) {
      var ax = axisById(id), data = R.axes[id];
      if (!ax || !data) return;
      var k = data.k;
      var bodyText = k === 'solid' ? ax.strength : (k === 'mine' ? ax.why : KIND_DESC[k]);
      detailBox.textContent = '';
      detailBox.appendChild(el('div', { class: 'rm-axis-detail-head' }, [
        el('h3', { text: ax.name }),
        el('span', { class: 'rm-axis-pill k-' + k, text: KIND[k] })
      ]));
      detailBox.appendChild(el('p', { text: bodyText }));
      detailBox.appendChild(el('p', { class: 'rm-axis-ask', text: 'سؤال للحوار: ' + ax.ask }));
      if (k === 'mine' && mineCardRefs[id]) {
        detailBox.appendChild(el('button', {
          class: 'rm-btn rm-outline rm-noprint',
          type: 'button',
          text: 'افتح دليل التفكيك لمحور «' + ax.name + '»',
          onclick: function () { mineCardRefs[id].openAndScroll(); }
        }));
      }
    }

    var nodes = [];
    nodes.push(el('p', { class: 'rm-print-only', style: 'margin:0 0 8px;font-weight:700', text: 'drmilladmikhail.com · د. ميلاد ميخائيل · ' + date }));
    nodes.push(el('header', { class: 'rm-rep-head' }, [
      el('div', { class: 'rm-rep-title-row' }, [
        el('div', null, [
          el('h1', { class: 'rm-h1', text: 'خريطة علاقتكم' }),
          el('p', { class: 'rm-rep-meta', text: (myName === 'إنت' ? 'إنت' : myName) + ' و' + pName + ' · ' + date })
        ]),
        el('span', { class: 'rm-rep-badge', text: ar(ids.length) + ' محاور' })
      ]),
      sumRow
    ]));

    nodes.push(el('section', { class: 'rm-card rm-map-card' }, [
      el('div', { class: 'rm-map-head' }, [
        el('div', null, [
          el('h2', { class: 'rm-h2', text: 'الخريطة التفاعلية' }),
          el('p', { class: 'rm-map-sub', text: 'اضغط على أي محور عشان تشوف تفاصيله وسؤال الحوار بتاعه.' })
        ]),
        filterBar
      ]),
      mapGrid,
      el('ul', { class: 'rm-legend' }, [
        el('li', null, [el('i', { class: 'k-solid' }), 'أرض صلبة: متفقين وفاهمين بعض']),
        el('li', null, [el('i', { class: 'k-treasure' }), 'كنز مستخبي: متفقين ومش واخدين بالكم']),
        el('li', null, [el('i', { class: 'k-safe' }), 'اختلاف آمن: مختلفين وعارفين']),
        el('li', null, [el('i', { class: 'k-mine' }), 'لغم: مختلفين ومحدش واخد باله'])
      ]),
      detailBox
    ]));

    if (mines.length) {
      var mineCards = mines.map(function (id, n) {
        var cardObj = mineCard(id, R.axes[id], n, n === 0);
        mineCardRefs[id] = cardObj;
        return cardObj.node;
      });
      nodes.push(el('section', { class: 'rm-stack' }, [
        el('h2', { class: 'rm-h2', text: mines.length === 1 ? 'اللغم اللي محتاج تفكيك' : 'الألغام اللي محتاجة تفكيك' }),
        el('p', { class: 'rm-small rm-muted', style: 'margin:0', text: 'اللغم مش مشكلة في حد. اللغم اختلاف مهم، وكل واحد كان فاكر إن التاني شايفه زيه. ابدأوا بأول واحد بس.' })
      ].concat(mineCards)));
    }

    renderDetail(selectedAxis);

    if (strong.length) {
      nodes.push(el('section', { class: 'rm-stack' }, [
        el('h2', { class: 'rm-h2', text: 'نقط قوتكم' }),
        el('div', { class: 'rm-pill-list' }, strong.map(function (id) {
          var ax = axisById(id), t = R.axes[id].k === 'treasure';
          return el('div', { class: 'rm-pill ' + (t ? 'b' : 'g') }, [
            el('b', { text: t ? 'كنز مستخبي: ' + ax.name : ax.name }),
            el('span', { text: t ? 'انتوا متفقين هنا أكتر ما كل واحد كان فاكر. قولوا ده لبعض، هيفرق.' : ax.strength })
          ]);
        }))
      ]));
    }

    if (safes.length) {
      nodes.push(el('section', { class: 'rm-stack' }, [
        el('h2', { class: 'rm-h2', text: 'اختلافات آمنة' }),
        el('div', { class: 'rm-pill-list' }, safes.map(function (id) {
          var ax = axisById(id);
          return el('div', { class: 'rm-pill y' }, [
            el('b', { text: ax.name }),
            el('span', { text: 'مختلفين هنا، بس كل واحد عارف رأي التاني. ده اختلاف صحي، محتاجين بس تتفقوا عليه.' }),
            el('span', { class: 'rm-small', text: 'سؤال تتكلموا فيه: ' + ax.ask })
          ]);
        }))
      ]));
    }

    if (R.repair && (Object.keys(R.repair[me] || {}).length || Object.keys(R.repair[other] || {}).length)) {
      nodes.push(el('section', { class: 'rm-stack' }, [
        el('h2', { class: 'rm-h2', text: 'دليل الصلح بتاعكم' }),
        el('div', { class: 'rm-repair' }, [
          repairCard(pName + ' بعد الخلاف', R.repair[other]),
          repairCard((myName === 'إنت' ? 'إنت' : myName + ' (إنت)') + ' بعد الخلاف', R.repair[me])
        ])
      ]));
    }

    nodes.push(el('section', { class: 'rm-card rm-stack' }, [
      el('h2', { class: 'rm-h2', text: 'الخطوة الجاية' }),
      el('p', { style: 'margin:0;line-height:1.85', text: mines.length
        ? 'اختاروا لغم واحد بس، واقعدوا عليه الأسبوع ده في وقت هادي، وابدأوا بالجملة المقترحة. مش لازم تحلّوه في قعدة واحدة.'
        : 'خريطتكم مطمّنة. اختاروا اختلاف واحد واتكلموا فيه بهدوء، وقولوا لبعض نقط القوة اللي طلعت.' })
    ]));

    nodes.push(el('section', { class: 'rm-cta' }, [
      el('h2', { text: 'الألغام بتتفك أسهل مع متخصص' }),
      el('p', { text: 'لو الكلام في موضوع معين بيتحول لخناقة كل مرة، جلسة مع متخصص ممكن تساعدكم تتكلموا فيه بأمان.' }),
      el('a', { class: 'rm-btn rm-gold rm-noprint', href: '/sessions/', onclick: function () { api('rmap_booked', { p_token: token }).catch(function () {}); } }, ['احجز جلسة', icon('next')]),
      el('p', { class: 'rm-print-only', text: 'للحجز: drmilladmikhail.com/sessions' })
    ]));

    nodes.push(el('div', { class: 'rm-row rm-noprint' }, [
      el('button', { class: 'rm-btn rm-outline', type: 'button', onclick: function () { window.print(); } }, [icon('print'), 'اطبع أو احفظ PDF']),
      el('button', { class: 'rm-btn rm-outline', type: 'button', onclick: function (e) {
        var u = location.origin + '/relationship-map/', b = e.currentTarget;
        if (navigator.share) navigator.share({ title: 'خريطة العلاقة', text: 'اختبار توافق للاتنين: فين بتتفقوا وفين الألغام؟', url: u }).catch(function () {});
        else copy(u, function () { b.textContent = 'الرابط اتنسخ'; });
      } }, [icon('share'), 'ادعي صحابك للاختبار'])
    ]));

    nodes.push(el('p', { class: 'rm-small rm-muted', style: 'margin:4px 0 0' }, [
      'التقرير ده أداة للتوعية والحوار، ومش تشخيص ولا بديل عن العلاج. ومش بيقول إن العلاقة «ناجحة» أو «فاشلة». لو في العلاقة خوف أو تهديد أو أذى، اطلب مساعدة من صفحة ',
      el('a', { href: '/help-now/', text: 'محتاج مساعدة دلوقتي' }), '.'
    ]));
    nodes.push(deleteBlock(''));
    show(nodes, { wide: true });
    sumAnimate.forEach(function (item) { animateCount(item.node, item.target); });
  }

  function mineCard(id, A, n, defaultOpen) {
    var ax = axisById(id);
    var scenes = (A.mines || []).map(itemById).filter(Boolean);
    var expanded = !!defaultOpen;
    var bodyId = 'rm-mine-body-' + id;

    var toggleBtn = el('button', {
      class: 'rm-mine-toggle',
      type: 'button',
      'aria-expanded': expanded ? 'true' : 'false',
      'aria-controls': bodyId
    }, [
      el('span', { class: 'rm-mine-toggle-main' }, [
        el('span', { class: 'rm-mine-num', text: ar(n + 1) }),
        el('span', { class: 'rm-mine-title' }, [
          el('b', { text: ax.name }),
          el('span', { text: scenes.length > 1 ? ar(scenes.length) + ' مواقف محتاجة حوار' : 'موقف واحد محتاج حوار' })
        ])
      ]),
      el('span', { class: 'rm-mine-chev', html: I.chevron })
    ]);

    var copyOpenerBtn = el('button', {
      class: 'rm-copy rm-noprint',
      type: 'button',
      onclick: function () {
        copy(ax.opener, function () {
          copyOpenerBtn.textContent = 'الجملة اتنسخت';
          setTimeout(function () {
            copyOpenerBtn.textContent = '';
            copyOpenerBtn.appendChild(icon('copy'));
            copyOpenerBtn.appendChild(document.createTextNode('انسخ الجملة'));
          }, 1800);
        });
      }
    }, [icon('copy'), 'انسخ الجملة']);

    var body = el('div', { id: bodyId, class: 'rm-mine-body', hidden: !expanded }, [
      el('div', { class: 'rm-mine-top' }, [
        el('p', { text: scenes.length > 1 ? 'اختلفتوا في المواقف دي، وكل واحد كان متوقع من التاني إجابة غير اللي اختارها:' : 'اختلفتوا في الموقف ده، وكل واحد كان متوقع من التاني إجابة غير اللي اختارها:' }),
        el('ul', null, scenes.map(function (s) { return el('li', { text: s.s }); }))
      ]),
      el('div', { class: 'rm-guide' }, [
        el('h4', { text: 'دليل التفكيك' }),
        el('div', null, [el('small', { text: 'ليه بيحصل؟' }), el('p', { text: ax.why })]),
        el('div', { class: 'rm-quote-wrap' }, [
          el('small', { text: 'جملة تبدأوا بيها الكلام' }),
          el('blockquote', { class: 'rm-quote', text: ax.opener }),
          el('div', { class: 'rm-noprint' }, [copyOpenerBtn])
        ]),
        el('div', null, [el('small', { text: 'سؤال تتكلموا فيه' }), el('p', { text: ax.ask })]),
        ax.article ? el('a', { href: ax.article.u, class: 'rm-noprint', text: 'اقرأ: ' + ax.article.t + ' ←' }) : null
      ])
    ]);

    function setOpen(state) {
      expanded = state;
      toggleBtn.setAttribute('aria-expanded', state ? 'true' : 'false');
      body.hidden = !state;
    }

    toggleBtn.addEventListener('click', function () { setOpen(!expanded); });

    var article = el('article', { class: 'rm-mine-card', id: 'rm-mine-' + id }, [toggleBtn, body]);
    return {
      node: article,
      openAndScroll: function () {
        setOpen(true);
        article.scrollIntoView({ behavior: reducedMotion() ? 'auto' : 'smooth', block: 'start' });
        toggleBtn.focus({ preventScroll: true });
      }
    };
  }

  function repairCard(title, ans) {
    var rep = axisById('repair');
    var lis = Object.keys(REPAIR_LABEL).filter(function (k) { return ans && ans[k] !== undefined; }).map(function (k) {
      var it = rep && rep.items.filter(function (x) { return x.id === k; })[0];
      return el('li', { text: REPAIR_LABEL[k] + ': ' + (it ? it.o[ans[k]] : '') });
    });
    return el('div', null, [el('b', { text: title }), lis.length ? el('ul', null, lis) : el('span', { class: 'rm-small rm-muted', text: 'مفيش إجابات هنا.' })]);
  }

  /* ---------- router ---------- */
  function route() {
    if (params.get('join')) { var jc = params.get('join'); params = new URLSearchParams(''); return joinView(jc); }
    if (!token) return home();
    return api('rmap_status', { p_token: token }).then(function (st) {
      if (!st || st.error) {
        setToken(null);
        show([el('div', { class: 'rm-card rm-stack rm-center' }, [
          el('h1', { class: 'rm-h1', text: 'الرابط ده مش شغال' }),
          el('p', { class: 'rm-muted', text: 'ممكن يكون الاختبار اتمسح أو عدّى عليه أكتر من ٩٠ يوم.' }),
          el('button', { class: 'rm-btn rm-primary', type: 'button', text: 'ابدأ اختبار جديد', onclick: home })
        ])]);
        return;
      }
      if (!st.done) return inviteView(st);
      if (st.safety) return helpView();
      if (!st.ready) return waitView(st);
      return api('rmap_result', { p_token: token }).then(function (R) {
        if (!R || !R.ready) return waitView(st);
        reportView(st, R);
      });
    }).catch(function () { show([failBox()]); });
  }

  loadContent().then(route).catch(function () { show([failBox('مقدرناش نحمّل الأسئلة. جرّب تاني.')]); });
})();
