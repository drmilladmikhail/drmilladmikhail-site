"""Phase A pages (2026-11-05): /sessions/, /contact/, /help-now/, /privacy/, /terms/.

Called from tools/build_pages.py main(). Arabic only. Facts here must stay true:
- sessions: «جلسات نفسية أونلاين لأهلنا في مصر والوطن العربي». Since 2026-11-25 (his request «خلي حجز الجلسه
  للدكاترة كلهم وانا واحد منهم») the page books with every approved therapist; he is one of them (first card).
  His own session: 60 minutes, 1000 EGP. Cards come live from Supabase (therapists/list.js); the static card
  below is his, as the fallback.
  NEVER put sessions on English pages. No invented testimonials — only real ones with written consent.
- help-now numbers were checked on 2026-11-05 (sources in the page). Re-check them every few months.
- privacy describes the real data flows of the site. If you add any outside service, update /privacy/.
"""
import json
from urllib.parse import quote

UPDATED = "11 نوفمبر 2026"
WA = "12012758490"
WA_SHOW = "+1 201 275 8490"


def wa(msg):
    return f"https://wa.me/{WA}?text={quote(msg)}"


def _faq(items):
    return "\n".join(f'<details class="faq qa"><summary>{q}</summary><div class="qa-body"><p>{a}</p></div></details>' for q, a in items)


def _faq_ld(items, url):
    import re
    strip = lambda s: re.sub(r"<[^>]+>", "", s)
    return {"@type": "FAQPage", "@id": url + "#faq", "inLanguage": "ar",
            "mainEntity": [{"@type": "Question", "name": strip(q), "acceptedAnswer": {"@type": "Answer", "text": strip(a)}} for q, a in items]}


# ------------------------------------------------------------------ sessions
# 3D session visual, shared with the homepage «جلسات نفسية أونلاين» section (styles: assets/depth3d.css)
SESSION_3D = '''<figure class="sessions-visual s3d" data-d3="card">
        <div class="s3d-stage">
          <span class="s3d-plate s3d-p1" aria-hidden="true"></span><span class="s3d-plate s3d-p2" aria-hidden="true"></span>
          <img class="s3d-img" src="/assets/illustrations/session.svg" width="480" height="300" alt="رسم توضيحي لحوار داعم في جلسة نفسية عبر الإنترنت" loading="lazy" decoding="async">
          <span class="s3d-chip s3d-c1" aria-hidden="true">🔒 سرية تامة</span>
          <span class="s3d-chip s3d-c2" aria-hidden="true">🎧 فيديو أو صوت</span>
          <span class="s3d-chip s3d-c3" aria-hidden="true">⏱ ساعة كاملة</span>
        </div>
        <figcaption>مساحة آمنة للحوار والفهم وخطوات التغيير</figcaption>
      </figure>'''


OWNER_CARD = '''<article class="tl-card">
        <a class="tl-head" href="/therapists/millad-mikhail/"><picture><source srcset="/assets/millad-mikhail-photo.webp" type="image/webp"><img class="tl-photo" src="/assets/millad-mikhail-photo.jpg" alt="صورة دكتور ميلاد ميخائيل" width="72" height="72" loading="lazy" decoding="async"></picture><span class="tl-id"><b class="tl-name">د. ميلاد ميخائيل</b><span class="tl-title">استشاري العلاج النفسي والأسري</span></span></a>
        <ul class="tl-tags"><li>العلاقات والتعلّق</li><li>القلق والضغوط</li><li>الفراغ وفقدان المعنى</li><li>تقدير الذات</li></ul>
        <p class="tl-price"><span>الجلسة</span><b>ساعة كاملة · 1000 جنيه مصري</b></p>
        <div class="tl-actions"><a class="tl-btn tl-primary" href="{book}" target="_blank" rel="noopener">تواصل على واتساب</a><a class="tl-btn" href="/therapists/millad-mikhail/">البروفايل</a></div>
      </article>'''


