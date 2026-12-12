/* خريطة العلاقة — couples test.
   Each person gets a secret link (?t=...). Answers go to the database through rmap_* functions,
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

  /* ---------- helpers ---------- */
  var AR = '٠١٢٣٤٥٦٧٨٩';
  function ar(n) { return String(n).replace(/\d/g, function (d) { return AR[d]; }); }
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
  function show(nodes) {
    root.textContent = '';
    nodes.forEach(function (n) { if (n) root.appendChild(n); });
    window.scrollTo(0, 0);
    var h = root.querySelector('h1, h2');
    if (h) { h.setAttribute('tabindex', '-1'); h.focus({ preventScroll: true }); }
  }
  function fmtCode(c) { c = String(c || ''); return c.length === 8 ? c.slice(0, 4) + '-' + c.slice(4) : c; }
  function pageUrl(q) { return location.origin + location.pathname + (q ? '#' + q : ''); }

  var I = {
    back: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M9 6l6 6-6 6"/></svg>',
    next: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" aria-hidden="true"><path d="M15 6l-6 6 6 6"/></svg>',
    check: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" aria-hidden="true"><path d="M5 12l5 5 9-10"/></svg>',
    clock: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="8"/><path d="M12 8v4l3 2"/></svg>',
    lock: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/></svg>',
    link: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10 14a4 4 0 0 0 5.7 0l3-3a4 4 0 0 0-5.7-5.7l-1 1"/><path d="M14 10a4 4 0 0 0-5.7 0l-3 3a4 4 0 0 0 5.7 5.7l1-1"/></svg>',
    wa: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 12a9 9 0 0 1-13.4 7.8L3 21l1.3-4.4A9 9 0 1 1 21 12z"/></svg>',
    two: '<svg viewBox="0 0 24 24" fill="none" stroke="#2f6f62" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="8" cy="8" r="3"/><circle cx="16" cy="16" r="3"/><path d="M3 20c0-3 2-5 5-5M21 4c0 3-2 5-5 5"/></svg>',
    map: '<svg viewBox="0 0 24 24" fill="none" stroke="#9a6b17" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M4 6l5-2 6 2 5-2v14l-5 2-6-2-5 2z"/><path d="M9 4v14M15 6v14"/></svg>',
    shield: '<svg viewBox="0 0 24 24" fill="none" stroke="#18233a" stroke-width="2" stroke-linecap="round" aria-hidden="true"><rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/></svg>',
    heart: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><path d="M12 20s-7-4.4-7-10a4 4 0 0 1 7-2.6A4 4 0 0 1 19 10c0 5.6-7 10-7 10z"/></svg>'
  };
  function icon(name, cls) { return el('span', { class: cls || '', html: I[name] }); }
  var HERO_ART = '<svg role="img" aria-label="دايرتين متداخلتين: إنت وشريكك، والمساحة المشتركة بينكم" viewBox="0 0 306 150"><g stroke="#ffffff" stroke-opacity="0.07"><path d="M0 30H306M0 75H306M0 120H306M51 0V150M102 0V150M153 0V150M204 0V150M255 0V150"/></g><circle cx="122" cy="75" r="58" fill="#2f6f62" fill-opacity="0.85"/><circle cx="184" cy="75" r="58" fill="#b9862a" fill-opacity="0.8"/><path d="M153 26a58 58 0 0 1 0 98a58 58 0 0 1 0-98z" fill="#f4f6f3" fill-opacity="0.92"/><text x="210" y="80" text-anchor="middle" fill="#ffffff" font-size="14" font-weight="600">إنت</text><text x="96" y="80" text-anchor="middle" fill="#ffffff" font-size="14" font-weight="600">شريكك</text><g transform="translate(145 52)" stroke="#b4532a" stroke-width="2.2" fill="none" stroke-linecap="round"><path d="M3 30V2h12l-3 5 3 5H3"/></g><circle cx="153" cy="98" r="9" fill="#2f6f62"/><path d="M149 98l3 3 5-6" stroke="#ffffff" stroke-width="2" fill="none" stroke-linecap="round"/></svg>';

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
        el('div', { html: HERO_ART }),
        el('p', { class: 'rm-kicker', text: 'خريطة العلاقة · اختبار التوافق للاتنين' }),
        el('h1', null, ['فين بتتفقوا؟', el('br'), 'وفين الألغام؟']),
        el('p', { text: 'كل واحد يجاوب لوحده على مواقف من الحياة اليومية، وبعدين تطلع لكم خريطة فيها نقط قوتكم، والخلافات المتوقعة، وإزاي تتكلموا فيها من غير خناق.' })
      ]),
      el('ul', { class: 'rm-feats', style: 'margin-top:16px' }, [
        el('li', null, [el('span', { html: I.two }), 'كل واحد يجاوب لوحده']),
        el('li', null, [el('span', { html: I.map }), 'خريطة وحلول للاتنين']),
        el('li', null, [el('span', { html: I.shield }), 'إجاباتك محدش يشوفها'])
      ]),
      el('div', { class: 'rm-stack', style: 'margin-top:20px' }, [
        el('button', { class: 'rm-btn rm-primary', type: 'button', onclick: nameView }, ['ابدأ واعمل كود دعوة', icon('next')]),
        el('button', { class: 'rm-btn rm-ghost', type: 'button', text: 'معايا كود من شريكي', onclick: function () { joinView(''); } }),
        el('p', { class: 'rm-small rm-muted rm-center', style: 'margin:0', text: 'حوالي ١٢ دقيقة لكل واحد. أداة للحوار والوعي، مش تشخيص ولا بديل عن العلاج.' })
      ])
    ]);
  }

  function nameField(id) {
    return el('div', { class: 'rm-field' }, [
      el('label', { for: id, text: 'اسمك أو اسم الدلع (اختياري)' }),
      el('input', { id: id, type: 'text', maxlength: '30', autocomplete: 'given-name', placeholder: 'مثلاً: منى' }),
      el('p', { class: 'rm-small rm-muted', style: 'margin:0', text: 'هيظهر لشريكك في التقرير بس. ممكن تسيبه فاضي.' })
    ]);
  }

  function nameView() {
    var err = el('p', { class: 'rm-error', role: 'alert' });
    var btn = el('button', { class: 'rm-btn rm-primary', type: 'submit' }, ['اعمل الكود', icon('next')]);
    var form = el('form', { class: 'rm-card rm-stack', onsubmit: function (e) {
      e.preventDefault(); btn.disabled = true; err.textContent = '';
      api('rmap_create', { p_name: form.querySelector('input').value }).then(function (r) {
        if (!r || !r.token) throw new Error('x');
        setToken(r.token); ls(draftKey(), null);
        route();
      }).catch(function () { btn.disabled = false; err.textContent = 'مقدرناش نعمل الكود. اتأكد من النت وجرّب تاني.'; });
    } }, [
      el('h1', { class: 'rm-h1', text: 'قبل ما نبدأ' }),
      nameField('rm-name'), err, btn
    ]);
    show([topBack(home), form]);
  }

  function joinView(code) {
    var err = el('p', { class: 'rm-error', role: 'alert' });
    var btn = el('button', { class: 'rm-btn rm-primary', type: 'submit' }, ['ادخل وابدأ', icon('next')]);
    var form = el('form', { class: 'rm-card rm-stack', onsubmit: function (e) {
      e.preventDefault(); btn.disabled = true; err.textContent = '';
      var c = form.querySelector('#rm-code').value;
      api('rmap_join', { p_code: c, p_name: form.querySelector('#rm-jname').value }).then(function (r) {
        if (r && r.token) { setToken(r.token); ls(draftKey(), null); return route(); }
        btn.disabled = false;
        err.textContent = r && r.error === 'full'
          ? 'الكود ده اتستخدم قبل كده من شخصين. لو انت صاحبه، افتح الرابط الخاص بيك.'
          : 'الكود ده مش صحيح أو انتهى. اتأكد منه مع شريكك.';
      }).catch(function () { btn.disabled = false; err.textContent = 'مقدرناش نوصل للسيرفر. جرّب تاني.'; });
    } }, [
      el('h1', { class: 'rm-h1', text: 'ادخل بكود شريكك' }),
      el('div', { class: 'rm-field' }, [
        el('label', { for: 'rm-code', text: 'كود الدعوة' }),
        el('input', { id: 'rm-code', class: 'rm-code-in', type: 'text', maxlength: '9', required: true, autocomplete: 'off', autocapitalize: 'characters', inputmode: 'text', dir: 'ltr', value: code || '', placeholder: 'XXXX-XXXX' })
      ]),
      nameField('rm-jname'), err, btn
    ]);
    show([topBack(function () { params = new URLSearchParams(''); home(); }), form]);
  }

  function topBack(fn) {
    return el('div', { class: 'rm-top', style: 'margin-bottom:12px' }, [
      el('button', { class: 'rm-round', type: 'button', 'aria-label': 'رجوع', html: I.back, onclick: fn }), el('span')
    ]);
  }

  function personRow(ok, who, line) {
    return el('div', { class: 'rm-person' }, [
      el('span', { class: 'rm-dot ' + (ok ? 'ok' : 'wait'), html: ok ? I.check : I.clock }),
      el('div', null, [el('b', { text: who }), el('span', { text: line })])
    ]);
  }

  function inviteBlock(st) {
    var joinUrl = pageUrl('join=' + st.code);
    var msg = 'تعالى نعمل اختبار «خريطة العلاقة» مع بعض. كل واحد بيجاوب لوحده، وبعدين بتطلع لنا خريطة فيها نقط قوتنا والخلافات اللي محتاجين نتكلم فيها.\nادخل من هنا: ' + joinUrl + '\nأو اكتب الكود: ' + fmtCode(st.code);
    var copyBtn = el('button', { class: 'rm-copy', type: 'button', text: 'انسخ', onclick: function () {
      copy(joinUrl, function () { copyBtn.textContent = 'اتنسخ ✓'; setTimeout(function () { copyBtn.textContent = 'انسخ'; }, 1800); });
    } });
    return el('section', { class: 'rm-card rm-stack', 'aria-label': 'كود الدعوة' }, [
      el('div', { class: 'rm-code' }, [
        el('div', null, [el('small', { text: 'كود علاقتكم' }), el('b', { text: fmtCode(st.code) })]),
        copyBtn
      ]),
      el('a', { class: 'rm-btn rm-primary', href: 'https://wa.me/?text=' + encodeURIComponent(msg), target: '_blank', rel: 'noopener' }, [icon('wa'), 'ابعته على واتساب'])
    ]);
  }
  function copy(text, done) {
    if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(text).then(done, function () {});
  }

  function privateLinkNote() {
    var b = el('button', { class: 'rm-link-btn', type: 'button', text: 'انسخ رابطك الخاص', onclick: function () {
      copy(pageUrl('t=' + token), function () { b.textContent = 'اتنسخ ✓'; });
    } });
    return el('p', { class: 'rm-small rm-muted rm-center', style: 'margin:0' }, [
      'رابطك الخاص هو اللي بيرجّعك لنتيجتك. احفظه عندك ومتبعتهوش لحد. ', b
    ]);
  }

  function inviteView(st) {
    var draft = ls(draftKey());
    var started = draft && draft.answers && Object.keys(draft.answers).length;
    show([
      el('div', { class: 'rm-stack rm-center', style: 'padding:4px 12px 16px' }, [
        el('span', { class: 'rm-icon', html: I.link }),
        el('h1', { class: 'rm-h1', text: st.slot === 1 ? 'ابعت الكود لشريكك' : 'أهلاً بيك' }),
        el('p', { class: 'rm-muted', style: 'margin:0;line-height:1.8', text: st.slot === 1
          ? 'أول ما يدخل بيه، الاتنين تقدروا تجاوبوا. وكل واحد بيجاوب لوحده.'
          : 'دخلت مع ' + (st.partner_name || 'شريكك') + '. جاوب لوحدك وبصراحة، مفيش إجابة صح وإجابة غلط.' })
      ]),
      st.slot === 1 ? inviteBlock(st) : null,
      el('section', { class: 'rm-card rm-people', 'aria-label': 'حالة الاتنين', style: 'margin-top:16px' }, [
        personRow(true, st.name ? 'إنت (' + st.name + ')' : 'إنت', started ? 'بدأت تجاوب' : 'جاهز تبدأ'),
        personRow(st.partner_done, st.partner_name || 'شريكك',
          !st.partner_joined ? 'مستنيينه يدخل بالكود' : (st.partner_done ? 'خلّص إجاباته' : 'دخل، ولسه بيجاوب'))
      ]),
      el('div', { class: 'rm-stack', style: 'margin-top:20px' }, [
        el('button', { class: 'rm-btn rm-dark', type: 'button', onclick: function () { quiz(st); } }, [started ? 'كمّل إجاباتك' : 'ابدأ إجاباتك دلوقتي', icon('next')]),
        privateLinkNote()
      ])
    ]);
  }

  /* ---------- quiz ---------- */
  var STEP = [
    { t: 'إنت هتعمل إيه؟', h: 'مفيش إجابة صح وإجابة غلط. اختار الأقرب ليك.', label: 'رأيك', c: '#2f6f62', s: '#eaf4f0' },
    { t: 'وشريكك… تفتكر هيختار إيه؟', h: 'خمّن بس، مش لازم تكون متأكد.', label: 'تخمينك لشريكك', c: '#9a6b17', s: '#fbf2df' },
    { t: 'الموضوع ده مهم ليك قد إيه؟', h: 'ده بيساعدنا نعرف أنهي اختلاف محتاج اهتمام أكتر.', label: 'الأهمية', c: '#18233a', s: '#eef1f5' }
  ];
  var WEIGHTS = ['مش فارق معايا كتير', 'مهم شوية', 'مهم جداً'];
  var MARKS = ['أ', 'ب', 'ج'];

  function quiz(st) {
    var d = ls(draftKey()) || {};
    var answers = d.answers || {};
    var i = d.i || 0, step = d.step || 0, busy = false;
    function save() { ls(draftKey(), { answers: answers, i: i, step: step }); }

    function render() {
      if (i >= ITEMS.length) return safetyView(st, answers);
      var cur = ITEMS[i], ax = cur.ax, it = cur.it, S = STEP[step];
      var a = answers[it.id] || {};
      var picked = step === 0 ? a.me : step === 1 ? a.guess : (a.w ? a.w - 1 : undefined);
      var opts = step === 2 ? WEIGHTS : it.o;
      var total = ITEMS.length;
      root.style.setProperty('--rm-accent', S.c);
      root.style.setProperty('--rm-accent-s', S.s);
      var list = el('div', { class: 'rm-opts', role: 'radiogroup', 'aria-labelledby': 'rm-qt' });
      opts.forEach(function (t, k) {
        var on = picked === k;
        list.appendChild(el('button', { class: 'rm-opt', type: 'button', role: 'radio', 'aria-checked': on ? 'true' : 'false',
          onclick: function () { pick(k); } }, [
          el('span', { class: 'm', html: on ? I.check : null, text: on ? null : (step === 2 ? ar(k + 1) : MARKS[k]) }),
          el('span', { text: step === 1 ? '«' + t + '»' : t })
        ]));
      });
      show([
        el('div', { class: 'rm-top' }, [
          el('button', { class: 'rm-round', type: 'button', 'aria-label': 'السؤال اللي فات', html: I.back, disabled: i === 0 && step === 0, onclick: prev }),
          el('span', { class: 'rm-count', text: 'الموقف ' + ar(i + 1) + ' من ' + ar(total) }),
          el('button', { class: 'rm-link-btn', type: 'button', text: 'كمّل بعدين', onclick: function () { save(); route(); } })
        ]),
        el('div', { class: 'rm-bar', role: 'progressbar', 'aria-label': 'التقدم', 'aria-valuemin': '0', 'aria-valuemax': String(total), 'aria-valuenow': String(i) },
          [el('i', { style: 'width:' + Math.round((i + step / 3) / total * 100) + '%' })]),
        el('section', { class: 'rm-scene' }, [
          el('div', { class: 'rm-scene-top' }, [el('span', { class: 'rm-chip', text: ax.name }), el('span', { text: 'تخيّل الموقف ده' })]),
          el('p', { text: it.s })
        ]),
        el('div', { class: 'rm-steps', 'aria-hidden': 'true' }, STEP.map(function (x, k) {
          return el('div', { class: k < step ? 'done' : (k === step ? 'now' : '') }, [el('i'), x.label]);
        })),
        el('div', { class: 'rm-q' }, [
          ax.shared && step === 0 ? el('p', { class: 'rm-shared', text: 'إجابتك على المواقف دي هتظهر لشريكك في «دليل الصلح»، عشان يعرف يصالحك صح.' }) : null,
          el('h2', { id: 'rm-qt', text: S.t }),
          el('p', { text: S.h }),
          list
        ]),
        el('p', { class: 'rm-lock' }, [el('span', { html: I.lock }), ax.shared ? 'باقي إجاباتك محدش هيشوفها' : 'شريكك مش هيشوف إجاباتك'])
      ]);
    }
    function pick(k) {
      if (busy) return; busy = true;
      var id = ITEMS[i].it.id, a = answers[id] || {};
      if (step === 0) a.me = k; else if (step === 1) a.guess = k; else a.w = k + 1;
      answers[id] = a;
      var btns = root.querySelectorAll('.rm-opt');
      btns.forEach(function (b, n) { b.setAttribute('aria-checked', n === k ? 'true' : 'false'); });
      setTimeout(function () {
        if (step < 2) step++; else { step = 0; i++; }
        save(); busy = false; render();
      }, 320);
    }
    function prev() {
      if (step > 0) step--; else if (i > 0) { i--; step = 2; }
      save(); render();
    }
    render();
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
        group.appendChild(el('button', { class: 'rm-opt', type: 'button', role: 'radio', 'aria-checked': 'false', text: t, onclick: function () {
          res[q.id] = k;
          group.querySelectorAll('.rm-opt').forEach(function (b, n) { b.setAttribute('aria-checked', n === k ? 'true' : 'false'); });
          refresh();
        } }));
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
    root.style.setProperty('--rm-accent-s', '#eef1f5');
    show([
      el('div', { class: 'rm-top', style: 'margin-bottom:12px' }, [
        el('button', { class: 'rm-round', type: 'button', 'aria-label': 'رجوع للأسئلة', html: I.back, onclick: function () {
          ls(draftKey(), { answers: answers, i: ITEMS.length - 1, step: 2 }); quiz(st);
        } }),
        el('span', { class: 'rm-count', text: 'خطوة أخيرة' }), el('span')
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
      el('h1', { class: 'rm-h1', text: 'سلامتك أهم حاجة' }),
      el('div', { class: 'rm-help' }, [
        el('p', { style: 'margin:0;line-height:1.8', text: 'شكراً إنك جاوبت بصراحة. من إجاباتك، ممكن يكون في العلاقة خوف أو أذى، وده مش «خلاف عادي» يتحل باختبار. انت تستاهل تكون في أمان.' }),
        el('p', { style: 'margin:0;line-height:1.8', text: 'عشان كده مش هنعمل تقرير مشترك. وشريكك هيفضل شايف إنك لسه مخلّصتش، ومش هيعرف حاجة عن إجاباتك.' }),
        el('a', { class: 'tel', href: 'tel:16328' }, ['الخط الساخن للدعم النفسي (مصر)', el('bdi', { dir: 'ltr', text: '16328' })]),
        el('a', { class: 'tel', href: 'tel:123' }, ['الإسعاف (مصر)', el('bdi', { dir: 'ltr', text: '123' })]),
        el('a', { class: 'rm-btn rm-primary', href: '/help-now/' }, ['أرقام الدعم في باقي الدول', icon('next')]),
        el('p', { class: 'rm-small rm-muted', style: 'margin:0', text: 'لو في خطر دلوقتي، كلّم الطوارئ فوراً. وزرار «اخرج بسرعة» فوق بيقفل الصفحة لو حد دخل عليك.' })
      ]),
      deleteBlock('لو مسحت الاختبار، الرابط هيبطّل يشتغل عند شريكك كمان.')
    ])]);
  }

  function waitView(st) {
    show([
      el('div', { class: 'rm-stack rm-center', style: 'padding:4px 12px 16px' }, [
        el('span', { class: 'rm-icon', html: I.check }),
        el('h1', { class: 'rm-h1', text: 'إجاباتك وصلت' }),
        el('p', { class: 'rm-muted', style: 'margin:0;line-height:1.8', text: 'خريطتكم هتظهر أول ما ' + (st.partner_name || 'شريكك') + ' يخلّص. افتح رابطك الخاص في أي وقت.' })
      ]),
      st.slot === 1 && !st.partner_joined ? inviteBlock(st) : null,
      el('section', { class: 'rm-card rm-people', style: 'margin-top:16px' }, [
        personRow(true, 'إنت', 'خلّصت'),
        personRow(false, st.partner_name || 'شريكك', st.partner_joined ? 'دخل، ولسه بيجاوب' : 'لسه مادخلش بالكود')
      ]),
      el('div', { class: 'rm-stack', style: 'margin-top:20px' }, [
        el('button', { class: 'rm-btn rm-outline', type: 'button', text: 'شوف لو خلّص', onclick: route }),
        privateLinkNote()
      ])
    ]);
    clearTimeout(waitView.t);
    waitView.t = setTimeout(function () { if (!document.hidden && root.querySelector('.rm-people')) route(); }, 30000);
  }

  function deleteBlock(warn) {
    var box = el('div', { class: 'rm-center rm-noprint' });
    var b = el('button', { class: 'rm-link-btn rm-danger', type: 'button', text: 'امسح الاختبار وكل الإجابات', onclick: function () {
      box.textContent = '';
      box.appendChild(el('div', { class: 'rm-card rm-stack' }, [
        el('p', { style: 'margin:0', text: 'متأكد؟ هيتمسح الاختبار كله للاتنين، ومش هينفع يرجع. ' + (warn || '') }),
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

  /* ---------- report ---------- */
  var REPAIR_LABEL = { repair1: 'اللي بيهدّي بعد الخناقة', repair2: 'أكتر جملة مريحة', repair3: 'أكتر حاجة بتعصّب وقت الزعل' };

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

    var nodes = [];
    nodes.push(el('p', { class: 'rm-print-only', style: 'margin:0 0 8px;font-weight:600', text: 'drmilladmikhail.com · د. ميلاد ميخائيل · ' + date }));
    nodes.push(el('header', { class: 'rm-rep-head' }, [
      el('h1', { class: 'rm-h1', text: 'خريطة علاقتكم' }),
      el('p', { text: (myName === 'إنت' ? 'إنت' : myName) + ' و' + pName + ' · ' + ar(ids.length) + ' محاور · ' + date }),
      el('div', { class: 'rm-sum' }, ['solid', 'treasure', 'safe', 'mine'].map(function (k) {
        return el('div', null, [el('b', { text: ar(count[k]) }), el('span', { text: KIND[k] })]);
      }))
    ]));

    nodes.push(el('section', { class: 'rm-stack', style: 'margin-top:24px' }, [
      el('h2', { class: 'rm-h2', text: 'الخريطة' }),
      el('div', { class: 'rm-map' }, ids.map(function (id) {
        var k = R.axes[id].k;
        return el('div', { class: 'rm-tile k-' + k }, [axisById(id).name, el('span', { text: KIND[k] })]);
      })),
      el('ul', { class: 'rm-legend' }, [
        el('li', null, [el('i', { class: 'k-solid' }), 'أرض صلبة: متفقين وفاهمين بعض']),
        el('li', null, [el('i', { class: 'k-treasure' }), 'كنز مستخبي: متفقين ومش واخدين بالكم']),
        el('li', null, [el('i', { class: 'k-safe' }), 'اختلاف آمن: مختلفين وعارفين']),
        el('li', null, [el('i', { class: 'k-mine' }), 'لغم: مختلفين ومحدش واخد باله'])
      ])
    ]));

    if (mines.length) {
      nodes.push(el('section', { class: 'rm-stack', style: 'margin-top:28px' }, [
        el('h2', { class: 'rm-h2', text: mines.length === 1 ? 'اللغم اللي محتاج تفكيك' : 'الألغام اللي محتاجة تفكيك' }),
        el('p', { class: 'rm-small rm-muted', style: 'margin:0', text: 'اللغم مش مشكلة في حد. اللغم اختلاف مهم، وكل واحد كان فاكر إن التاني شايفه زيه. ابدأوا بأول واحد بس.' })
      ].concat(mines.map(function (id, n) { return mineCard(id, R.axes[id], n); }))));
    }

    if (strong.length) {
      nodes.push(el('section', { class: 'rm-stack', style: 'margin-top:28px' }, [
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
      nodes.push(el('section', { class: 'rm-stack', style: 'margin-top:28px' }, [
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
      nodes.push(el('section', { class: 'rm-stack', style: 'margin-top:28px' }, [
        el('h2', { class: 'rm-h2', text: 'دليل الصلح بتاعكم' }),
        el('div', { class: 'rm-repair' }, [repairCard(pName + ' بعد الخلاف', R.repair[other]), repairCard((myName === 'إنت' ? 'إنت' : myName + ' (إنت)') + ' بعد الخلاف', R.repair[me])])
      ]));
    }

    nodes.push(el('section', { class: 'rm-stack', style: 'margin-top:28px' }, [
      el('h2', { class: 'rm-h2', text: 'الخطوة الجاية' }),
      el('p', { style: 'margin:0;line-height:1.8', text: mines.length
        ? 'اختاروا لغم واحد بس، واقعدوا عليه الأسبوع ده في وقت هادي، وابدأوا بالجملة المقترحة. مش لازم تحلّوه في قعدة واحدة.'
        : 'خريطتكم مطمّنة. اختاروا اختلاف واحد واتكلموا فيه بهدوء، وقولوا لبعض نقط القوة اللي طلعت.' })
    ]));

    nodes.push(el('section', { class: 'rm-cta', style: 'margin-top:24px' }, [
      el('h2', { text: 'الألغام بتتفك أسهل مع متخصص' }),
      el('p', { text: 'لو الكلام في موضوع معين بيتحول لخناقة كل مرة، جلسة مع متخصص ممكن تساعدكم تتكلموا فيه بأمان.' }),
      el('a', { class: 'rm-btn rm-gold rm-noprint', href: '/sessions/', onclick: function () { api('rmap_booked', { p_token: token }).catch(function () {}); } }, ['احجز جلسة']),
      el('p', { class: 'rm-print-only', text: 'للحجز: drmilladmikhail.com/sessions' })
    ]));

    nodes.push(el('div', { class: 'rm-row rm-noprint', style: 'margin-top:16px' }, [
      el('button', { class: 'rm-btn rm-outline', type: 'button', text: 'اطبع أو احفظ PDF', onclick: function () { window.print(); } }),
      el('button', { class: 'rm-btn rm-outline', type: 'button', text: 'ادعي صحابك للاختبار', onclick: function (e) {
        var u = location.origin + '/relationship-map/', b = e.currentTarget;
        if (navigator.share) navigator.share({ title: 'خريطة العلاقة', text: 'اختبار توافق للاتنين: فين بتتفقوا وفين الألغام؟', url: u }).catch(function () {});
        else copy(u, function () { b.textContent = 'الرابط اتنسخ ✓'; });
      } })
    ]));

    nodes.push(el('p', { class: 'rm-small rm-muted', style: 'margin:20px 0 8px' }, [
      'التقرير ده أداة للتوعية والحوار، ومش تشخيص ولا بديل عن العلاج. ومش بيقول إن العلاقة «ناجحة» أو «فاشلة». لو في العلاقة خوف أو تهديد أو أذى، اطلب مساعدة من صفحة ',
      el('a', { href: '/help-now/', text: 'محتاج مساعدة دلوقتي' }), '.'
    ]));
    nodes.push(deleteBlock(''));
    show(nodes);
  }

  function mineCard(id, A, n) {
    var ax = axisById(id);
    var scenes = (A.mines || []).map(itemById).filter(Boolean);
    return el('article', { class: 'rm-mine-card' }, [
      el('div', { class: 'rm-mine-top' }, [
        el('h3', { text: ar(n + 1) + '. ' + ax.name }),
        el('p', { text: scenes.length > 1 ? 'اختلفتوا في المواقف دي، وكل واحد كان متوقع من التاني إجابة غير اللي اختارها:' : 'اختلفتوا في الموقف ده، وكل واحد كان متوقع من التاني إجابة غير اللي اختارها:' }),
        el('ul', null, scenes.map(function (s) { return el('li', { text: s.s }); }))
      ]),
      el('div', { class: 'rm-guide' }, [
        el('h4', { text: 'دليل التفكيك' }),
        el('div', null, [el('small', { text: 'ليه بيحصل؟' }), el('p', { text: ax.why })]),
        el('div', null, [el('small', { text: 'جملة تبدأوا بيها الكلام' }), el('blockquote', { class: 'rm-quote', text: ax.opener })]),
        el('div', null, [el('small', { text: 'سؤال تتكلموا فيه' }), el('p', { text: ax.ask })]),
        ax.article ? el('a', { href: ax.article.u, class: 'rm-noprint', text: 'اقرأ: ' + ax.article.t + ' ←' }) : null
      ])
    ]);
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
