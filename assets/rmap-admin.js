/* لوحة تحكم خريطة العلاقة — for the site owner only.
   Uses the same sign-in as the therapist dashboard; the database checks the admin list itself.
   It shows counts only: never names, answers or safety answers. */
(function () {
  'use strict';
  var URL_ = 'https://putqeswsycwyxxrdcmyh.supabase.co';
  var KEY = 'sb_publishable_Yg7WovbSlye0T9CV8PHbYw_zBuhFR11';
  var root = document.getElementById('rmap-admin');
  if (!root) return;
  var db = null;
  try {
    db = window.supabase.createClient(URL_, KEY, { auth: { persistSession: true, autoRefreshToken: true, detectSessionInUrl: true } });
  } catch (e) { db = null; }

  var AR = '٠١٢٣٤٥٦٧٨٩';
  function ar(n) { return String(n).replace(/\d/g, function (d) { return AR[d]; }); }
  function el(tag, attrs, kids) {
    var n = document.createElement(tag);
    if (attrs) Object.keys(attrs).forEach(function (k) {
      var v = attrs[k];
      if (v === null || v === undefined || v === false) return;
      if (k === 'text') n.textContent = v;
      else if (k === 'class') n.className = v;
      else if (k.slice(0, 2) === 'on' && typeof v === 'function') n.addEventListener(k.slice(2), v);
      else n.setAttribute(k, v === true ? '' : String(v));
    });
    (kids || []).forEach(function (c) { if (c) n.appendChild(typeof c === 'string' ? document.createTextNode(c) : c); });
    return n;
  }
  function show(nodes) { root.textContent = ''; nodes.forEach(function (n) { if (n) root.appendChild(n); }); }
  function msg(t) { show([el('div', { class: 'rm-card rm-center' }, [el('p', { class: 'rm-muted', text: t })])]); }
  var NAMES = {};

  function login(note) {
    var email = el('input', { id: 'ad-email', type: 'email', dir: 'ltr', autocomplete: 'email', required: true });
    var pass = el('input', { id: 'ad-pass', type: 'password', dir: 'ltr', autocomplete: 'current-password', required: true });
    var err = el('p', { class: 'rm-error', role: 'alert', text: note || '' });
    var btn = el('button', { class: 'rm-btn rm-primary', type: 'submit', text: 'دخول' });
    var form = el('form', { class: 'rm-card rm-stack', onsubmit: function (e) {
      e.preventDefault(); btn.disabled = true; err.textContent = '';
      db.auth.signInWithPassword({ email: email.value.trim().toLowerCase(), password: pass.value }).then(function (r) {
        btn.disabled = false;
        if (r.error) { err.textContent = 'الإيميل أو الباسورد مش مظبوط.'; return; }
        load();
      });
    } }, [
      el('h1', { class: 'rm-h1', text: 'لوحة تحكم خريطة العلاقة' }),
      el('p', { class: 'rm-muted', style: 'margin:0', text: 'ادخل بنفس إيميل وباسورد لوحة المعالجين.' }),
      el('div', { class: 'rm-field' }, [el('label', { for: 'ad-email', text: 'الإيميل' }), email]),
      el('div', { class: 'rm-field' }, [el('label', { for: 'ad-pass', text: 'الباسورد' }), pass]),
      err, btn
    ]);
    show([form]);
  }

  function stat(label, n, color) {
    return el('div', { class: 'rm-card', style: 'padding:16px 18px' }, [
      el('div', { class: 'rm-small rm-muted', text: label }),
      el('div', { style: 'font-size:30px;font-weight:600;color:' + (color || 'inherit'), text: ar(n) })
    ]);
  }

  function load() {
    msg('بيحمّل…');
    db.rpc('rmap_admin_overview').then(function (r) {
      if (r.error) { if (/not allowed/.test(r.error.message || '')) return msg('الحساب ده مش من حسابات الإدارة.'); return login(); }
      render(r.data);
    });
  }

  function render(d) {
    var waiting = d.recent.filter(function (x) { return !x.ready; }).length;
    var maxMine = d.mines.reduce(function (m, x) { return Math.max(m, x.n); }, 1);
    var rows = d.recent.map(function (x) {
      var status = x.ready ? 'التقرير جاهز' : (x.members < 2 ? 'مستني الشريك يدخل' : 'بيجاوبوا');
      var del = el('button', { class: 'rm-link-btn rm-danger', type: 'button', text: 'امسح', onclick: function () {
        if (del.dataset.sure !== '1') { del.dataset.sure = '1'; del.textContent = 'متأكد؟ دوس تاني'; return; }
        db.rpc('rmap_admin_delete', { p_id: x.id }).then(load);
      } });
      return el('tr', null, [
        el('th', { scope: 'row', dir: 'ltr', text: x.code }),
        el('td', { text: new Date(x.created_at).toLocaleDateString('ar-EG', { day: 'numeric', month: 'long' }) }),
        el('td', { text: ar(x.finished) + ' من ٢' }),
        el('td', null, [el('span', { class: 'ad-chip ' + (x.ready ? 'ok' : (x.members < 2 ? 'wait' : 'mid')), text: status })]),
        el('td', null, [del])
      ]);
    });
    show([
      el('div', { class: 'rm-top', style: 'margin-bottom:16px;flex-wrap:wrap' }, [
        el('h1', { class: 'rm-h1', text: 'لوحة تحكم خريطة العلاقة' }),
        el('div', { class: 'rm-row', style: 'flex:0 0 auto' }, [
          el('button', { class: 'rm-btn rm-outline', type: 'button', text: 'تحديث', onclick: load, style: 'min-width:96px' }),
          el('button', { class: 'rm-btn rm-outline', type: 'button', text: 'خروج', style: 'min-width:96px', onclick: function () { db.auth.signOut().then(function () { login(); }); } })
        ])
      ]),
      el('p', { class: 'rm-small rm-muted', text: 'آخر ٩٠ يوم. الاختبارات بتتمسح لوحدها بعد ٩٠ يوم. اللوحة مش بتعرض أسماء ولا إجابات حد.' }),
      el('div', { class: 'ad-stats' }, [
        stat('علاقات اتعملت', d.total), stat('التقرير جاهز', d.ready, '#24574d'),
        stat('لسه مخلصوش', waiting, '#7a5510'), stat('ضغطوا «احجز جلسة»', d.booked)
      ]),
      el('div', { class: 'ad-grid' }, [
        el('section', { class: 'rm-card rm-stack' }, [
          el('h2', { class: 'rm-h2', text: 'أكتر الألغام تكراراً' }),
          d.mines.length ? el('div', { class: 'rm-stack', style: 'gap:10px' }, d.mines.map(function (m) {
            return el('div', null, [
              el('div', { class: 'ad-bar-label' }, [el('span', { text: NAMES[m.axis] || m.axis }), el('span', { text: ar(m.n) })]),
              el('div', { class: 'ad-bar' }, [el('i', { style: 'width:' + Math.round(m.n / maxMine * 100) + '%' })])
            ]);
          })) : el('p', { class: 'rm-muted', text: 'لسه مفيش تقارير.' }),
          el('p', { class: 'rm-small rm-muted', style: 'margin:0', text: 'أرقام مجمّعة. ممكن تستخدمها لأفكار مقالات جديدة.' })
        ]),
        el('section', { class: 'rm-card rm-stack' }, [
          el('h2', { class: 'rm-h2', text: 'المحتوى' }),
          el('p', { style: 'margin:0;line-height:1.8', text: 'المواقف (' + ar(Object.keys(NAMES).length * 3) + ' موقف في ' + ar(Object.keys(NAMES).length) + ' محاور) وأدلة التفكيك وأسئلة الأمان موجودة في ملف واحد على الموقع.' }),
          el('p', { class: 'rm-small rm-muted', style: 'margin:0', text: 'عشان تعدّل موقف أو نصيحة، قول لClaude التعديل اللي عايزه، وهيتراجع منك قبل ما يتنشر.' }),
          el('a', { class: 'rm-btn rm-outline', href: '/assets/rmap-content.json', target: '_blank', rel: 'noopener', text: 'افتح ملف المحتوى' })
        ])
      ]),
      el('section', { class: 'rm-card rm-stack', style: 'margin-top:16px' }, [
        el('h2', { class: 'rm-h2', text: 'آخر العلاقات' }),
        rows.length ? el('div', { style: 'overflow-x:auto' }, [el('table', { class: 'ad-table' }, [
          el('thead', null, [el('tr', null, ['الكود', 'بدأت', 'خلّصوا', 'الحالة', ''].map(function (h) { return el('th', { scope: 'col', text: h }); }))]),
          el('tbody', null, rows)
        ])]) : el('p', { class: 'rm-muted', text: 'لسه محدش عمل الاختبار.' })
      ])
    ]);
  }

  fetch('/assets/rmap-content.json').then(function (r) { return r.json(); }).then(function (c) {
    c.axes.forEach(function (a) { NAMES[a.id] = a.name; });
  }).catch(function () {}).then(function () {
    if (!db) return msg('مش قادرين نوصل لقاعدة البيانات.');
    db.auth.getSession().then(function (s) { if (s.data && s.data.session) load(); else login(); });
  });
})();