def _therapist_cards(ba, book):
    """Static fallback cards for every published therapist (site owner first), so Googlebot
    discovers every published /therapists/<slug>/ page without waiting for Supabase JS."""
    from pathlib import Path
    import re
    esc = ba.esc
    cards = [OWNER_CARD.format(book=book)]
    tdir = Path(__file__).resolve().parents[1] / "content" / "therapists"
    if not tdir.is_dir():
        return "\n".join(cards)
    for jf in sorted(tdir.glob("*.json")):
        if jf.stem == "millad-mikhail":
            continue
        try:
            t = json.loads(jf.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if t.get("preview"):
            continue
        slug = t.get("slug") or jf.stem
        name = t.get("name") or ""
        title = t.get("title") or "معالج نفسي"
        profile = f"/therapists/{slug}/"
        initial = (re.sub(r"^(?:د\.?\s*|دكتور(?:ة)?\s*|أ\.?\s*)", "", name).strip()[:1] or "م")
        tags = "".join(f"<li>{esc(s)}</li>" for s in (t.get("specialties") or [])[:4] if s)
        tags_html = f'<ul class="tl-tags">{tags}</ul>' if tags else ""
        priced = [s for s in (t.get("sessions") or []) if isinstance(s, dict) and s.get("price")]
        price_html = ""
        if priced:
            p0 = priced[0]
            lbl = (f"{p0['length']} · " if p0.get("length") else "") + str(p0["price"])
            price_html = f'<p class="tl-price"><span>الجلسة</span><b>{esc(lbl)}</b></p>'
        wa_num = re.sub(r"[^0-9]", "", str(t.get("contact_whatsapp") or ""))
        wa_btn = ""
        if wa_num:
            msg = f"أهلًا {name}، أنا جاي من الموقع وعايز أحجز جلسة نفسية أونلاين. أنا مقيم في: "
            wa_btn = f'<a class="tl-btn tl-primary" href="https://wa.me/{wa_num}?text={quote(msg)}" target="_blank" rel="noopener">تواصل على واتساب</a>'
        cards.append(
            f'<article class="tl-card">\n'
            f'        <a class="tl-head" href="{profile}"><span class="tl-photo tl-initial" aria-hidden="true">{esc(initial)}</span>'
            f'<span class="tl-id"><b class="tl-name">{esc(name)}</b><span class="tl-title">{esc(title)}</span></span></a>\n'
            f'        {tags_html}\n'
            f'        {price_html}\n'
            f'        <div class="tl-actions">{wa_btn}<a class="tl-btn" href="{profile}">البروفايل</a></div>\n'
            f'      </article>'
        )
    return "\n      ".join(cards)


def sessions_page(ba, page, write, SITE):
    book = wa("أهلًا د. ميلاد، أنا جاي من الموقع وعايز أحجز جلسة نفسية أونلاين. أنا مقيم في: ")
    faq = [
        ("الجلسة بتبقى إزاي؟", "أونلاين، فيديو أو صوت حسب راحتك. بتتفق مع المعالج على الميعاد وطريقة الدفع على واتساب."),
        ("لازم أفتح الكاميرا؟", "لأ. لو مرتاح أكتر بالصوت بس، مفيش أي مشكلة."),
        ("الكلام اللي بقوله بيفضل سر؟", "أيوه. كل اللي بيتقال في الجلسة سري. الاستثناء الوحيد، زي ما هو متعارف عليه في كل المهن النفسية، لو فيه خطر حقيقي ووشيك على حياتك أو حياة حد تاني، ساعتها الأولوية إننا نحافظ على سلامتك."),
        ("هحتاج كام جلسة؟", "بيختلف من شخص للتاني ومن مشكلة للتانية. في أول جلسة بنفهم اللي انت محتاجه، وبنتفق سوا على خطة تناسبك."),
        ("أختار مين من المعالجين؟", "اقرا بروفايل كل معالج: تخصصه، وطريقته، وشهاداته. واختار الأقرب للي انت محتاجه. وتقدر تسأله على واتساب قبل ما تحجز."),
        ("السعر كام؟", "السعر بيختلف من معالج للتاني، ومكتوب على كارت كل واحد وفي البروفايل بتاعه."),
        ("لو محتاج دوا؟", "الجلسات مش بيتكتب فيها أدوية. لو حالتك محتاجة تقييم دوائي، المعالج هيقولك بصراحة وينصحك تروح لدكتور نفسي."),
        ("لو أنا في أزمة دلوقتي؟", 'الجلسات مش خدمة طوارئ. لو انت في خطر دلوقتي، روح لصفحة <a href="/help-now/">محتاج مساعدة دلوقتي</a> أو كلّم الإسعاف.'),
    ]
    topics = [
        ("العلاقات والتعلّق", "ليه بتختار نفس النوع كل مرة؟ وإزاي تخرج من علاقة بتوجعك وتختار صح."),
        ("القلق والضغوط", "لما دماغك مش بتبطّل تفكير، والقلق مأثر على نومك وشغلك."),
        ("الفراغ وفقدان المعنى", "لما تحس إن حياتك مالهاش طعم. وده تخصص رسالة الدكتوراه لـ د. ميلاد ميخائيل: الإرشاد بالمعنى."),
        ("تقدير الذات وجلد الذات", "الصوت اللي جواك اللي دايمًا شايفك مش كفاية."),
        ("العادات اللي مش قادر تبطّلها", 'زي مشاهدة الإباحية والسلوك الجنسي القهري. من غير حكم عليك. <a href="/porn-addiction/">اقرا الصفحة الخاصة</a>.'),
        ("الحزن والانفصال", "لما تخسر حد أو علاقة، ومحتاج حد يسمعك وانت بتعدّي الفترة دي."),
    ]
    tcards = "\n".join(f'<li><b>{t}</b><span>{d}</span></li>' for t, d in topics)
    # 2026-11-10 (his request): types of psychological disorders and other therapy approaches.
    disorders = [
        ("الاكتئاب", "الحزن اللي مش بيمشي، وفقدان الشغف والطاقة."),
        ("اضطرابات القلق", "القلق العام، ونوبات الهلع، والرهاب الاجتماعي، والمخاوف."),
        ("الوسواس القهري", "الأفكار اللي بتلحّ عليك، والتصرفات اللي مش قادر توقفها."),
        ("الصدمات النفسية", "آثار المواقف الصعبة، واضطراب ما بعد الصدمة."),
        ("الحزن بعد الفقد", "لما الحزن على حد غالي يطوّل ويوقف حياتك."),
        ("الإدمان السلوكي", "الإباحية، والموبايل، والألعاب، وأي عادة سايقاك."),
        ("الضغوط وصعوبات التكيّف", "الغربة، وتغيير الشغل، والانفصال، وضغوط الحياة."),
        ("مشاكل الأسرة والزواج", "الخلافات الزوجية، والتواصل في البيت، وتربية الأولاد."),
    ]
    therapies = [
        ("العلاج المعرفي السلوكي (CBT)", "بنفهم الأفكار اللي بتوجعك ونغيّرها بخطوات عملية."),
        ("العلاج بالمعنى (Logotherapy)", "إزاي تلاقي معنى يسندك وقت الصعب (تخصص رسالة الدكتوراه لـ د. ميلاد ميخائيل)."),
        ("العلاج بالقبول والالتزام (ACT)", "تعيش بقيمك حتى والمشاعر الصعبة موجودة."),
        ("العلاج الأسري والزوجي", "جلسات للزوجين أو الأسرة، عشان تفهموا بعض وتحلّوا الخلاف."),
        ("العلاج باليقظة الذهنية", "تمارين تهدّي الجسم والدماغ وتقلل التوتر."),
        ("العلاج المرتكز على الحلول", "جلسات مركّزة على أهداف صغيرة وواضحة."),
    ]
    dcards = "\n".join(f'<li><b>{t}</b><span>{d}</span></li>' for t, d in disorders)
    thcards = "\n".join(f'<li><b>{t}</b><span>{d}</span></li>' for t, d in therapies)
    body = f'''  <section class="page-hero">
    <div class="wrap narrow">
      <p class="kicker-g">لأهلنا في مصر والوطن العربي</p>
      <h1>جلسات نفسية أونلاين</h1>
      <p class="lead">لو حاسس إنك محتاج حد يسمعك بجد، ويساعدك تفهم نفسك وتبدأ تتحسن، الجلسات دي ليك. بالعربي، فيديو أو صوت، ومن بيتك.</p>
      {SESSION_3D}
    </div>
  </section>
  <section class="section">
    <div class="wrap narrow">
      <h2 class="sec-h" id="choose">اختار المعالج</h2>
      <p class="tl-intro">كل المعالجين هنا متراجعة بياناتهم. اختار الأقرب للي انت محتاجه، وتواصل معاه مباشرة على واتساب.</p>
      <link rel="stylesheet" href="/therapists/list.css">
      <div id="tp-list" class="tl-grid" aria-live="polite">{_therapist_cards(ba, book)}</div>

      <h2 class="sec-h">الحجز بيمشي إزاي؟</h2>
      <ol class="how">
        <li><b>اختار المعالج وابعتله على واتساب</b><span>قول اسمك الأول بس، وانت مقيم فين، ولو حابب قول الموضوع باختصار.</span></li>
        <li><b>تتفقوا على ميعاد</b><span>تختاروا وقت يناسبك، وتتفقوا على السعر وطريقة الدفع.</span></li>
        <li><b>الجلسة</b><span>ساعة أونلاين، فيديو أو صوت. اختار مكان هادي تقدر تتكلم فيه براحتك.</span></li>
      </ol>

      <h2 class="sec-h">ممكن نشتغل سوا على</h2>
      <ul class="topic-cards">
{tcards}
      </ul>

      <h2 class="sec-h">اضطرابات نفسية بنشتغل عليها</h2>
      <ul class="topic-cards topic-cards-dx">
{dcards}
      </ul>
      <p class="ses-medical">لو الحالة محتاجة دوا أو متابعة طبية (زي الاضطراب ثنائي القطب، أو الذهان، أو أفكار الانتحار)، الطبيب النفسي هو الأساس، والجلسات بتبقى جنبه مش بداله.</p>

      <h2 class="sec-h">أنواع العلاج المتاحة</h2>
      <ul class="topic-cards topic-cards-tx">
{thcards}
      </ul>
      <p class="ses-medical">كل معالج بيكتب في البروفايل بتاعه الطرق اللي بيشتغل بيها. وفي أول جلسة بتختاروا سوا الطريقة الأنسب ليك.</p>


      <h2 class="sec-h">أسئلة قبل الحجز</h2>
      {_faq(faq)}

      <p>لسه متردد؟ اقرا <a href="/articles/first-therapy-session/">أول جلسة علاج نفسي: بيحصل فيها إيه</a>، و<a href="/articles/does-therapy-work/">العلاج النفسي بيفيد فعلًا؟ الأبحاث بتقول إيه</a>، ولو الموضوع يخص علاقتكم: <a href="/articles/couples-counseling/">استشارات العلاقات الزوجية: امتى تحتاجوها</a>.</p>

      <div class="note-box">
        <h2>كنت في جلسات مع معالج من هنا؟</h2>
        <p>رأيك بيفرق مع ناس تانية مترددة. لو حابب تكتبه، ابعته على واتساب وقول هل موافق ننشره <b>من غير اسمك</b> ولا لأ. مش هننشر أي رأي من غير موافقة صاحبه.</p>
        <div class="actions"><a class="btn" href="{wa('رأيي في الجلسات: ... (موافق/مش موافق إنه يتنشر في الموقع من غير اسمي)')}" target="_blank" rel="noopener">ابعت رأيك</a></div>
      </div>

      <div class="safety-note" role="note"><p><b>مهم:</b> الجلسات مش خدمة طوارئ. لو انت في خطر دلوقتي أو عندك أفكار تأذي بيها نفسك، روح <a href="/help-now/">صفحة المساعدة الفورية</a>، أو كلّم الخط الساخن للدعم النفسي في مصر <a href="tel:16328">16328</a>.</p></div>
      {ba.share_block(SITE + "/sessions/", "جلسات نفسية أونلاين", "شارك الصفحة")}
    </div>
  </section>
  <script src="/assets/vendor/supabase/supabase.js" defer></script>
  <script src="/therapists/sb.js" defer></script>
  <script src="/therapists/list.js" defer></script>'''
    url = f"{SITE}/sessions/"
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "Service", "@id": url + "#service", "name": "جلسات نفسية أونلاين", "url": url,
         "serviceType": "جلسات نفسية أونلاين", "provider": {"@id": SITE + "/#person"},
         "areaServed": ["Egypt", "Arab world"]},
        _faq_ld(faq, url)]}
    write("sessions", page("sessions", "جلسات نفسية أونلاين: احجز جلستك بسرية (فيديو أو صوت)",
                           "جلسات نفسية أونلاين لأهلنا في مصر والوطن العربي مع معالجين نفسيين متراجعة بياناتهم: فيديو أو صوت، سرية، وتواصل مع المعالج اللي تختاره على واتساب.", body, ld))


# ------------------------------------------------------------------ contact
def contact_page(ba, page, write, SITE):
    cards = [
        ("واتساب", f'للحجز أو أي سؤال. <bdi dir="ltr" style="white-space:nowrap">{WA_SHOW}</bdi>', wa("أهلًا د. ميلاد، أنا جاي من الموقع و"), "ابعت رسالة"),
        ("محاضرات وورش وتعاون", "جامعة، أو مدرسة، أو كنيسة، أو جمعية، أو برنامج عايز يستضيفك؟", wa("أهلًا د. ميلاد، عايز أتكلم معاك عن محاضرة/ورشة/تعاون: "), "اطلب محاضرة"),
        ("سؤال من غير اسمك", "لو مكسوف تسأل، ابعت سؤالك من غير اسم، وممكن نجاوبه في الموقع.", "/ask/", "اسأل من غير اسمك"),
    ]
    cl = "\n".join(f'''<li class="c-card"><h2>{t}</h2><p>{d}</p><a class="btn{' primary' if i == 0 else ''}" href="{h}"{' target="_blank" rel="noopener"' if h.startswith('http') else ''}>{b}</a></li>''' for i, (t, d, h, b) in enumerate(cards))
    socials = [("قناة «جلسة شيزلونج» على يوتيوب", "https://www.youtube.com/@DrMilladMikhail"), ("مدونة «راحة البال»", "https://blog.drmilladmikhail.com/"),
               ("صفحة المؤلف على أمازون", "https://www.amazon.com/stores/DR.-Millad-Mikhail/author/B0HW6L21FN"), ("فيسبوك", "https://www.facebook.com/millad.mounir"), ("LinkedIn", "https://www.linkedin.com/in/dr-millad-mikhail-a57b0b215"),
               ("ORCID (الأبحاث)", "https://orcid.org/0009-0002-9254-367X")]
    sl = "\n".join(f'<li><a href="{u}" target="_blank" rel="me noopener">{n}</a></li>' for n, u in socials)
    body = f'''  <section class="page-hero">
    <div class="wrap narrow">
      <p class="kicker-g">تواصل معايا</p>
      <h1>عايز تكلّمني؟</h1>
      <p class="lead">أسرع طريقة هي واتساب. وغالبًا برد خلال يوم أو اتنين.</p>
    </div>
  </section>
  <section class="section">
    <div class="wrap narrow">
      <ul class="contact-cards">
{cl}
      </ul>
      <h2 class="sec-h">أو ابعتلي رسالة من هنا</h2>
      <form class="contact-form" action="https://formsubmit.co/4a0e7fcd2d8f19c0bc8d73ab3b124ba8" method="POST">
        <input type="hidden" name="_subject" value="رسالة جديدة من صفحة تواصل (الموقع)">
        <input type="hidden" name="_captcha" value="false">
        <input type="hidden" name="_template" value="table">
        <input type="text" name="_honey" class="_honey" tabindex="-1" autocomplete="off" aria-hidden="true">
        <label>اسمك<input type="text" name="name" required autocomplete="name" placeholder="اسمك"></label>
        <label>إيميلك (عشان أقدر أرد عليك)<input type="email" name="email" required dir="ltr" autocomplete="email" placeholder="you@example.com"></label>
        <label>رسالتك<textarea name="message" required rows="6" placeholder="اكتب رسالتك هنا"></textarea></label>
        <button class="btn primary" type="submit">ابعت الرسالة</button>
        <p class="form-note">الرسالة بتوصلني على الإيميل مباشرة. متكتبش فيها بيانات حساسة، وللحجز السريع استخدم واتساب.</p>
      </form>
      <h2 class="sec-h">تابعني</h2>
      <ul class="plain-links">
{sl}
      </ul>
      <div class="safety-note" role="note"><p><b>لو انت في أزمة دلوقتي</b> متستناش رد على رسالة: روح <a href="/help-now/">صفحة المساعدة الفورية</a>.</p></div>
    </div>
  </section>'''
    ld = {"@context": "https://schema.org", "@type": "ContactPage", "url": f"{SITE}/contact/", "inLanguage": "ar", "about": {"@id": f"{SITE}/#person"}}
    write("contact", page("contact", "تواصل معايا", "تواصل مع د. ميلاد ميخائيل: واتساب للحجز والأسئلة، وطلبات المحاضرات والورش والتعاون، وسؤال من غير اسمك.", body, ld))


# ------------------------------------------------------------------ help now
HELPLINES = [
    # (country, [(name, number, tel, note)])
    ("مصر", [("الخط الساخن للدعم النفسي (الأمانة العامة للصحة النفسية)", "16328", "16328", ""),
             ("الخط الساخن لعلاج الإدمان (صندوق مكافحة الإدمان)", "16023", "16023", "مجاني وسري"),
             ("الإسعاف", "123", "123", ""),
             ("الشرطة", "122", "122", ""),
             ("المجلس القومي للمرأة (عنف ضد المرأة)", "15115", "15115", "")]),
    ("لبنان", [("خط الحياة «إمبريس» للدعم النفسي ومنع الانتحار", "1564", "1564", "")]),
    ("قطر", [("الخط الوطني للصحة النفسية (مؤسسة حمد الطبية)", "16000", "16000", "")]),
    ("الإمارات", [("خط الأمل للدعم النفسي", "800 4673", "8004673", "800-HOPE")]),
    ("أمريكا", [("خط الأزمات النفسية", "988", "988", "اتصال أو رسالة"), ("الطوارئ", "911", "911", "")]),
]


def help_now_page(ba, page, write, SITE):
    blocks = ""
    for country, rows in HELPLINES:
        lis = "".join(f'<li><span class="hl-name">{n}{f"<small>{note}</small>" if note else ""}</span><a class="hl-num" href="tel:{tel}"><bdi dir="ltr">{num}</bdi></a></li>' for n, num, tel, note in rows)
        blocks += f'<section class="hl-country" aria-label="{country}"><h2>{country}</h2><ul class="hl-list">{lis}</ul></section>\n'
    body = f'''  <section class="page-hero hero-urgent">
    <div class="wrap narrow">
      <p class="kicker-g">محتاج مساعدة دلوقتي</p>
      <h1>لو انت في خطر دلوقتي، كلّم حد حالًا</h1>
      <p class="lead">لو عندك أفكار تأذي بيها نفسك أو حد تاني، أو حاسس إنك مش قادر تكمّل، متستناش. كلّم رقم من دول، أو روح أقرب طوارئ، أو اتصل بحد بتثق فيه وقوله «أنا محتاجك دلوقتي».</p>
    </div>
  </section>
  <section class="section">
    <div class="wrap narrow">
      <div class="hl-grid">
{blocks}      </div>
      <div class="note-box">
        <h2>بلدك مش في الليستة؟</h2>
        <p>موقع <a href="https://findahelpline.com/" target="_blank" rel="noopener">Find A Helpline</a> فيه خطوط دعم نفسي مجانية في دول كتير، وبيتحدّث باستمرار. ولو مش لاقي، اتصل برقم الطوارئ في بلدك.</p>
      </div>
      <h2 class="sec-h">لحد ما تكلّم حد</h2>
      <ul class="calm-steps">
        <li>ابعد عن أي حاجة ممكن تأذيك، أو اطلب من حد يشيلها من جنبك.</li>
        <li>متقعدش لوحدك. روح مكان فيه ناس، أو خلي حد ييجي يقعد معاك.</li>
        <li>اتنفس ببطء: شهيق وانت بتعد لـ 4، وزفير وانت بتعد لـ 6. كرر 5 مرات.</li>
        <li>افتكر إن الإحساس ده، مهما كان تقيل، بيتغير. وفيه ناس شغلتها إنها تساعدك تعدّيه.</li>
      </ul>
      <p class="fine-print">رقم الأمانة العامة للصحة النفسية في مصر (16328) اتراجع يوم 10 نوفمبر 2026 من <a href="https://www.100millionseha.eg/happiness" target="_blank" rel="noopener">الموقع الرسمي لمبادرة «100 مليون صحة»</a>. باقي الأرقام اتراجعت يوم {UPDATED}. لو لقيت رقم مش شغال، ابعتلنا على <a href="/contact/">صفحة التواصل</a> عشان نصلحه.</p>
    </div>
  </section>'''
    ld = {"@context": "https://schema.org", "@type": "WebPage", "url": f"{SITE}/help-now/", "inLanguage": "ar",
          "name": "محتاج مساعدة دلوقتي", "about": "Crisis and mental health helplines in Egypt and Arab countries"}
    write("help-now", page("help-now", "محتاج مساعدة دلوقتي",
                           "أرقام الطوارئ وخطوط الدعم النفسي المجانية في مصر والدول العربية: الخط الساخن للدعم النفسي 16328، وعلاج الإدمان 16023، وأكتر.", body, ld))


# ------------------------------------------------------------------ privacy
def privacy_page(ba, page, write, SITE):
    body = f'''  <section class="page-hero">
    <div class="wrap narrow">
      <p class="kicker-g">سياسة الخصوصية</p>
      <h1>بياناتك… وإيه اللي بيحصل فيها</h1>
      <p class="lead">آخر تحديث: {UPDATED}</p>
    </div>
  </section>
  <section class="section">
    <div class="wrap narrow">
      <div class="summary-box">
        <h2>باختصار</h2>
        <ul>
          <li>مفيش حسابات ولا تسجيل دخول في الموقع.</li>
          <li><b>نتايج الاختبارات مش بتتبعت لأي حد.</b> بتتحسب على جهازك وبس.</li>
          <li>مفيش كوكيز إعلانات ولا تتبّع ليك من موقع للتاني.</li>
          <li>بنعدّ الزيارات بشكل إجمالي، من غير ما نعرف انت مين، ومش بنشارك البيانات دي مع أي حد للإعلانات.</li>
        </ul>
      </div>
      <div class="post-body">
<h2>الاختبارات والتحديات</h2>
<p>إجابات الاختبارات النفسية بتتحسب في المتصفح على جهازك، ومش بتتبعت لسيرفر ولا بتتحفظ عندنا. لو قفلت الصفحة، الإجابات بتروح.</p>
<p><b>«أدوات لحياتك»:</b> اللي بتكتبه في أدوات <a href="/life-tools/">أدوات لحياتك</a> بيفضل في الصفحة وبس: مش بيتبعت لسيرفر، ومش بيتحفظ في المتصفح، وبيتمسح لما تقفل الصفحة أو تدوس «ابدأ من جديد». لو طبعت أو حفظت PDF، الملف بيتعمل على جهازك برا الموقع وانت المسؤول عنه.</p>
<p><b>«اكتشاف مشاعرك»:</b> اللي بتكتبه في <a href="/discover-feelings/">اكتشاف مشاعرك</a> (كلمات البحث، والمشاعر اللي بتختارها، وإجاباتك على الأسئلة) بيفضل في الصفحة وبس: مش بيتبعت لسيرفر، ومش بيتحفظ في المتصفح، ومش بيظهر في عنوان الصفحة، وبيتمسح لما تقفل الصفحة أو تدوس «ابدأ من جديد». لو طبعت أو حفظت PDF، الملف بيتعمل على جهازك برا الموقع وانت المسؤول عنه.</p>
<p>تقدّم «التحديات القصيرة» (الأيام اللي علّمت عليها) بيتحفظ في متصفحك انت بس (اسمها <bdi dir="ltr">localStorage</bdi>). محدش غيرك يقدر يشوفه، وتقدر تمسحه لما تمسح بيانات الموقع من إعدادات المتصفح.</p>
<p><b>«محفوظاتي»:</b> لما تضغط «احفظ على جهازي»، بيتحفظ معرّف عنوان الحكاية أو التمرين في متصفحك فقط، من غير حساب أو إرسال قائمة المحفوظات للموقع. الحفظ ده ما بيشملش إجابات المواقف أو ملاحظات التمارين. أي حد بيستخدم نفس المتصفح على جهاز مشترك ممكن يشوف العناوين؛ تقدر تشيل عنوان واحد أو تمسح المحفوظات من <a href="/saved/">محفوظاتي</a> من غير مسح ملاحظاتك أو تقدم التحديات. مفيش مزامنة بين الأجهزة، ومسح بيانات الموقع أو انتهاء جلسة التصفح الخاص ممكن يفقدك المحفوظات.</p>
<p>كارت النتيجة اللي ممكن تعمله في بعض الاختبارات بيترسم على جهازك، ومش بيتبعت لحد إلا لو انت نشرته بنفسك.</p>
<p><b>«دوّر واكتشف»:</b> البحث في الحكايات والتمارين والقاموس والمقالات والأبحاث بيحصل داخل الصفحة على جهازك. كلمات البحث ونوع المحتوى المختار مش بيتبعتوا للموقع، ومش بيتخزنوا في بيانات المتصفح أو رابط الصفحة. قائمة البحث مبنية من محتوى الموقع العام فقط، مش من ملاحظاتك أو محفوظاتك. روابط الأبحاث بتحتوي على معرّف البحث العام لفتح البحث المقصود، مش كلمات بحثك. مفيش تتبّع لاختيارات البحث، وميزة حفظ العناوين اختيارية ومنفصلة.</p>

<h2>النشرة البريدية</h2>
<p>لو اشتركت في <a href="/newsletter/">نشرة راحة البال</a>، إيميلك بيتستقبل عبر خدمة استقبال النماذج <b>FormSubmit</b> وبيوصلنا عشان نضيفك لقائمة الإرسال. بنستخدم الإيميل للنشرة بس: رسالة واحدة كل أسبوع، من غير إعلانات. تقدر تلغي اشتراكك في أي وقت بردّك على أي رسالة أو بمراسلتنا، ومش بنبيع ولا بنشارك الإيميلات مع أي حد تحت أي ظرف. FormSubmit بتطبّق سياستها على معالجة النماذج.</p>

<h2>إحصائيات الزوار</h2>
<p>بنستخدم <b>Cloudflare Web Analytics</b> عشان نعرف أنهي صفحات الناس بتقراها أكتر. الخدمة دي مش بتستخدم كوكيز، ومش بتعرف هويتك. بتدّينا أرقام إجمالية بس: عدد الزيارات، والصفحات، ونوع الجهاز، والبلد.</p>
<p>وبنستخدم كمان <b>Google Analytics 4</b> عشان نفهم الناس بتوصل للموقع منين (بحث جوجل، سوشيال ميديا، أو غيره) وبتقرا قد إيه. بيحط كوكي باسم <bdi dir="ltr">_ga</bdi> فيها رقم عشوائي يفرّق بين الزيارات، ومش فيها اسمك ولا إيميلك. Google Analytics 4 مش بيسجّل عنوان الـ IP بتاعك. قفلنا فيه الإعلانات وإشارات Google (<bdi dir="ltr">Google signals</bdi>)، ومش بنربطه بأي حساب إعلانات. للزوار من أوروبا وبريطانيا وسويسرا بيشتغل من غير كوكيز خالص. اللي بيوصلنا: الصفحات اللي اتفتحت، ومصدر الزيارة، والبلد والمدينة بشكل تقريبي، ونوع الجهاز. الإجابات والكلام اللي بتكتبه في الاختبارات والأدوات مش بيتبعت لـ Google ولا لأي حد. ولو مش عايز تتحسب خالص، تقدر تستخدم إضافة <a href="https://tools.google.com/dlpage/gaoptout" target="_blank" rel="noopener">إيقاف Google Analytics</a> أو تقفل الكوكيز من إعدادات المتصفح.</p>

<h2>لما تبعتلنا حاجة</h2>
<p><b>«اسأل من غير اسمك»:</b> الفورم ده على Google Forms، والإجابات بتتحفظ في حساب Google بتاع د. ميلاد. متكتبش اسمك أو رقمك في السؤال. وفيه خانة اختيارية للإيميل، لو كتبته هيتستخدم بس عشان نرد عليك. ومش هننشر أي سؤال في الموقع غير لو وافقت على ده في الفورم، ومن غير أي بيانات تعرّف بيك. Google بتطبّق كمان سياسة الخصوصية بتاعتها على الفورم.</p>
<p><b>واتساب:</b> لما تكلّمنا على واتساب، رقمك ورسايلك بيبقوا عند واتساب (Meta) حسب سياستهم. بنستخدمهم بس عشان نرد عليك ونرتّب الجلسات، ومش بنشاركهم مع حد.</p>

<h2>الجلسات</h2>
<p>كل اللي بيتقال في الجلسات سري. الاستثناء الوحيد هو لو فيه خطر حقيقي ووشيك على حياتك أو حياة حد تاني. ساعتها الأولوية إننا نحافظ على السلامة.</p>

<h2>حاجات بتتحمّل من مواقع تانية</h2>
<ul>
<li><b>الخطوط:</b> متخزنة على سيرفر الموقع نفسه، فمتصفحك مش بيكلّم Google عشانها.</li>
<li><b>بعض الصور:</b> بتتحمّل من Unsplash.</li>
<li><b>الفيديوهات:</b> مش بتتحمّل من يوتيوب غير لما تدوس «تشغيل»، ومن نسخة يوتيوب المخصصة لتقليل التتبّع (<bdi dir="ltr">youtube-nocookie</bdi>).</li>
<li><b>أزرار المشاركة:</b> مجرد لينكات بتفتح واتساب أو فيسبوك أو غيرهم. الموقع مش بيحمّل أي كود منهم.</li>
</ul>

<h2>الأمان</h2>
<p>الموقع شغال على <bdi dir="ltr">HTTPS</bdi>، يعني الاتصال بينك وبينه متشفّر. ومعمول بسياسة أمان (<bdi dir="ltr">CSP</bdi>) بتمنع تشغيل أي كود من أماكن مش معروفة.</p>

<h2>الأطفال</h2>
<p>الموقع معمول للكبار، وبعض صفحاته مكتوب عليها <bdi dir="ltr">18+</bdi>. لو عندك أقل من 18 سنة ومحتاج مساعدة، كلّم حد كبير بتثق فيه، أو شوف <a href="/help-now/">صفحة المساعدة الفورية</a>.</p>

<h2>لو عندك سؤال أو طلب</h2>
<p>لو عايز تسأل عن بياناتك، أو تطلب مسح رسالة أو سؤال بعتّه، كلّمنا من <a href="/contact/">صفحة التواصل</a>. ولو غيّرنا السياسة دي، هنحدّث تاريخ «آخر تحديث» فوق.</p>
      </div>
    </div>
  </section>'''
    ld = {"@context": "https://schema.org", "@type": "WebPage", "url": f"{SITE}/privacy/", "inLanguage": "ar", "name": "سياسة الخصوصية"}
    write("privacy", page("privacy", "سياسة الخصوصية", "سياسة الخصوصية لموقع د. ميلاد ميخائيل: نتايج الاختبارات بتتحسب على جهازك ومش بتتبعت، ومفيش كوكيز إعلانات، وإحصائيات زوار من غير ما نعرف هويتك.", body, ld))


# ------------------------------------------------------------------ terms
def terms_page(ba, page, write, SITE):
    body = f'''  <section class="page-hero">
    <div class="wrap narrow">
      <p class="kicker-g">الشروط وإخلاء المسؤولية</p>
      <h1>قبل ما تستخدم الموقع</h1>
      <p class="lead">آخر تحديث: {UPDATED}</p>
    </div>
  </section>
  <section class="section">
    <div class="wrap narrow">
      <div class="post-body">
<h2>المحتوى للتوعية</h2>
<p>المقالات والفيديوهات والأسئلة والإجابات وأوراق التمرين في الموقع ده للتوعية وفهم النفس. هي <b>مش تشخيص</b>، ومش بديل عن تقييم أو علاج مع متخصص يعرف حالتك.</p>

<h2>الاختبارات أدوات فحص مبدئي</h2>
<p>الاختبارات مبنية على مقاييس علمية منشورة، بس النسخة العربية مبسّطة ومش النسخة المقننة رسميًا. النتيجة بتديك فكرة، ومش بتقول إن عندك أو معندكش اضطراب. التشخيص بيكون بس من متخصص بعد تقييم كامل.</p>

<h2>الموقع مش خدمة طوارئ</h2>
<p>لو انت في خطر، متعتمدش على الموقع ولا على رسالة واتساب. روح <a href="/help-now/">صفحة المساعدة الفورية</a> أو أقرب طوارئ.</p>

<h2>الجلسات</h2>
<p>الجلسات النفسية الأونلاين مدتها ساعة، وسعرها 1000 جنيه مصري. الميعاد وطريقة الدفع بيتحددوا بالاتفاق على واتساب قبل الجلسة. وتفاصيلها في <a href="/sessions/">صفحة الجلسات</a>.</p>

<h2>حقوق المحتوى</h2>
<p>المحتوى المكتوب والرسومات حقوقها لـ د. ميلاد ميخائيل. تقدر تشارك لينكات الصفحات براحتك، وتطبع أوراق التمرين لاستخدامك الشخصي أو مع مجموعة بتساعدها، من غير ما تبيعها أو تشيل اسم المصدر منها. ولو عايز تنقل مقال كامل في مكان تاني، كلّمنا الأول.</p>
<p>المقاييس النفسية حقوقها لأصحابها، ومذكور مصدر كل مقياس ورخصته في صفحته.</p>

<h2>لينكات لمواقع تانية</h2>
<p>فيه لينكات لمواقع تانية، زي أمازون ويوتيوب وخطوط الدعم. إحنا مش مسؤولين عن محتوى المواقع دي أو سياساتها.</p>

<h2>تعديل الشروط</h2>
<p>ممكن نحدّث الشروط دي، وساعتها هيتغير تاريخ «آخر تحديث» فوق. ولو عندك أي سؤال، كلّمنا من <a href="/contact/">صفحة التواصل</a>.</p>
      </div>
    </div>
  </section>'''
    ld = {"@context": "https://schema.org", "@type": "WebPage", "url": f"{SITE}/terms/", "inLanguage": "ar", "name": "الشروط وإخلاء المسؤولية"}
    write("terms", page("terms", "الشروط وإخلاء المسؤولية", "شروط استخدام موقع د. ميلاد ميخائيل: المحتوى للتوعية ومش تشخيص، والاختبارات فحص مبدئي، والموقع مش خدمة طوارئ.", body, ld))


def build_all(ba, page, write, SITE):
    sessions_page(ba, page, write, SITE)
    contact_page(ba, page, write, SITE)
    help_now_page(ba, page, write, SITE)
    privacy_page(ba, page, write, SITE)
    terms_page(ba, page, write, SITE)
