#!/usr/bin/env python3
"""Build the standalone Arabic pages of drmilladmikhail.com:

  start/index.html    «ابدأ من هنا» — a guide to everything free on the site
  book/index.html     «الكتب» — a calm library page for both books (not a sales page)
  battery/index.html  «بطاريتي 1%» — coming-soon page for the next book
  science-of-calm/index.html  «علم الهدوء» — book page with its chapters

Run:  python3 tools/build_pages.py   (build_articles.py also calls it)
Lists (latest articles, tests, video topics) are read from the site's data files,
so the pages stay current when the scheduled tasks add content.
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import build_articles as ba  # noqa: E402

SITE, esc = ba.SITE, ba.esc


def load(path, default):
    p = os.path.join(ROOT, path)
    if os.path.exists(p):
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    return default


def page(slug, title, desc, body, ld, og=f"{SITE}/assets/og/home.jpg"):
    url = f"{SITE}/{slug}/"
    return f'''<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)} | د. ميلاد ميخائيل</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{url}">
{ba.social(url, title, desc, og, title, "website")}
<meta name="theme-color" content="#2f6f62">
{ba.FONTS}
<script type="application/ld+json">
{json.dumps(ld, ensure_ascii=False, indent=2)}
</script>
</head>
<body>
{ba.TOPBAR}
<main id="main">
{body}
</main>
{ba.FOOTER}
<script src="/assets/share.js" defer></script>
<script src="/assets/helper.js" defer></script>
</body>
</html>
'''


def write(slug, html):
    d = os.path.join(ROOT, slug)
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "index.html"), "w", encoding="utf-8") as f:
        f.write(html)


# ------------------------------------------------------------------ start
def start_page():
    tests = load("tests/tests.json", [])
    arts = ba.load()
    vids = load("assets/videos.json", {})
    cats = [c for c in vids.get("categories", []) if c["slug"] != "other"]
    test_li = "\n".join(f'<li><a href="/tests/{t["slug"]}/">{esc(t["title"])}</a></li>' for t in tests)
    art_cards = "\n        ".join(ba.card(a, "h3") for a in arts[:3])
    vid_chips = "\n".join(f'<a href="/videos/#{c["slug"]}">{esc(c["name"])}</a>' for c in cats)
    extra = []
    for slug, label, note in (("questions", "أسئلة محرجة وإجابات علمية", "اللي بتتكسف تسأله، من غير حكم."),
                              ("ask", "اسأل من غير اسمك", "ابعت سؤالك المحرج، ومحدش هيعرف مين بعت."),
                              ("feelings", "عجلة المشاعر", "مش عارف تسمّي إحساسك؟ اختار لونه."),
                              ("relationship-check", "علاقتك صحية؟", "علامات خضرا وحمرا في العلاقة، في دقيقتين."),
                              ("relationship-map", "خريطة العلاقة: اختبار للاتنين", "اختبار توافق للمخطوبين والمتجوزين يطلع لكم نقط القوة والخلافات المتوقعة."),
                              ("myth-fact", "خرافة أم حقيقة؟", "صحّح أفكار شائعة عن النفسية والعلاج في دقيقتين."),
                              ("your-path", "مسارك النهارده", "اختر إحساسك دلوقتي وخد خطوة عملية تناسب يومك."),
                              ("challenges", "تحديات قصيرة", "مهمة صغيرة كل يوم من 3 لـ 7 أيام."),("glossary", "القاموس النفسي", "معاني المصطلحات النفسية وأمثلة من الحياة اليومية."),
                              ("worksheets", "أوراق تمرين مجانية", "تمارين تطبعها وتكتب فيها."),
                              ("roundup", "خلاصة كل شهر", "كل اللي نزل في الشهر في صفحة واحدة.")):
        if os.path.exists(os.path.join(ROOT, slug, "index.html")):
            extra.append(f'<li><a href="/{slug}/"><b>{label}</b><span>{note}</span></a></li>')
    extra_html = (f'<ul class="link-grid">{"".join(extra)}</ul>' if extra else "")
    body = f'''  <section class="page-hero">
    <div class="wrap narrow">
      <p class="kicker-g">أهلاً بيك</p>
      <h1>ابدأ من هنا</h1>
      <p class="lead">الموقع ده مكتبة مجانية بالعربي البسيط عن الحب والتعلّق والقلق والصحة النفسية. مش لازم تقرا كل حاجة. اختار الطريق اللي يناسبك دلوقتي.</p>
    </div>
  </section>
  <section class="section">
    <div class="wrap narrow">
      <ol class="path">
        <li>
          <h2><span class="step">1</span> اعرف نفسك في دقيقتين</h2>
          <p>اختبارات علمية مجانية، النتيجة بتطلع على طول، ومش بتتحفظ في أي مكان. لو مش عارف تبدأ منين، ابدأ باختبار نمط التعلّق.</p>
          <ul class="plain-list">{test_li}</ul>
          <div class="actions"><a class="btn primary" href="/tests/attachment-style/">ابدأ باختبار نمط التعلّق</a></div>
        </li>
        <li>
          <h2><span class="step">2</span> اقرا مقال يفسّر اللي بتحس بيه</h2>
          <p>مقالات قصيرة بالعامية، فيها أمثلة من الحياة وتمرين صغير تعمله بنفسك. مقال جديد كل اتنين وخميس.</p>
          <ul class="cards">
        {art_cards}
          </ul>
          <div class="actions"><a class="btn" href="/articles/">كل المقالات</a></div>
        </li>
        <li>
          <h2><span class="step">3</span> اتفرّج واسمع</h2>
          <p>فيديوهات «جلسة شيزلونج» متقسمة حسب الموضوع. اختار اللي يهمك:</p>
          <div class="vchips">{vid_chips}</div>
        </li>
        <li>
          <h2><span class="step">4</span> روح أعمق</h2>
          <p>لو حابب تكمّل بخطوات عملية، فيه كتاب «ليه بنحب اللي بيوجعنا؟»، وفيه تمارين وخطة 21 يوم. وده اختياري تمامًا، والموقع كله مجاني.</p>
          {extra_html}
          <div class="actions"><a class="btn" href="/book/">عن الكتب</a></div>
        </li>
      </ol>
      <div class="safety-note" role="note">
        <p><b>لو حاسس إنك مش بخير دلوقتي:</b> الموقع ده للتوعية ومش بديل عن متخصص. لو عندك أفكار تأذي بيها نفسك أو حاسس إنك في خطر، كلّم حد فورًا: مصر <a href="tel:16328">16328</a> (الخط الساخن للدعم النفسي) · أمريكا <a href="tel:988">988</a>.</p>
      </div>
      {ba.share_block(SITE + "/start/", "مكتبة مجانية بالعربي عن الحب والتعلق والصحة النفسية — د. ميلاد ميخائيل", "شارك الموقع")}
    </div>
  </section>'''
    ld = {"@context": "https://schema.org", "@type": "WebPage", "name": "ابدأ من هنا", "url": f"{SITE}/start/",
          "inLanguage": "ar", "author": {"@id": f"{SITE}/#person"},
          "description": "دليل لكل المحتوى المجاني على موقع د. ميلاد ميخائيل: اختبارات ومقالات وفيديوهات."}
    write("start", page("start", "ابدأ من هنا", "دليل لكل المحتوى المجاني: اختبارات نفسية، مقالات بالعامية، وفيديوهات عن الحب والتعلق والقلق.", body, ld))


# ------------------------------------------------------------------ books
CHAPTERS = [
    ("الفصل الأول", "ليه بنكرر نفس الغلطة؟", "ليه بنتشد لنفس النوع من العلاقات تاني وتالت."),
    ("الفصل التاني", "أنماط التعلق الأربعة", "الآمن والقلقان والمتجنب والخايف المتجنب، وإزاي تعرف نمطك."),
    ("الفصل التالت", "جذورك", "إزاي البيت وأول حب بيرسموا طريقتنا في الحب."),
    ("الفصل الرابع", "العلامات الحمرا", "إزاي تشوف الإشارات بدري قبل ما تتعلّق."),
    ("الفصل الخامس", "ليه صعب أمشي؟", "الحبال اللي بتشدنا للعلاقة المؤذية، ووقفة أمان."),
    ("الفصل السادس", "خطة الشفاء 21 يوم", "مهمة صغيرة كل يوم ترجّعك لنفسك."),
    ("الفصل السابع", "اختيار صح", "الفرق بين الكيميا والتوافق، والهدوء اللي هو أمان مش ملل."),
    ("الخاتمة", "عهد مع نفسي", ""),
]
BATTERY_CHAPTERS = [
    ("الفصل الأول", "ليه بطاريتك فضيت؟", "ليه حياتك ممكن تبقى «تمام» من بره وانت فاضي من جوه."),
    ("الفصل التاني", "ليه الشحن السريع مش بيكفي؟", "الفرق بين الشحن السريع والشاحن الأصلي، وانت بتهرب لفين."),
    ("الفصل التالت", "لما الحياة نفسها تسحب الشحن", "إزاي تشيل الألم والذنب والفقد من غير ما يكسروك."),
    ("الفصل الرابع", "الشاحن الأول: اللي بتدّيه للدنيا", "اللي محدش يقدر يدّيه للدنيا غيرك، والعطاء اللي بيشحنك مش اللي بيفضّيك."),
    ("الفصل الخامس", "الشاحن التاني: اللي بتعيشه وتحبه", "المعنى ساعات بيكون في لحظة بتعيشها أو حد بتحبه."),
    ("الفصل السادس", "الشاحن التالت: موقفك من اللي مش في إيدك", "إزاي تختار موقفك لما الظرف نفسه مش في إيدك."),
    ("الفصل السابع", "إزاي تحمي بطاريتك", "تلات أدوات من فرانكل للأفكار اللي بتسحبك من جوه دماغك."),
    ("الفصل التامن", "خطة الطوارئ: لما البطارية تفضى تاني", "علامات الإنذار بتاعتك، وخطة ترجعلها في أي وقت."),
    ("الخاتمة", "عهد مع نفسي", ""),
]
# «علم الهدوء» (Kindle, Dec 24 2026). Chapter titles as in the book's manuscript.
CALM_BOOK_CHAPTERS = [
    ("الفصل الأول", "عقلك جهاز إنذار بيشتغل زيادة عن اللزوم", "الفرق بين الخطر الحقيقي والإحساس بالخطر."),
    ("الفصل التاني", "الفكرة اللي بتتكرر في دماغك", "إزاي تمسك الفكرة اللي بتلف بيك وفخاخ التفكير، وتلاقي تفسير أعدل."),
    ("الفصل التالت", "المشاعر مش عدوّك", "المشاعر رسايل، وتسميتها بتهدّيها."),
    ("الفصل الرابع", "جسمك بيقول الحاجة اللي عقلك مش بيقولها", "تهدّي جسمك بالزفير الطويل وتفهم إشاراته."),
    ("الفصل الخامس", "الزحمة الخارجية وأثرها على الداخل", "تقلل زحمة الموبايل والمعلومات وتدّي دماغك فرصة يهدى."),
    ("الفصل السادس", "الحدود وقول «لأ» من غير ذنب", "تقول «لأ» بهدوء وتحط حدودك."),
    ("الفصل السابع", "اللطف مع النفس", "تكلم نفسك بلطف بدل القسوة."),
    ("الفصل التامن", "الهدوء كعادة يومية", "روتين صغير للصبح وجوه اليوم وآخره."),
    ("خطة 30 يوم", "خطة 30 يوم للهدوء", "تمرين صغير كل يوم لمدة 4 أسابيع، وجدول تتابع بيه نفسك."),
    ("الخاتمة", "مش مطلوب تكون هادي طول الوقت", ""),
]
# Kindle ASINs from the KDP bookshelf (both live Dec 24 2026).
CALM_BOOK_ASIN = "B0HXLGDNZ4"
CALM_BOOK_EN_ASIN = "B0HXMTLXDY"  # English edition: The Science of Calm
CALM_BOOK_EN = f"https://www.amazon.com/dp/{CALM_BOOK_EN_ASIN}"
# English edition on Apple Books (Apple's "now available" mail, Dec 28 2026).
CALM_BOOK_EN_APPLE = "https://books.apple.com/us/book/the-science-of-calm/id6851871465"
# The Psychology of a Champion on Apple Books (Apple's "now available" mail, Dec 29 2026).
CHAMPION_EN_APPLE = "https://books.apple.com/us/book/the-psychology-of-a-champion/id6853363928"
# Arabic edition «سيكولوجية البطل» (KDP live Dec 27 2026; Amazon link from his own message, Dec 28).
CHAMPION_AR_BUY = "https://www.amazon.com/dp/B0HTKDF3H4"
# Podcast «إيه اللي جوانا؟» (Spotify for Creators "your show is live" mail, Dec 29 2026).
PODCAST_SPOTIFY = "https://open.spotify.com/show/2NK2q3a1UoIcbKcYhavWMB"
CALM_BOOK_BUY = f"https://www.amazon.com/dp/{CALM_BOOK_ASIN}" if CALM_BOOK_ASIN else "https://www.amazon.com/stores/DR.-Millad-Mikhail/author/B0HW6L21FN"
CALM_BOOK_GALLERY = [("ch1-alarm", "إنفوجرافيك من الفصل الأول: الإنذار ولا الخطر؟"),
                     ("ch4-long-exhale", "إنفوجرافيك من الفصل الرابع: تمرين الزفير الطويل في 4 خطوات"),
                     ("ch7-self-compassion", "إنفوجرافيك من الفصل السابع: اللطف مع النفس")]


def chapters_html(chapters):
    return "\n".join(f'<li><span class="ch-n">{esc(n)}</span><b>{esc(t)}</b>{f"<span>{esc(d)}</span>" if d else ""}</li>'
                     for n, t, d in chapters)


FAQ = [
    ("هل الكتاب بديل عن العلاج النفسي؟",
     "لأ. الكتاب للتوعية وفهم النفس، والاختبارات اللي فيه أدوات للتأمل مش مقاييس طبية. لو بتعاني بشكل كبير، كلّم متخصص."),
    ("محتاج جهاز Kindle عشان أقراه؟",
     "لأ. تقدر تقراه على تطبيق Kindle المجاني على الموبايل أو الكمبيوتر. والنسخة الإنجليزي متاحة كمان ككتاب ورقي."),
    ("الشخصيات اللي في الكتاب حقيقية؟",
     "لأ. سارة وأمير وباقي الشخصيات خيالية، ومتجمعة من قصص كتير، عشان محدش يتعرف عليه."),
    ("لازم أشتري الكتاب عشان أستفيد من الموقع؟",
     "خالص. المقالات والاختبارات والفيديوهات على الموقع كلها مجانية. الكتاب لمن يحب يكمّل بتمارين وخطة منظمة."),
]


def book_page():
    ch = chapters_html(CHAPTERS)
    faq = "\n".join(f'<details class="faq"><summary>{esc(q)}</summary><p>{esc(a)}</p></details>' for q, a in FAQ)
    pics = [("love-p09", "بنت قاعدة قدامها تلات شباب ليهم نفس الضل"),
            ("love-p18", "طفلة بتجري ناحية مامتها اللي فاتحة إيديها"),
            ("love-p46", "رسمة من فصل خطة الشفاء")]
    gallery = "\n".join(f'<figure>{ba.pic(n, a, sizes="(max-width: 700px) 100vw, 33vw")}</figure>' for n, a in pics)
    body = f'''  <section class="page-hero">
    <div class="wrap">
      <p class="kicker-g">الكتب</p>
      <h1>كتب د. ميلاد ميخائيل</h1>
      <p class="lead">كتب عملية بالعامية المصرية وبالإنجليزي، فيها قصص ورسومات وتمارين، عن الحب والتعلّق والبحث عن المعنى والهدوء والتوازن النفسي.</p>
      <p class="note-free">جديد: <a href="/year-2026/">حصاد 2026، كل كتبي اللي نزلت السنة دي في صفحة واحدة</a></p>
    </div>
  </section>
  <section class="section">
    <div class="wrap">
      <article class="book-row">
        <picture class="book-cover">
          <source srcset="/assets/love-cover-ar.webp" type="image/webp">
          <img src="/assets/love-cover-ar.jpg" width="480" height="768" alt="غلاف كتاب ليه بنحب اللي بيوجعنا؟">
        </picture>
        <div>
          <h2>ليه بنحب اللي بيوجعنا؟</h2>
          <p class="sub">دليل عملي تفهم بيه نمط تعلقك وتختار شريك حياتك صح</p>
          <p>الكتاب بدأ كمحاضرة للشباب، وبيجاوب على أسئلة زي: «ليه بختار نفس النوع كل مرة؟» و«ليه مش قادر أنساه مع إنه أذاني؟». فيه 7 فصول قصيرة، واختبارات، وتحديات 7 أيام، وخطة شفاء 21 يوم.</p>
          <ul class="ticks">
            <li>بالعامية المصرية، ومعاه نسخة إنجليزي</li>
            <li>رسومات في كل فصل</li>
            <li>صفحات تمارين تقدر تطبعها لنفسك</li>
          </ul>
          <div class="actions">
            <a class="btn primary" href="{ba.BOOK_AR}" target="_blank" rel="noopener">النسخة العربي (Kindle)</a>
            <a class="btn" href="{ba.BOOK_EN}" target="_blank" rel="noopener" lang="en">English edition</a>
            <a class="btn" href="https://www.amazon.com/dp/B0HPSQM1CV" target="_blank" rel="noopener" lang="en">English paperback</a>
          </div>
        </div>
      </article>
      <h3 class="sec-h">جوه الكتاب</h3>
      <ol class="chapters">{ch}</ol>
      <div class="gallery">{gallery}</div>
      <p class="note-free">عايز تجرّب قبل ما تقرر؟ مقالات كتير على الموقع مأخوذة من الكتاب، <a href="/articles/">اقراها مجانًا</a>.</p>
      <h3 class="sec-h">أسئلة شائعة</h3>
      {faq}
      <article class="book-row book-soon" id="battery">
        <picture class="book-cover">
          <source srcset="/assets/battery-cover.webp" type="image/webp">
          <img src="/assets/battery-cover.jpg" width="480" height="720" alt="غلاف كتاب بطاريتي 1%" loading="lazy">
        </picture>
        <div>
          <p class="badge-soon">جديد</p>
          <h2>بطاريتي 1%</h2>
          <p class="sub">إزاي تشحن نفسك من جديد وتلاقي معنى لحياتك</p>
          <p>تمارين وقصص ورسومات، للأيام اللي بتحس فيها إن طاقتك خلصت.</p>
          <div class="actions">
            <a class="btn primary" href="https://www.amazon.com/dp/B0HS9KPSRT" target="_blank" rel="noopener">اشتري الكتاب (Kindle)</a>
            <a class="btn" href="/battery/">اعرف أكتر</a>
          </div>
        </div>
      </article>
      <h3 class="sec-h">جوه الكتاب</h3>
      <ol class="chapters">{chapters_html(BATTERY_CHAPTERS)}</ol>
      <article class="book-row book-soon" id="science-of-calm">
        <picture class="book-cover">
          <source srcset="/assets/science-of-calm-cover.webp" type="image/webp">
          <img src="/assets/science-of-calm-cover.jpg" width="480" height="766" alt="غلاف كتاب علم الهدوء" loading="lazy">
        </picture>
        <div>
          <p class="badge-soon">جديد</p>
          <h2>علم الهدوء</h2>
          <p class="sub">كيف تفهم عقلك، وتنظم مشاعرك، وتستعيد سلامك الداخلي</p>
          <p>كتاب عملي بالعامية المصرية عن القلق والتوتر: إيه اللي بيحصل جوه دماغك وجسمك، وإزاي ترجع لهدوئك خطوة خطوة. كل فصل فيه تمرين وورقة عمل وإنفوجرافيك، وفي الآخر خطة 30 يوم للهدوء. وليه نسخة إنجليزي اسمها <span lang="en" dir="ltr">The Science of Calm</span>.</p>
          <div class="actions">
            <a class="btn primary" href="{CALM_BOOK_BUY}" target="_blank" rel="noopener">النسخة العربي (Kindle)</a>
            <a class="btn" href="{CALM_BOOK_EN}" target="_blank" rel="noopener" lang="en">English edition</a>
            <a class="btn" href="{CALM_BOOK_EN_APPLE}" target="_blank" rel="noopener">الإنجليزي على Apple Books</a>
            <a class="btn" href="/science-of-calm/">اعرف أكتر</a>
          </div>
        </div>
      </article>
      <h3 class="sec-h">جوه الكتاب</h3>
      <ol class="chapters">{chapters_html(CALM_BOOK_CHAPTERS)}</ol>
      <article class="book-row book-soon" id="psychology-of-a-champion">
        <picture class="book-cover">
          <source srcset="/assets/psychology-of-a-champion-cover.webp" type="image/webp">
          <img src="/assets/psychology-of-a-champion-cover.jpg" width="480" height="720" alt="غلاف كتاب The Psychology of a Champion" loading="lazy">
        </picture>
        <div>
          <p class="badge-soon">جديد</p>
          <h2 lang="en">The Psychology of a Champion</h2>
          <p class="sub">7 مهارات يومية للصلابة النفسية والتركيز والمرونة (بالإنجليزي)</p>
          <p>البطل مش اللي عمره ما خسر، البطل اللي فاكر هو بدأ ليه وبيكمّل حتى في الأيام الصعبة. الكتاب بيبني 7 أعمدة، عمود في كل فصل: الهدف، وعقلية النمو، والانضباط، والتركيز، والتحكم في المشاعر، والصلابة النفسية، والقدرة على القيام بعد الوقوع.</p>
          <ul class="ticks">
            <li>تمارين في كل فصل، واختبارات بسيطة تقيس بيها نفسك</li>
            <li>في الآخر خطة 30 يوم تطبّق فيها اللي اتعلمته</li>
            <li>Kindle وكتاب ورقي وApple Books</li>
          </ul>
          <div class="actions">
            <a class="btn primary" href="https://www.amazon.com/dp/B0HXXXDQZW" target="_blank" rel="noopener">اشتري الكتاب (Kindle)</a>
            <a class="btn" href="https://www.amazon.com/dp/B0HXV3LM1D" target="_blank" rel="noopener">النسخة الورقي</a>
            <a class="btn" href="{CHAMPION_EN_APPLE}" target="_blank" rel="noopener">على Apple Books</a>
          </div>
        </div>
      </article>
      <article class="book-row book-soon" id="psychology-of-a-champion-ar">
        <picture class="book-cover">
          <source srcset="/assets/psychology-of-a-champion-ar-cover.webp" type="image/webp">
          <img src="/assets/psychology-of-a-champion-ar-cover.jpg" width="480" height="720" alt="غلاف كتاب سيكولوجية البطل" loading="lazy">
        </picture>
        <div>
          <p class="badge-soon">جديد</p>
          <h2>سيكولوجية البطل</h2>
          <p class="sub">النسخة العربي من The Psychology of a Champion، بالعامية المصرية</p>
          <p>نفس الـ 7 مهارات اليومية للصلابة النفسية والتركيز والمرونة، مكتوبة بالعامية المصرية عشان توصل لكل واحد بيحاول يكمّل في الأيام الصعبة.</p>
          <div class="actions">
            <a class="btn primary" href="{CHAMPION_AR_BUY}" target="_blank" rel="noopener">اشتري الكتاب (Kindle)</a>
          </div>
        </div>
      </article>
      <article class="book-row book-soon" id="calm-mind">
        <picture class="book-cover">
          <source srcset="/assets/calm-mind-cover.webp" type="image/webp">
          <img src="/assets/calm-mind-cover.jpg" width="480" height="627" alt="غلاف كتاب التلوين Calm Mind" loading="lazy">
        </picture>
        <div>
          <p class="badge-soon">جديد</p>
          <h2 lang="en">Calm Mind</h2>
          <p class="sub">كتاب تلوين للكبار (بالإنجليزي) · الكتاب الأول في سلسلة Calm Mind</p>
          <p>60 رسمة بالأبيض والأسود: ورد وحيوانات وماندالا ومناظر هادية. وكل صفحة عليها جملة قصيرة تفكّرك تاخد نفس وتهدى. ينفع لتخفيف التوتر، وقبل النوم، ولوقت بعيد عن الشاشات.</p>
          <ul class="ticks">
            <li>60 صفحة تلوين، كل رسمة على وش واحد عشان اللون ميطبعش على اللي بعدها</li>
            <li>كتاب ورقي، وينفع هدية</li>
          </ul>
          <div class="actions">
            <a class="btn primary" href="https://www.amazon.com/dp/B0HVXD2SD6" target="_blank" rel="noopener">اشتري الكتاب (ورقي)</a>
          </div>
        </div>
      </article>
      <article class="book-row book-soon" id="calm-mind-2">
        <picture class="book-cover">
          <source srcset="/assets/calm-mind-2-cover.webp" type="image/webp">
          <img src="/assets/calm-mind-2-cover.jpg" width="480" height="621" alt="غلاف كتاب التلوين Calm Mind 2: A Peaceful Day" loading="lazy">
        </picture>
        <div>
          <p class="badge-soon">جديد</p>
          <h2 lang="en">Calm Mind 2: A Peaceful Day</h2>
          <p class="sub">كتاب تلوين للكبار (بالإنجليزي) · الكتاب التاني في سلسلة Calm Mind</p>
          <p>يوم كامل هادي في 60 رسمة: من الصبح للضهر للمغرب لحد الليل. وتحت كل رسمة جملة قصيرة تساعدك تبطّأ وتاخد نفس. رسوماته جديدة خالص عن الكتاب الأول، فينفع لوحده أو مع Calm Mind.</p>
          <ul class="ticks">
            <li>60 صفحة تلوين، كل رسمة على وش واحد وضهرها فاضي</li>
            <li>مقاس كبير 8.5 × 11 بوصة، وورق كريمي</li>
            <li>كتاب ورقي، وينفع هدية</li>
          </ul>
          <div class="actions">
            <a class="btn primary" href="https://www.amazon.com/dp/B0HW1MLRRJ" target="_blank" rel="noopener">اشتري الكتاب (ورقي)</a>
          </div>
        </div>
      </article>
      <article class="book-row book-soon" id="planner-2027">
        <picture class="book-cover">
          <source srcset="/assets/planner-2027-cover.webp" type="image/webp">
          <img src="/assets/planner-2027-cover.jpg" width="480" height="720" alt="غلاف أجندة The Balanced Mind Planner 2027" loading="lazy">
        </picture>
        <div>
          <p class="badge-soon">جديد</p>
          <h2 lang="en">The Balanced Mind Planner 2027</h2>
          <p class="sub">أجندة 2027 للتوازن النفسي (بالإنجليزي)</p>
          <p>أجندة أسبوعية وشهرية بتساعدك تنظّم سنتك وانت مهتم بصحتك النفسية: كل يوم تسجّل مزاجك ونومك، وكل أسبوع امتنان وتمرين قصير من العلاج بالمعنى والعلاج المعرفي السلوكي واليقظة الذهنية.</p>
          <ul class="ticks">
            <li>53 أسبوع، من 28 ديسمبر 2026 لـ 2 يناير 2028</li>
            <li>تقويم لكل شهر، ومتابعة للمزاج والعادات، ومراجعة آخر الشهر</li>
            <li>عجلة الحياة، والقيم، والأهداف، وخطة دعم للأيام الصعبة</li>
          </ul>
          <div class="actions">
            <a class="btn primary" href="https://www.amazon.com/dp/B0HVZVMG1M" target="_blank" rel="noopener">اشتري الأجندة (ورقي)</a>
          </div>
        </div>
      </article>
      <article class="book-row" id="podcast">
        <picture class="book-cover">
          <source srcset="/assets/podcast-cover.webp" type="image/webp">
          <img src="/assets/podcast-cover.jpg" width="480" height="480" alt="غلاف بودكاست إيه اللي جوانا؟" loading="lazy">
        </picture>
        <div>
          <p class="badge-soon">جديد</p>
          <h2>بودكاست «إيه اللي جوانا؟»</h2>
          <p class="sub">بودكاست نفسي بالعامية المصرية مع د. ميلاد ميخائيل</p>
          <p>حلقات عن العلاقات والمشاعر والأنماط اللي بنكررها، وإزاي نفهم نفسنا أكتر. أول حلقة: «ليه بنكرر نفس النوع من العلاقات؟».</p>
          <div class="actions">
            <a class="btn primary" href="/podcast/">اسمع الحلقات</a>
            <a class="btn" href="{PODCAST_SPOTIFY}" target="_blank" rel="noopener">على Spotify</a>
          </div>
        </div>
      </article>
      {ba.share_block(SITE + "/book/", "كتب د. ميلاد ميخائيل: ليه بنحب اللي بيوجعنا؟ وبطاريتي 1% وعلم الهدوء وThe Psychology of a Champion وسيكولوجية البطل وCalm Mind وأجندة 2027، وبودكاست إيه اللي جوانا؟", "شارك الصفحة")}
    </div>
  </section>'''
    import books_ld  # all ten books, same list as the profile pages (2026-12-14)
    ld = [{"@context": "https://schema.org", **b} for b in books_ld.books(
              {"@id": f"{SITE}/#person", "@type": "Person", "name": "Dr. Millad Mikhail"})] + [
          {"@context": "https://schema.org", "@type": "FAQPage",
           "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]}]
    write("book", page("book", "الكتب", "كتب د. ميلاد ميخائيل: «ليه بنحب اللي بيوجعنا؟» عن نمط التعلق واختيار شريك الحياة، و«بطاريتي 1%» عن الإرهاق النفسي والمعنى، و«علم الهدوء» عن القلق والتوتر، وThe Psychology of a Champion ونسخته العربي «سيكولوجية البطل» عن الصلابة النفسية، وكتب التلوين Calm Mind، وأجندة 2027 للتوازن النفسي، وبودكاست «إيه اللي جوانا؟».", body, ld))


# ------------------------------------------------------------------ battery
def battery_page():
    body = f'''  <section class="section">
    <div class="wrap">
      <article class="book-row book-soon">
        <picture class="book-cover">
          <source srcset="/assets/battery-cover.webp" type="image/webp">
          <img src="/assets/battery-cover.jpg" width="480" height="720" alt="غلاف كتاب بطاريتي 1% لـ د. ميلاد ميخائيل">
        </picture>
        <div>
          <p class="badge-soon">جديد</p>
          <h1>بطاريتي 1%</h1>
          <p class="sub">إزاي تشحن نفسك من جديد وتلاقي معنى لحياتك</p>
          <p>كتاب جديد بالعامية المصرية، فيه تمارين وقصص ورسومات، للأيام اللي بتحس فيها إن طاقتك خلصت ومش لاقي سبب تكمّل بيه.</p>
          <p>الكتاب قريب من موضوع رسالة الدكتوراه بتاعتي: الإرشاد بالمعنى (العلاج بالمعنى عند فيكتور فرانكل) والمناعة النفسية، بس مكتوب للناس العادية، مش للمتخصصين.</p>
          <p>هتمشي الرحلة مع سارة وأمير، نفس شخصيات «ليه بنحب اللي بيوجعنا؟»، ومعاك أكتر من 15 تمرين، و4 تحديات 7 أيام، و18 رسمة.</p>
          <p><b>متاح دلوقتي على أمازون كيندل.</b> تقدر تقراه على تطبيق Kindle المجاني على الموبايل أو الكمبيوتر.</p>
          <div class="actions">
            <a class="btn primary" href="https://www.amazon.com/dp/B0HS9KPSRT" target="_blank" rel="noopener">اشتري الكتاب على أمازون</a>
            <a class="btn" href="/book/">كل كتبي</a>
          </div>
        </div>
      </article>
      <h2 class="sec-h">جوه الكتاب</h2>
      <ol class="chapters">{chapters_html(BATTERY_CHAPTERS)}</ol>
      <h2 class="sec-h">وكمان جرّب دول</h2>
      <ul class="link-grid">
        <li><a href="/battery-check/"><b>بطاريتك النفسية كام <span dir="ltr">%</span> النهارده؟</b><span>اختبار سريع في دقيقة + بطاقة نتيجة جاهزة للستوري وواتساب.</span></a></li>
        <li><a href="/game/"><b>لعبة «بطاريتي <span dir="ltr">1%</span>»</b><span>عيش يوم كامل وشوف إيه اللي بيشحنك وإيه اللي بيسحب منك.</span></a></li>
        <li><a href="/tests/wellbeing-who5/"><b>مؤشر الرفاهية النفسية (WHO-5)</b><span>طاقتك ومزاجك عاملين إيه آخر أسبوعين؟</span></a></li>
        <li><a href="/videos/#immunity"><b>فيديوهات المناعة النفسية</b><span>إزاي تقف تاني بعد الضغوط.</span></a></li>
        <li><a href="/articles/"><b>المقالات</b><span>مقال جديد كل اتنين وخميس.</span></a></li>
      </ul>
      {ba.share_block(SITE + "/battery/", "بطاريتي 1% — كتاب جديد لـ د. ميلاد ميخائيل", "شارك الصفحة")}
    </div>
  </section>'''
    ld = {"@context": "https://schema.org", "@type": "Book", "name": "بطاريتي 1%",
          "alternateName": "My Battery Is at 1%", "inLanguage": "ar", "url": f"{SITE}/battery/",
          "sameAs": ["https://www.amazon.com/dp/B0HS9KPSRT"], "datePublished": "2026-11-20", "bookFormat": "https://schema.org/EBook",
          "author": {"@id": f"{SITE}/#person", "@type": "Person", "name": "Dr. Millad Mikhail"},
          "image": f"{SITE}/assets/battery-cover.jpg", "description": "إزاي تشحن نفسك من جديد وتلاقي معنى لحياتك."}
    write("battery", page("battery", "بطاريتي 1%", "«بطاريتي 1%»: كتاب جديد لـ د. ميلاد ميخائيل عن إزاي تشحن نفسك من جديد وتلاقي معنى لحياتك. متاح على أمازون كيندل.", body, ld))


# ------------------------------------------------------------------ science of calm («علم الهدوء»)
def calm_book_page():
    gallery = "\n".join(
        f'<figure><picture><source srcset="/assets/science-of-calm-{n}.webp" type="image/webp">'
        f'<img src="/assets/science-of-calm-{n}.jpg" width="600" height="849" alt="{esc(a)}" loading="lazy" decoding="async" '
        f'style="aspect-ratio:auto;object-fit:contain"></picture></figure>' for n, a in CALM_BOOK_GALLERY)
    body = f'''  <section class="section">
    <div class="wrap">
      <article class="book-row book-soon">
        <picture class="book-cover">
          <source srcset="/assets/science-of-calm-cover.webp" type="image/webp">
          <img src="/assets/science-of-calm-cover.jpg" width="480" height="766" alt="غلاف كتاب علم الهدوء لـ د. ميلاد ميخائيل">
        </picture>
        <div>
          <p class="badge-soon">جديد</p>
          <h1>علم الهدوء</h1>
          <p class="sub">كيف تفهم عقلك، وتنظم مشاعرك، وتستعيد سلامك الداخلي</p>
          <p>لو بتصحى شايل همّ حاجة مش عارف اسمها، أو دماغك مش بيبطّل تفكير، الكتاب ده معمول ليك. كتاب عملي بالعامية المصرية، بيشرح ببساطة إيه اللي بيحصل جوه دماغك وجسمك وقت القلق والتوتر، وإزاي ترجع لهدوئك خطوة خطوة.</p>
          <p>كل فصل فيه شرح بسيط، ومواقف من الحياة، وتمرين، وورقة عمل، وإنفوجرافيك يلخّص الفكرة. وفي الآخر «خطة 30 يوم للهدوء» بجدول متابعة.</p>
          <p><b>متاح دلوقتي على أمازون كيندل.</b> تقدر تقراه على تطبيق Kindle المجاني على الموبايل أو الكمبيوتر. وفيه كمان نسخة إنجليزي اسمها <span lang="en" dir="ltr">The Science of Calm</span>.</p>
          <div class="actions">
            <a class="btn primary" href="{CALM_BOOK_BUY}" target="_blank" rel="noopener">اشتري الكتاب على أمازون</a>
            <a class="btn" href="{CALM_BOOK_EN}" target="_blank" rel="noopener" lang="en">English edition</a>
            <a class="btn" href="{CALM_BOOK_EN_APPLE}" target="_blank" rel="noopener">الإنجليزي على Apple Books</a>
            <a class="btn" href="/book/">كل كتبي</a>
          </div>
        </div>
      </article>
      <h2 class="sec-h">جوه الكتاب</h2>
      <ol class="chapters">{chapters_html(CALM_BOOK_CHAPTERS)}</ol>
      <h2 class="sec-h">من إنفوجرافيك الكتاب</h2>
      <div class="gallery">{gallery}</div>
      <h2 class="sec-h">وكمان جرّب دول</h2>
      <ul class="link-grid">
        <li><a href="/calm/"><b>دقايق هدوء</b><span>موسيقى هادية وكتابة لنفسك وانت بتسمع.</span></a></li>
        <li><a href="/tests/anxiety-gad7/"><b>مقياس القلق (GAD-7)</b><span>قلقك عامل إيه آخر أسبوعين؟</span></a></li>
        <li><a href="/life-tools/overthinking-path/"><b>مسار التفكير الزائد</b><span>تمرين تفاعلي للأفكار اللي بتلف في دماغك.</span></a></li>
        <li><a href="/life-tools/before-i-say-yes/"><b>قبل ما أقول «أيوه»</b><span>تمرين يساعدك تحط حدودك.</span></a></li>
        <li><a href="/articles/"><b>المقالات</b><span>مقال جديد كل اتنين وخميس.</span></a></li>
      </ul>
      <div class="safety-note" role="note">
        <p><b>الكتاب للتوعية ومش بديل عن متخصص.</b> لو القلق مأثّر على نومك أو شغلك أو علاقاتك بشكل كبير، كلّم متخصص. ولو عندك أفكار تأذي بيها نفسك، كلّم حد فورًا: مصر <a href="tel:16328">16328</a> · أمريكا <a href="tel:988">988</a>.</p>
      </div>
      {ba.share_block(SITE + "/science-of-calm/", "علم الهدوء — كتاب جديد لـ د. ميلاد ميخائيل", "شارك الصفحة")}
    </div>
  </section>'''
    ld = {"@context": "https://schema.org", "@type": "Book", "@id": f"{SITE}/book/#science-of-calm", "name": "علم الهدوء",
          "alternateName": "The Science of Calm", "inLanguage": "ar", "url": f"{SITE}/science-of-calm/",
          "datePublished": "2026-12-24", "bookFormat": "https://schema.org/EBook",
          "author": {"@id": f"{SITE}/#person", "@type": "Person", "name": "Dr. Millad Mikhail"},
          "image": f"{SITE}/assets/science-of-calm-cover.jpg",
          "description": "كيف تفهم عقلك، وتنظم مشاعرك، وتستعيد سلامك الداخلي.",
          "workTranslation": {"@id": f"{SITE}/book/#science-of-calm-en"}}
    if CALM_BOOK_ASIN:
        ld["sameAs"] = [f"https://www.amazon.com/dp/{CALM_BOOK_ASIN}"]
    write("science-of-calm", page("science-of-calm", "علم الهدوء",
                                  "«علم الهدوء»: كتاب جديد لـ د. ميلاد ميخائيل بالعامية المصرية عن القلق والتوتر، وإزاي تفهم عقلك وتنظم مشاعرك وترجع لهدوئك خطوة خطوة، مع خطة 30 يوم. متاح على أمازون كيندل.",
                                  body, ld, og=f"{SITE}/assets/og/science-of-calm.jpg"))


# ------------------------------------------------------------------ questions
def questions_page():
    data = load("content/questions.json", {"sections": [], "items": []})
    secs, items = data["sections"], data["items"]

    def qa(it):
        paras = "".join(f"<p>{esc(x)}</p>" for x in it["a"])
        link = (f'<p class="qa-link">اقرا كمان: <a href="{it["link"][0]}">{esc(it["link"][1])}</a></p>' if it.get("link") else "")
        when = (f'<p class="qa-when{" qa-urgent" if it.get("safety") else ""}"><b>امتى تكلّم متخصص؟</b> {esc(it["when"])}</p>' if it.get("when") else "")
        return f'<details class="faq qa" id="{it["id"]}"><summary>{esc(it["q"])}</summary><div class="qa-body">{paras}{when}{link}</div></details>'

    chips = "\n".join(f'<a href="#sec-{c["slug"]}">{esc(c["name"])}{' (<bdi dir="ltr">18+</bdi>)' if c.get("adult") else ""} <span>{sum(1 for i in items if i["section"] == c["slug"])}</span></a>' for c in secs)
    blocks = ""
    for c in secs:
        qs = "\n".join(qa(i) for i in items if i["section"] == c["slug"])
        if c.get("adult"):
            inner = f'''<details class="adult-gate"><summary>القسم ده للكبار فوق 18 سنة. دوس هنا عشان تفتحه</summary>
          <p class="vnote">{esc(c.get("note", ""))}</p>
          {qs}
        </details>'''
        else:
            inner = qs
        blocks += f'''
      <section class="vcat" id="sec-{c["slug"]}" aria-labelledby="h-{c["slug"]}">
        <h2 id="h-{c["slug"]}">{esc(c["name"])}{' <span class="vcount" dir="ltr">18+</span>' if c.get("adult") else ""}</h2>
        {inner}
      </section>'''
    body = f'''  <section class="page-hero">
    <div class="wrap narrow">
      <p class="kicker-g">من غير كسوف</p>
      <h1>أسئلة محرجة… وإجابات علمية</h1>
      <p class="lead">أسئلة ناس كتير بتتكسف تسألها قدام حد، عن المشاعر والعلاقات والجنس. الإجابات مبسّطة ومبنية على العلم، ومن غير حكم على حد.</p>
      <p class="privacy">🔒 محدش بيعرف انت فتحت أنهي سؤال. الصفحة مش بتسجل أي حاجة.</p>
    </div>
  </section>
  <section class="section">
    <div class="wrap narrow">
      <nav class="vchips" aria-label="أقسام الأسئلة">{chips}</nav>
      {blocks}
      <div class="note-box ask-cta"><h2>سؤالك مش موجود؟</h2><p>ابعته من غير اسمك، وممكن نجاوبه هنا في الأسابيع الجاية.</p><div class="actions"><a class="btn primary" href="/ask/">اسأل من غير اسمك</a></div></div>
      <div class="safety-note" role="note">
        <p><b>تنبيه:</b> الإجابات دي للتوعية، ومش تشخيص ولا بديل عن دكتور أو معالج. لو عندك أفكار تأذي بيها نفسك أو حاسس إنك في خطر، كلّم حد فورًا: مصر <a href="tel:16328">16328</a> · أمريكا <a href="tel:988">988</a>.</p>
      </div>
      {ba.share_block(SITE + "/questions/", "أسئلة محرجة وإجابات علمية بالمصري — د. ميلاد ميخائيل", "شارك الصفحة")}
    </div>
  </section>'''
    ld = {"@context": "https://schema.org", "@type": "FAQPage", "inLanguage": "ar", "url": f"{SITE}/questions/",
          "author": {"@id": f"{SITE}/#person"},
          "mainEntity": [{"@type": "Question", "name": i["q"],
                          "acceptedAnswer": {"@type": "Answer", "text": " ".join(i["a"]) + (" " + i["when"] if i.get("when") else "")}}
                         for i in items]}
    write("questions", page("questions", "أسئلة محرجة وإجابات علمية",
                            "أسئلة ناس كتير بتتكسف تسألها عن المشاعر والعلاقات والجنس، وإجاباتها العلمية بالعامية المصرية من غير حكم.", body, ld))


# ------------------------------------------------------------------ challenges
def challenges_page():
    chs = load("content/challenges.json", [])
    cards = ""
    for c in chs:
        tasks = "\n".join(f'<li><label><input type="checkbox" data-key="{c["id"]}-{n}"> <span><b>يوم {n}:</b> {esc(t)}</span></label></li>'
                          for n, t in enumerate(c["tasks"], 1))
        journey = c["id"] == "seven-day-journey"
        extra = '''<div class="journey-progress" role="group" aria-label="تقدمك في الرحلة">
          <div class="journey-track"><span data-journey-bar></span></div>
          <p class="journey-badge" data-journey-badge hidden>شارة «خطوة لنفسي»: أنهيت الرحلة!</p>
        </div>
        <p class="journey-private">تقدمك بيتحفظ على جهازك فقط. مفيش حساب، ومفيش إجابات شخصية بتتبعت للموقع.</p>
        <div data-journey-share-wrap hidden>
          <button type="button" class="sh" data-journey-share>صمّم بطاقة إنجازك وشاركها</button>
          <p data-journey-share-hint role="status" aria-live="polite">الصورة بتتجهز على جهازك فقط؛ مفيش بيانات بتتبعت للموقع.</p>
        </div>
        <button type="button" class="sh journey-reset" data-journey-reset>ابدأ الرحلة من جديد</button>''' if journey else ""
        cards += f'''
      <article class="challenge{" featured-journey" if journey else ""}" id="{c["id"]}">
        <h2>{esc(c["title"])}</h2>
        <p class="ch-why">{esc(c["why"])}</p>
        <ol class="ch-tasks">{tasks}</ol>
        <p class="ch-progress" aria-live="polite" data-for="{c["id"]}" data-total="{len(c["tasks"])}"></p>{extra}
      </article>'''
    body = f'''  <section class="page-hero">
    <div class="wrap narrow">
      <p class="kicker-g">خطوة صغيرة كل يوم</p>
      <h1>تحديات قصيرة</h1>
      <p class="lead">تحديات من 3 لـ 7 أيام، مهمة صغيرة كل يوم مش بتاخد أكتر من 10 دقايق. علّم ✓ على اليوم اللي خلّصته، والموقع هيفتكره على جهازك انت بس.</p>
    </div>
  </section>
  <section class="section">
    <div class="wrap narrow">
      {cards}
      <p class="fine" data-ch-storage-hint role="status" aria-live="polite"></p>
      <div class="safety-note" role="note"><p>التحديات دي للتجربة وتحسين المزاج، ومش علاج. لو حاسس إنك مش بخير لفترة طويلة، كلّم متخصص. مصر <a href="tel:16328">16328</a> · أمريكا <a href="tel:988">988</a>.</p></div>
      {ba.share_block(SITE + "/challenges/", "تحديات نفسية قصيرة: 7 أيام من غير جلد للذات، نوم منتظم، امتنان… — د. ميلاد ميخائيل", "اتحدّى صاحبك")}
    </div>
  </section>'''
    ld = {"@context": "https://schema.org", "@type": "WebPage", "name": "تحديات قصيرة", "url": f"{SITE}/challenges/",
          "inLanguage": "ar", "author": {"@id": f"{SITE}/#person"}}
    html = page("challenges", "تحديات قصيرة", "تحديات نفسية قصيرة من 3 لـ 7 أيام: من غير جلد للذات، امتنان، نوم منتظم، «لأ» صغيرة، وسوشيال ميديا أقل.", body, ld)
    html = html.replace('<script src="/assets/share.js" defer></script>', '<script src="/assets/challenges.js" defer></script>\n<script src="/assets/share.js" defer></script>')
    write("challenges", html)


# ------------------------------------------------------------------ feelings wheel
def feelings_page():
    data = load("content/feelings.json", {"families": []})
    fams = data["families"]
    wheel = "\n".join(f'<button type="button" class="fw-fam hue-{f["hue"]}" style="--i:{n}" data-fam="{f["id"]}" aria-pressed="false">'
                      f'<span class="fw-emo" aria-hidden="true">{f["emoji"]}</span><span>{esc(f["name"])}</span></button>'
                      for n, f in enumerate(fams))
    groups = ""
    for f in fams:
        cards = ""
        for it in f["items"]:
            sos = ('<p class="fw-sos">لو عندك أفكار تأذي بيها نفسك أو حاسس إنك في خطر، كلّم حد فورًا: مصر <a href="tel:16328">16328</a>'
                   ' أو الطوارئ <a href="tel:122">122</a> · أمريكا <a href="tel:988">988</a> أو <a href="tel:911">911</a>.</p>') if it.get("safety") else ""
            cards += f'''
          <article class="fw-card hue-{f["hue"]}" id="f-{it["id"]}" data-fam="{f["id"]}" data-name="{esc(it["name"])}" tabindex="-1">
            <p class="fw-kicker"><span aria-hidden="true">{f["emoji"]}</span> {esc(f["name"])}</p>
            <h2 class="fw-title">حاسس إني {esc(it["name"])}</h2>
            <dl>
              <dt>يعني إيه؟</dt><dd>{esc(it["means"])}</dd>
              <dt>بيبان في جسمك إزاي؟</dt><dd>{esc(it["body"])}</dd>
              <dt>الإحساس ده بيقولك إيه؟</dt><dd>{esc(it["says"])}</dd>
              <dt>جرّب دلوقتي</dt><dd class="fw-try">{esc(it["try"])}</dd>
            </dl>{sos}
          </article>'''
        groups += f'''
        <section class="fw-group" data-fam="{f["id"]}" aria-labelledby="g-{f["id"]}">
          <h2 id="g-{f["id"]}"><span aria-hidden="true">{f["emoji"]}</span> {esc(f["name"])}</h2>{cards}
        </section>'''
    body = f'''  <section class="page-hero">
    <div class="wrap narrow">
      <p class="kicker-g">سمّيه… يهدى</p>
      <h1>عجلة المشاعر</h1>
      <p class="lead">ساعات بنقول «أنا مش كويس» وبس. لما تعرف تسمّي إحساسك بالظبط، بتفهم نفسك أكتر وبتعرف تتصرف. اختار أقرب لون لإحساسك دلوقتي.</p>
      <p class="privacy">🔒 مفيش حاجة بتتسجل أو بتتبعت لحد.</p>
    </div>
  </section>
  <section class="section">
    <div class="wrap narrow">
      <div class="fw" id="fw">
        <div class="fw-pick" hidden>
          <p class="fw-step" id="fw-q1"><span class="step">1</span> حاسس بإيه دلوقتي؟</p>
          <div class="fw-wheel" role="group" aria-labelledby="fw-q1">
            {wheel}
            <span class="fw-hub" aria-hidden="true">إحساسك<br>إيه؟</span>
          </div>
          <div class="fw-sub" hidden>
            <p class="fw-step" id="fw-q2"><span class="step">2</span> أقرب كلمة لإحساسك؟</p>
            <div class="fw-chips" role="group" aria-labelledby="fw-q2"></div>
          </div>
        </div>
        <div class="fw-groups">{groups}
        </div>
        <div class="fw-after" hidden>
          <div class="actions">
            <button type="button" class="btn fw-again">اختار إحساس تاني</button>
            <a class="btn primary fw-wa" href="#" target="_blank" rel="noopener">ابعته لحد بتثق فيه</a>
          </div>
        </div>
      </div>
      <div class="note-box">
        <h2>ليه تسمية الإحساس بتفرق؟</h2>
        <p>دراسة مشهورة من جامعة UCLA (ليبرمان وزملاؤه، 2007) لقت إن لما الناس بيسمّوا إحساسهم بكلمة، نشاط اللوزة الدماغية (جرس الإنذار في المخ) بيقل. وأبحاث «دقة المشاعر» بتقول إن اللي بيعرف يفرّق بين «زعلان» و«مخذول» و«وحيد» بيعرف يتعامل مع مشاعره أحسن.</p>
        <p>المشاعر مش حلوة ووحشة، كلها رسايل. الفكرة إنك تسمع الرسالة، مش إنك تكتمها أو تمشي وراها من غير تفكير.</p>
      </div>
      <div class="safety-note" role="note"><p>العجلة دي للتوعية وفهم النفس، ومش تشخيص. لو إحساس صعب مكمّل معاك أكتر من أسبوعين أو مأثر على حياتك، كلّم متخصص. ولو حاسس إنك في خطر: مصر <a href="tel:16328">16328</a> · أمريكا <a href="tel:988">988</a>.</p></div>
      {ba.share_block(SITE + "/feelings/", "عجلة المشاعر: مش عارف تسمّي إحساسك؟ اختار لونه — د. ميلاد ميخائيل", "شارك العجلة")}
    </div>
  </section>'''
    ld = {"@context": "https://schema.org", "@type": "WebPage", "name": "عجلة المشاعر", "url": f"{SITE}/feelings/",
          "inLanguage": "ar", "author": {"@id": f"{SITE}/#person"},
          "description": "أداة تفاعلية بالعامية المصرية تساعدك تسمّي إحساسك بالظبط وتعرف رسالته وتعمل خطوة صغيرة."}
    html = page("feelings", "عجلة المشاعر: سمّي إحساسك", "مش عارف تسمّي إحساسك؟ عجلة المشاعر بالمصري: اختار اللون، وبعدين الكلمة، واعرف الإحساس ده بيقولك إيه وتعمل إيه دلوقتي.", body, ld)
    html = html.replace('<script src="/assets/share.js" defer></script>', '<script src="/assets/feelings.js" defer></script>\n<script src="/assets/share.js" defer></script>')
    write("feelings", html)


# ------------------------------------------------------------------ relationship check
def relationship_check_page():
    data = load("content/relationship-check.json", {"items": []})
    qs = ""
    for n, it in enumerate(data["items"], 1):
        opts = "".join(f'<label class="opt"><input type="radio" name="{it["id"]}" value="{v}" required><span>{lab}</span></label>'
                       for v, lab in (("2", "أيوه"), ("1", "ساعات"), ("0", "لأ")))
        qs += f'''<fieldset class="q" data-type="{it["type"]}" data-text="{esc(it["t"])}">
          <legend><span class="qn">{n}</span> {esc(it["t"])}</legend>
          <div class="opts opts-3">{opts}</div>
        </fieldset>'''
    body = f'''  <a class="quick-exit" href="https://www.google.com/" rel="noreferrer">✕ اخرج بسرعة</a>
  <section class="page-hero">
    <div class="wrap narrow">
      <p class="kicker-g">في دقيقتين</p>
      <h1>علاقتك صحية؟</h1>
      <p class="lead">{len(data["items"])} جملة عن علاقتك (خطوبة، جواز، أو ارتباط). جاوب بصراحة عن آخر كام شهر، وهتشوف العلامات الخضرا اللي عندك، والعلامات اللي محتاجة تقف عندها.</p>
      <p class="privacy">🔒 الإجابات مش بتتبعت لأي حد ومش بتتحفظ. وزرار «اخرج بسرعة» بيقفل الصفحة فورًا لو حد دخل عليك.</p>
    </div>
  </section>
  <section class="section">
    <div class="wrap narrow">
      <form id="rc" class="quiz" novalidate>
        {qs}
        <p class="quiz-error" hidden>فاضل جمل ماجاوبتهاش، اتعلّمت باللون الأحمر.</p>
        <button type="submit" class="btn primary big">شوف النتيجة</button>
      </form>
      <noscript><p>الصفحة دي محتاجة JavaScript عشان تحسب النتيجة.</p></noscript>
      <div id="rc-result" class="result" hidden tabindex="-1" aria-live="polite"></div>
      <div class="note-box">
        <h2>يعني إيه علاقة صحية؟</h2>
        <p>مفيش علاقة مثالية، وكل الناس بتختلف وبتتخانق. الفرق إن العلاقة الصحية فيها احترام وأمان وكلام مفتوح، والاختلاف فيها مش بيتحول لخوف أو تحكم أو إهانة. القايمة دي مبنية على علامات الإنذار اللي بتنشرها جهات زي loveisrespect ومراكز السيطرة على الأمراض الأمريكية (CDC) ومنظمة الصحة العالمية، وهي للتوعية ومش مقياس تشخيصي.</p>
        <p>لو مرتبط أو مخطوب وعايز تختبر التوافق بينكم سوا، <a href="/relationship-map/">جرّب خريطة العلاقة: اختبار التوافق للاتنين</a>.</p>
      </div>
      {ba.share_block(SITE + "/relationship-check/", "علاقتك صحية؟ علامات خضرا وحمرا في دقيقتين — د. ميلاد ميخائيل", "شارك الصفحة")}
    </div>
  </section>'''
    ld = {"@context": "https://schema.org", "@type": "WebPage", "name": "علاقتك صحية؟", "url": f"{SITE}/relationship-check/",
          "inLanguage": "ar", "author": {"@id": f"{SITE}/#person"},
          "description": "قايمة توعية بالعامية المصرية عن علامات العلاقة الصحية وعلامات الإنذار."}
    html = page("relationship-check", "علاقتك صحية؟ علامات خضرا وحمرا", "علاقتك صحية ولا لأ؟ جمل بسيطة بالمصري تعرف منها العلامات الخضرا والحمرا في علاقتك، من غير ما حاجة تتسجل.", body, ld)
    html = html.replace('<script src="/assets/share.js" defer></script>', '<script src="/assets/relcheck.js" defer></script>\n<script src="/assets/share.js" defer></script>')
    write("relationship-check", html)


# ------------------------------------------------------------------ worksheets
def worksheets_page():
    """Library of printable worksheets. PDFs are made by tools/build_worksheets.py."""
    data = load("content/worksheets.json", {"categories": [], "items": []})
    man = load("worksheets/manifest.json", {})
    items = [w for w in data["items"] if w["slug"] in man and os.path.exists(os.path.join(ROOT, "worksheets", w["slug"] + ".pdf"))]
    if not items:
        return
    items.sort(key=lambda w: w.get("added", ""), reverse=True)
    pages_ar = {1: "صفحة واحدة", 2: "صفحتين"}

    def card(w):
        m = man[w["slug"]]
        pdf = f'/worksheets/{w["slug"]}.pdf'
        rel = (f'<p class="ws-rel">مرتبط بـ: <a href="{w["related"][0]}">{esc(w["related"][1])}</a></p>' if w.get("related") else "")
        return f'''<li class="ws-card" id="{w["slug"]}">
          <a class="ws-thumb" href="{pdf}" tabindex="-1" aria-hidden="true"><img src="/worksheets/{w["slug"]}.webp" width="{m["w"]}" height="{m["h"]}" alt="" loading="lazy" decoding="async"></a>
          <div class="ws-body">
            <h3>{esc(w["title"])}</h3>
            <p>{esc(w["desc"])}</p>
            <p class="ws-meta">PDF · {pages_ar.get(m["pages"], str(m["pages"]) + " صفحات")} · <bdi dir="ltr">{m["kb"]} KB</bdi></p>
            {rel}
            <div class="ws-actions"><a class="btn primary" href="{pdf}" download>حمّل واطبع</a><a class="btn" href="{pdf}" target="_blank" rel="noopener">افتحه<span class="sr-only"> ({esc(w["title"])})</span></a></div>
          </div>
        </li>'''

    cats = [c for c in data["categories"] if any(w["category"] == c["slug"] for w in items)]
    chips = "\n".join(f'<a href="#sec-{c["slug"]}">{esc(c["name"])} <span>{sum(1 for w in items if w["category"] == c["slug"])}</span></a>' for c in cats)
    blocks = ""
    for c in cats:
        cards = "\n".join(card(w) for w in items if w["category"] == c["slug"])
        blocks += f'''
      <section class="vcat" id="sec-{c["slug"]}" aria-labelledby="h-{c["slug"]}">
        <h2 id="h-{c["slug"]}">{esc(c["name"])}</h2>
        <ul class="ws-cards">{cards}</ul>
      </section>'''
    body = f'''  <section class="page-hero">
    <div class="wrap narrow">
      <p class="kicker-g">اطبع واكتب بإيدك</p>
      <h1>مكتبة أوراق التمرين</h1>
      <p class="lead">تمارين نفسية مجانية تطبعها وتكتب فيها، عن الحب والعلاقات والمشاعر والعناية بالنفس. كل ورقة صفحتين، بالعامية، ومن غير تسجيل ولا إيميل.</p>
      <p class="privacy">✍️ الكتابة بالإيد بتخليك تبطّأ وتفكر. اطبعها، أو افتحها على التابلت واكتب عليها.</p>
      <div class="actions" style="margin-top:16px">
        <a class="btn primary" href="/worksheets/interactive/">جديد: املأ أوراق العمل أونلاين واطبعها PDF</a>
      </div>
    </div>
  </section>
  <section class="section">
    <div class="wrap">
      <div class="note-box" style="margin-bottom:22px">
        <h2>أوراق العمل التفاعلية الجديدة (املأ أونلاين أو احفظ PDF)</h2>
        <p>تقدر تملى 4 أوراق عمل تفاعلية مباشرة على جهازك بخصوصية كاملة وتطبعها أو تحفظها PDF (بإجاباتك أو نسخة فارغة): <strong>تفكيك الأفكار المزعجة (CBT)</strong>، <strong>خريطة الحدود الشخصية</strong>، <strong>خطة نوبة القلق (5-4-3-2-1)</strong>، و<strong>متابع الطاقة والمزاج الأسبوعي</strong>.</p>
        <div class="actions">
          <a class="btn primary" href="/worksheets/interactive/">افتح أوراق العمل التفاعلية</a>
          <a class="btn" href="/battery-check/">اقيس بطاريتك النفسية كام %؟</a>
        </div>
      </div>
      <nav class="vchips" aria-label="أقسام الأوراق">{chips}</nav>
      {blocks}
      <div class="safety-note" role="note">
        <p><b>تنبيه:</b> الأوراق دي للتأمل وفهم النفس، ومش تشخيص ولا بديل عن العلاج. لو حاسس بضيق جامد أو خايف على نفسك، كلّم حد فورًا: مصر <a href="tel:16328">16328</a> · أمريكا <a href="tel:988">988</a>.</p>
      </div>
      {ba.share_block(SITE + "/worksheets/", "أوراق تمرين نفسية مجانية تطبعها وتكتب فيها — د. ميلاد ميخائيل", "شارك المكتبة")}
    </div>
  </section>'''
    ld = {"@context": "https://schema.org", "@type": "CollectionPage", "name": "مكتبة أوراق التمرين", "url": f"{SITE}/worksheets/",
          "inLanguage": "ar", "author": {"@id": f"{SITE}/#person"},
          "hasPart": [{"@type": "DigitalDocument", "name": w["title"], "description": w["desc"], "encodingFormat": "application/pdf",
                       "url": f'{SITE}/worksheets/{w["slug"]}.pdf', "inLanguage": "ar", "isAccessibleForFree": True,
                       "author": {"@id": f"{SITE}/#person"}, "dateCreated": w.get("added")} for w in items]}
    write("worksheets", page("worksheets", "مكتبة أوراق التمرين (PDF مجاني)",
                             "أوراق تمرين نفسية مجانية بالعامية تطبعها وتكتب فيها: حدودك في الحب، القلق لما محدش يرد، يوميات المشاعر، خطة اليوم الصعب، وأكتر.",
                             body, ld))


# ------------------------------------------------------------------ battery-check (shareable result cards)
def battery_check_page():
    """Quick 8-question psychological battery check + HD Story/Square PNG card studio."""
    body = '''  <section class="bc-stage">
    <div id="bc-app" class="bc-app">
      <div class="bc-panel">
        <section id="bc-screen-intro" class="bc-screen active" aria-labelledby="bc-intro-title">
          <div class="bc-intro-grid">
            <div>
              <p class="bc-eyebrow">أداة تفاعلية مستوحاة من كتاب «بطاريتي 1%»</p>
              <h1 id="bc-intro-title">بطاريتك النفسية كام % النهارده؟</h1>
              <p class="bc-sub">في أقل من دقيقة، اكتشف مستوى طاقتك الحقيقي دلوقتي، وإيه أكتر جانب بيسحب منك الشحن — وخذ بطاقة أنيقة جاهزة للمشاركة على ستوري إنستجرام أو واتساب.</p>
              <div class="bc-features">
                <div class="bc-feat"><strong>8 أسئلة سريعة</strong><span>بالعامية المريحة وبدون مصطلحات طبية معقّدة.</span></div>
                <div class="bc-feat"><strong>تحليل 4 جوانب</strong><span>الجسم والنوم، الذهن، المشاعر، والعلاقات.</span></div>
                <div class="bc-feat"><strong>كارت جاهز للمشاركة</strong><span>تحميل فوري بجودة عالية مقاس ستوري أو بوست.</span></div>
              </div>
              <div class="bc-cta-row">
                <button id="bc-btn-start" type="button" class="bc-btn bc-btn-primary">اقيس بطاريتي دلوقتي ←</button>
                <button id="bc-btn-demo" type="button" class="bc-btn bc-btn-secondary">معاينة سريعة لكارت النتيجة</button>
              </div>
              <p class="bc-privacy"><span aria-hidden="true">🔒</span><span>خصوصية كاملة 100%: إجاباتك بتتحسب على جهازك فقط ولا يتم حفظها أو إرسالها لأي سيرفر.</span></p>
            </div>
            <div class="bc-hero-visual" aria-hidden="true">
              <div style="font-size:12px;color:#e5b963;font-weight:700">نموذج بطاقة النتيجة</div>
              <div class="bc-battery-graphic"><div class="bc-battery-fill" id="bc-hero-fill"></div></div>
              <div class="bc-hero-pct" id="bc-hero-pct">34%</div>
              <div class="bc-hero-label" id="bc-hero-label">بطاريتي منخفضة… محتاج أفصل</div>
              <div class="bc-hero-caption">تقدر تختار شكل الكارت (ستوري أو مربع) ولونه وتحمّله بضغطة واحدة.</div>
              <div style="font-size:11.5px;color:#8ba0b8">drmilladmikhail.com</div>
            </div>
          </div>
        </section>

        <section id="bc-screen-quiz" class="bc-screen" aria-labelledby="bc-question">
          <div class="bc-quiz-top">
            <div class="bc-quiz-meta">
              <span id="bc-dim-tag" class="bc-dim-tag">الجسم والنوم</span>
              <span id="bc-step-counter" class="bc-step-counter">سؤال 1 من 8</span>
            </div>
            <button id="bc-btn-exit" type="button" class="bc-btn bc-btn-secondary" style="padding:7px 14px;font-size:12.5px">البداية</button>
          </div>
          <div id="bc-progress-track" class="bc-progress-track" role="progressbar" aria-valuemin="1" aria-valuemax="8" aria-valuenow="1">
            <div id="bc-progress-bar" class="bc-progress-bar"></div>
          </div>
          <h2 id="bc-question" class="bc-question"></h2>
          <div id="bc-options" class="bc-options" role="radiogroup" aria-labelledby="bc-question"></div>
          <div class="bc-quiz-nav">
            <button id="bc-btn-prev" type="button" class="bc-btn bc-btn-secondary">→ السؤال السابق</button>
            <button id="bc-btn-next" type="button" class="bc-btn bc-btn-primary" disabled>السؤال التالي ←</button>
          </div>
        </section>

        <section id="bc-screen-result" class="bc-screen" aria-labelledby="bc-res-title">
          <div class="bc-result-grid">
            <div>
              <p class="bc-eyebrow">نتيجتك دلوقتي</p>
              <div class="bc-res-head">
                <div id="bc-res-pct" class="bc-pct-big">34%</div>
                <div>
                  <h2 id="bc-res-title" class="bc-res-title"></h2>
                  <div id="bc-res-badge" class="bc-res-badge"></div>
                </div>
              </div>
              <p id="bc-res-summary" class="bc-res-summary"></p>
              <div class="bc-breakdown">
                <h3>تفاصيل الشحن في 4 جوانب</h3>
                <div id="bc-breakdown-bars"></div>
              </div>
              <div class="bc-tip">
                <strong id="bc-tip-title"></strong>
                <p id="bc-tip-body"></p>
              </div>
              <div id="bc-crisis-box" class="bc-crisis" role="note">
                <strong>ملاحظة مهمّة لسلامتك:</strong> لو حاسس إن الإرهاق واصل لمرحلة صعبة جدًا أو بتراودك أفكار بأذى النفس، إنت مش مضطر تشيل ده لوحدك. تواصل فورًا مع خط الدعم النفسي <strong>16328</strong> (مصر) أو <strong>988</strong> (أمريكا) أو صفحة <a href="/help-now/">المساعدة العاجلة</a>.
              </div>
              <div class="bc-callout">
                <div><strong>حابب تفهم أعمق ليه طاقتك بتخلص وإزاي تشحنها؟</strong></div>
                <div style="color:#c7d0dd">الأداة دي للتوعية والوعي الذاتي ومش بديل عن التقييم الطبي، وتقدر تكمل رحلتك من هنا:</div>
                <div class="bc-callout-links">
                  <a href="/battery/">كتاب «بطاريتي 1%»</a>
                  <span style="opacity:.4">•</span>
                  <a href="/worksheets/interactive/#mood">متابع الطاقة الأسبوعي PDF</a>
                  <span style="opacity:.4">•</span>
                  <a href="/discover-feelings/">اكتشف مشاعرك</a>
                  <span style="opacity:.4">•</span>
                  <a href="/tests/">باقي الاختبارات</a>
                </div>
              </div>
              <div style="margin-top:16px">
                <button id="bc-btn-retake" type="button" class="bc-btn bc-btn-secondary">إعادة الاختبار</button>
              </div>
            </div>

            <aside class="bc-studio" aria-label="تخصيص وتحميل بطاقة النتيجة">
              <div class="bc-studio-head">
                <h2>بطاقة نتيجتك جاهزة للمشاركة</h2>
                <span style="font-size:12px;color:#e5b963;font-weight:700">HD PNG</span>
              </div>
              <p class="bc-studio-sub">خصّص الشكل واللون وحمّل الصورة فورًا للستوري أو واتساب.</p>
              <div class="bc-ctrl">
                <span class="bc-ctrl-label">مقاس البطاقة</span>
                <div class="bc-seg" role="group" aria-label="اختيار مقاس البطاقة">
                  <button type="button" class="bc-seg-btn active" data-bc-format="story">ستوري (9:16)</button>
                  <button type="button" class="bc-seg-btn" data-bc-format="square">بوست مربع (1:1)</button>
                </div>
              </div>
              <div class="bc-ctrl">
                <span class="bc-ctrl-label">لون البطاقة</span>
                <div class="bc-seg three" role="group" aria-label="اختيار لون البطاقة">
                  <button type="button" class="bc-seg-btn active" data-bc-theme="navy">كحلي وذهبي</button>
                  <button type="button" class="bc-seg-btn" data-bc-theme="emerald">زمردي هادي</button>
                  <button type="button" class="bc-seg-btn" data-bc-theme="cream">كريمي دافئ</button>
                </div>
              </div>
              <div class="bc-ctrl">
                <label class="bc-ctrl-label" for="bc-name-input">اسمك على الكارت (اختياري)</label>
                <input id="bc-name-input" class="bc-input" type="text" maxlength="24" placeholder="مثال: سارة أو أحمد (سيبه فاضي لو تحب)">
                <label class="bc-toggle">
                  <span>إظهار تفاصيل الجوانب الأربعة على الكارت</span>
                  <input id="bc-toggle-details" type="checkbox" checked>
                </label>
              </div>
              <div class="bc-canvas-stage">
                <canvas id="bc-share-canvas" width="1080" height="1920" aria-label="معاينة بطاقة نتيجتك"></canvas>
              </div>
              <div class="bc-share-actions">
                <button id="bc-btn-download" type="button" class="bc-btn bc-btn-gold">تحميل الصورة بجودة عالية (PNG)</button>
                <div class="bc-share-row2">
                  <button id="bc-btn-share" type="button" class="bc-btn bc-btn-primary">مشاركة فورية</button>
                  <button id="bc-btn-copy" type="button" class="bc-btn bc-btn-secondary">نسخ نص واتساب</button>
                </div>
              </div>
              <div id="bc-toast" class="bc-toast" role="status" aria-live="polite"></div>
            </aside>
          </div>
        </section>
      </div>
      <p class="bc-disclaimer">هذا المقياس أداة توعوية سريعة للوعي بالذات ولا يُعد تشخيصًا طبيًا أو نفسيًا.</p>
    </div>
  </section>'''
    ld = {"@context": "https://schema.org", "@type": "WebApplication",
          "name": "بطاريتك النفسية كام % النهارده؟",
          "url": f"{SITE}/battery-check/",
          "inLanguage": "ar",
          "applicationCategory": "HealthApplication",
          "operatingSystem": "All",
          "offers": {"@type": "Offer", "price": "0", "priceCurrency": "EGP"},
          "author": {"@id": f"{SITE}/#person"},
          "description": "اختبار سريع من 8 أسئلة لقياس مستوى طاقتك النفسية عبر 4 جوانب مع توليد بطاقة نتيجة جاهزة للمشاركة على ستوري إنستجرام وواتساب."}
    html = page("battery-check", "بطاريتك النفسية كام % النهارده؟ (اختبار + كارت للستوري)",
                "اختبار سريع في دقيقة واحدة لقياس طاقتك النفسية الآن واستلام بطاقة نتيجة جاهزة للمشاركة على ستوري إنستجرام وواتساب — د. ميلاد ميخائيل.",
                body, ld)
    html = html.replace("</head>", '<link rel="stylesheet" href="/assets/battery-check.css">\n</head>', 1)
    html = html.replace('<script src="/assets/share.js" defer></script>',
                        '<script src="/assets/battery-check.js" defer></script>\n<script src="/assets/share.js" defer></script>', 1)
    write("battery-check", html)


# ------------------------------------------------------------------ interactive fillable worksheets
def worksheets_interactive_page():
    """Interactive fillable & A4 printable PDF worksheets studio at /worksheets/interactive/."""
    body = '''  <section class="wsi-stage">
    <div id="wsi-app" class="wsi-app">
      <div class="wsi-hero">
        <a class="wsi-backlink" href="/worksheets/">→ العودة لمكتبة أوراق التمرين PDF</a>
        <p class="wsi-eyebrow">أدوات عملية مجانية للأفراد والمعالجين وطلبة علم النفس</p>
        <h1>أوراق العمل والتمارين التفاعلية (املأ واطبع PDF)</h1>
        <p class="wsi-sub">اختار الورقة المناسبة ليك، املأها مباشرة هنا بخصوصية تامة (كل كتاباتك بتتحفظ على جهازك فقط)، أو اطبعها واحفظها كملف <strong>PDF</strong> جاهز للاستخدام الشخصي أو في الجلسات.</p>
      </div>

      <nav class="wsi-tabs" aria-label="اختيار ورقة العمل التفاعلية">
        <button type="button" class="wsi-tab active" data-wsi-tab="cbt">
          <span class="wsi-tab-tag">العلاج المعرفي CBT</span>
          <strong>ورقة تفكيك الأفكار المزعجة</strong>
          <span>تحويل الفكرة القاسية لفكرة أهدى وأكثر واقعية في 5 خطوات.</span>
        </button>
        <button type="button" class="wsi-tab" data-wsi-tab="boundaries">
          <span class="wsi-tab-tag">العلاقات والحدود</span>
          <strong>خريطة الحدود الشخصية</strong>
          <span>إيه اللي بيستنزفك، وإزاي تقول «لأ» بلطف ومن غير ذنب.</span>
        </button>
        <button type="button" class="wsi-tab" data-wsi-tab="panic">
          <span class="wsi-tab-tag">القلق والتهدئة</span>
          <strong>خطة التعامل مع نوبة القلق</strong>
          <span>خريطة أمان سريعة + تمرين التأريض 5-4-3-2-1 وقت الضغط.</span>
        </button>
        <button type="button" class="wsi-tab" data-wsi-tab="mood">
          <span class="wsi-tab-tag">بطاريتي 1%</span>
          <strong>متابع الطاقة والمزاج الأسبوعي</strong>
          <span>تتبّع يومي لمدة 7 أيام لاكتشاف مصادر الشحن والاستنزاف.</span>
        </button>
      </nav>

      <div class="wsi-toolbar">
        <span class="wsi-save-status" id="wsi-save-status">🔒 محفوظ تلقائيًا على جهازك فقط</span>
        <div class="wsi-toolbar-actions">
          <button id="wsi-print-filled" type="button" class="wsi-btn wsi-btn-gold">🖨️ طباعة / حفظ PDF (بإجاباتي)</button>
          <button id="wsi-print-blank" type="button" class="wsi-btn wsi-btn-primary">📄 طباعة نسخة فارغة PDF</button>
          <button id="wsi-clear" type="button" class="wsi-btn wsi-btn-secondary">مسح الورقة الحالية</button>
        </div>
      </div>

      <div id="wsi-paper" class="wsi-paper">
        <article id="wsi-panel-cbt" class="wsi-panel active" aria-labelledby="wsi-title-cbt">
          <div class="wsi-paper-header">
            <div>
              <div class="wsi-kicker">ورقة عمل • العلاج المعرفي السلوكي (CBT)</div>
              <h2 id="wsi-title-cbt" class="wsi-paper-title">ورقة تفكيك الأفكار المزعجة</h2>
              <p class="wsi-paper-desc">لما دماغك تشتغل بسيناريوهات سلبية أو لوم قاسي، الورقة دي بتساعدك تفصل بين «الحدث الحقيقي» و«التفسير اللي مخك بناه».</p>
            </div>
            <div class="wsi-stamp"><strong>د. ميلاد ميخائيل</strong><span>drmilladmikhail.com</span></div>
          </div>
          <div class="wsi-meta-strip">
            <div><label class="wsi-label" for="wsi-cbt-date">التاريخ / اليوم</label><input id="wsi-cbt-date" data-wsi-field="cbt-date" class="wsi-input" type="text" placeholder="مثال: الثلاثاء — المساء"></div>
            <div><label class="wsi-label" for="wsi-cbt-mood">المشاعر اللي ظهرت وقتها</label><input id="wsi-cbt-mood" data-wsi-field="cbt-mood" class="wsi-input" type="text" placeholder="مثال: قلق، إحباط، إحساس بالذنب"></div>
          </div>
          <div class="wsi-step">
            <label class="wsi-label" for="wsi-cbt-sit"><span class="wsi-badge">1</span>الموقف بالظبط (زي ما الكاميرا كانت هتصوّره)</label>
            <p class="wsi-hint">اكتب اللي حصل كحقائق بدون تفسيرات (مين قال إيه؟ فين؟ إمتى؟).</p>
            <textarea id="wsi-cbt-sit" data-wsi-field="cbt-sit" class="wsi-textarea" placeholder="مثال: بعتّ رسالة لصاحبي ومردّش عليّ بقاله 6 ساعات رغم إنه شافها..."></textarea>
          </div>
          <div class="wsi-step">
            <label class="wsi-label" for="wsi-cbt-thought"><span class="wsi-badge">2</span>الفكرة التلقائية اللي جت في دماغي فورًا</label>
            <p class="wsi-hint">إيه أكتر جملة مخيفة أو جارحة دماغك قالتها لك في اللحظة دي؟</p>
            <textarea id="wsi-cbt-thought" data-wsi-field="cbt-thought" class="wsi-textarea" placeholder="مثال: أكيد زعلان مني أو أنا تقيل عليه والناس بتزهق مني..."></textarea>
            <div class="wsi-range">
              <span style="font-size:13px;color:#45556c;font-weight:600">مصدّق الفكرة دي بنسبة:</span>
              <input id="wsi-cbt-before" data-wsi-field="cbt-before" type="range" min="0" max="100" value="80">
              <span id="wsi-cbt-before-val" class="wsi-range-val">80%</span>
            </div>
          </div>
          <div class="wsi-two-col">
            <div class="wsi-step">
              <label class="wsi-label" for="wsi-cbt-for"><span class="wsi-badge">3</span>أدلة واقعية بتأيّد الفكرة</label>
              <p class="wsi-hint">حقائق فعلية مش تخمينات.</p>
              <textarea id="wsi-cbt-for" data-wsi-field="cbt-for" class="wsi-textarea" placeholder="إيه اللي شوفته أو سمعته فعلًا؟"></textarea>
            </div>
            <div class="wsi-step">
              <label class="wsi-label" for="wsi-cbt-against"><span class="wsi-badge">4</span>أدلة ضد الفكرة أو احتمالات تانية</label>
              <p class="wsi-hint">لو صديق عزيز مر بنفس الموقف، هتقوله إيه؟</p>
              <textarea id="wsi-cbt-against" data-wsi-field="cbt-against" class="wsi-textarea" placeholder="مثال: قبل كده اتأخر في الرد لأنه كان مضغوط في الشغل، ومفيش أي خلاف بيننا..."></textarea>
            </div>
          </div>
          <div class="wsi-step tint-mint">
            <label class="wsi-label" for="wsi-cbt-bal"><span class="wsi-badge">5</span>الفكرة البديلة الأهدى والأكثر واقعية</label>
            <p class="wsi-hint">مش لازم تكون إيجابية بشكل مبالغ فيه — المهم تكون عادلة ومنطقية.</p>
            <textarea id="wsi-cbt-bal" data-wsi-field="cbt-bal" class="wsi-textarea" placeholder="مثال: عدم الرد دلوقتي مش معناه إنه زعلان مني؛ وارد جدًا يكون مشغول، ولو قلقت هسأله بهدوء بكرة."></textarea>
            <div class="wsi-range">
              <span style="font-size:13px;color:#15594f;font-weight:600">شدة الضيق بعد التمرين:</span>
              <input id="wsi-cbt-after" data-wsi-field="cbt-after" type="range" min="0" max="100" value="35">
              <span id="wsi-cbt-after-val" class="wsi-range-val">35%</span>
            </div>
          </div>
          <div class="wsi-note"><strong>تذكير مهم:</strong> الأفكار مجرد «فرضيات» بيقترحها العقل لحمايتك، مش حقائق نهائية. تكرار التمرين ده 3 مرات في الأسبوع بيدرّب مخك تلقائيًا على الهدوء.</div>
        </article>

        <article id="wsi-panel-boundaries" class="wsi-panel" aria-labelledby="wsi-title-bnd">
          <div class="wsi-paper-header">
            <div>
              <div class="wsi-kicker">ورقة عمل • العلاقات الصحية — مستوحاة من «ليه بنحب اللي بيوجعنا؟»</div>
              <h2 id="wsi-title-bnd" class="wsi-paper-title">خريطة الحدود الشخصية</h2>
              <p class="wsi-paper-desc">الحدود مش سور بتبنيه عشان تبعد الناس؛ الحدود هي «دليل الاستخدام» اللي بيعرّف اللي حواليك إزاي يقربوا منك باحترام ومن غير استنزاف.</p>
            </div>
            <div class="wsi-stamp"><strong>د. ميلاد ميخائيل</strong><span>drmilladmikhail.com</span></div>
          </div>
          <div class="wsi-two-col">
            <div class="wsi-step">
              <label class="wsi-label" for="wsi-bnd-drain"><span class="wsi-badge">1</span>تصرفات بتسحب طاقتي أو بتوجعني</label>
              <p class="wsi-hint">إيه المواقف اللي بعد ما بتحصل بتحس بضيق أو ندم إنك سكتّ؟</p>
              <textarea id="wsi-bnd-drain" data-wsi-field="bnd-drain" class="wsi-textarea" placeholder="مثال: مكالمات الشغل بعد 9 بالليل، أو تعليقات نقد على حياتي الخاصة..."></textarea>
            </div>
            <div class="wsi-step">
              <label class="wsi-label" for="wsi-bnd-need"><span class="wsi-badge">2</span>اللي أنا محتاجه بدل ده</label>
              <p class="wsi-hint">إيه الشكل الصحي والمريح ليك في العلاقة أو الموقف ده؟</p>
              <textarea id="wsi-bnd-need" data-wsi-field="bnd-need" class="wsi-textarea" placeholder="مثال: محتاج وقت راحة مقفول آخر اليوم، وإن النصيحة تتقال لما أطلبها..."></textarea>
            </div>
          </div>
          <div class="wsi-step">
            <label class="wsi-label" for="wsi-bnd-script"><span class="wsi-badge">3</span>جملة واضحة وهادئة أستخدمها وقت الموقف</label>
            <p class="wsi-hint">اضغط على أي صياغة جاهزة تحت عشان تضيفها أو عدّلها بطريقتك:</p>
            <div class="wsi-chips">
              <button type="button" class="wsi-chip" data-wsi-insert="wsi-bnd-script" data-wsi-text="أنا مقدّر كلامك، بس مش مرتاح نتكلم في الموضوع ده دلوقتي.">رفض موضوع حساس</button>
              <button type="button" class="wsi-chip" data-wsi-insert="wsi-bnd-script" data-wsi-text="نفسي أساعدك، بس وقتي وطاقتي الأسبوع ده مش سامحين — نقدر نشوف حل تاني.">الاعتذار عن طلب</button>
              <button type="button" class="wsi-chip" data-wsi-insert="wsi-bnd-script" data-wsi-text="يهمني علاقتنا تفضل حلوة، عشان كده بوضّحلك إن الطريقة دي بتضايقني.">توضيح حد بهدوء</button>
              <button type="button" class="wsi-chip" data-wsi-insert="wsi-bnd-script" data-wsi-text="محتاج أفكر شوية قبل ما أرد عليك، هرجعلك بكرة.">طلب مهلة للتفكير</button>
            </div>
            <textarea id="wsi-bnd-script" data-wsi-field="bnd-script" class="wsi-textarea" placeholder="اكتب الجملة اللي تقدر تقولها بهدوء بدون تبرير طويل وبدون هجوم..."></textarea>
          </div>
          <div class="wsi-two-col">
            <div class="wsi-step">
              <label class="wsi-label" for="wsi-bnd-guilt"><span class="wsi-badge">4</span>إيه الفكرة اللي بتخلّيني أحس بالذنب؟</label>
              <textarea id="wsi-bnd-guilt" data-wsi-field="bnd-guilt" class="wsi-textarea" placeholder="مثال: خايف يزعل مني أو يفتكر إني أناني..."></textarea>
            </div>
            <div class="wsi-step tint-mint">
              <label class="wsi-label" for="wsi-bnd-action"><span class="wsi-badge">5</span>حد واحد صغير هطبّقه الأسبوع ده</label>
              <textarea id="wsi-bnd-action" data-wsi-field="bnd-action" class="wsi-textarea" placeholder="ابدأ بموقف واحد بسيط وآمن تتدرّب فيه..."></textarea>
            </div>
          </div>
          <div class="wsi-note"><strong>قاعدة ذهبية:</strong> الشعور بعدم الارتياح أول مرة تحط فيها حد طبيعي جدًا ومش معناه إنك غلطان؛ ده بس لأنك بتتعلّم مهارة جديدة.</div>
        </article>

        <article id="wsi-panel-panic" class="wsi-panel" aria-labelledby="wsi-title-pan">
          <div class="wsi-paper-header">
            <div>
              <div class="wsi-kicker">ورقة عمل • إدارة القلق والتهدئة الفورية</div>
              <h2 id="wsi-title-pan" class="wsi-paper-title">خطة الطوارئ لنوبة القلق أو الهلع</h2>
              <p class="wsi-paper-desc">املى الورقة دي وإنت هادي، واحتفظ بها مطبوعة أو على موبايلك — وقت القلق الدماغ بتحتاج خطوات جاهزة وبسيطة بدون تفكير.</p>
            </div>
            <div class="wsi-stamp"><strong>د. ميلاد ميخائيل</strong><span>drmilladmikhail.com</span></div>
          </div>
          <div class="wsi-two-col">
            <div class="wsi-step">
              <label class="wsi-label" for="wsi-pan-signs"><span class="wsi-badge">1</span>إشارات الإنذار المبكر عندي</label>
              <p class="wsi-hint">جسمك بيعمل إيه أول ما القلق يبدأ يعلى؟</p>
              <textarea id="wsi-pan-signs" data-wsi-field="pan-signs" class="wsi-textarea" placeholder="مثال: دقات قلب سريعة، نفس قصير، شد في الكتاف، دوخة خفيفة..."></textarea>
            </div>
            <div class="wsi-step">
              <label class="wsi-label" for="wsi-pan-mantra"><span class="wsi-badge">2</span>جمل طمأنة أقرأها لنفسي فورًا</label>
              <p class="wsi-hint">حقيقة بتهدّي جهازك العصبي وقت الموجة.</p>
              <textarea id="wsi-pan-mantra" data-wsi-field="pan-mantra" class="wsi-textarea" placeholder="مثال: ده قلق ومش خطر حقيقي — الموجة بتعلى وبتنزل لوحدها خلال دقايق وأنا في أمان الآن."></textarea>
            </div>
          </div>
          <div class="wsi-step">
            <div class="wsi-label"><span class="wsi-badge">3</span>تمرين التأريض السريع (5 - 4 - 3 - 2 - 1)</div>
            <p class="wsi-hint">ابدأ بـ 3 أنفاس عميقة (شهيق 4 ثواني — زفير 6 ثواني)، وبعدها رجّع وعيك للحاضر:</p>
            <div class="wsi-ground-row"><div class="wsi-ground-label">5 حاجات شايفها حواليك</div><input data-wsi-field="pan-g5" class="wsi-input" type="text" placeholder="مثال: الشباك، الكرسي، لون الحائط..."></div>
            <div class="wsi-ground-row"><div class="wsi-ground-label">4 حاجات لامسها جسمك</div><input data-wsi-field="pan-g4" class="wsi-input" type="text" placeholder="مثال: رجلي على الأرض، قماش هدومي، الكوباية..."></div>
            <div class="wsi-ground-row"><div class="wsi-ground-label">3 أصوات سامعها دلوقتي</div><input data-wsi-field="pan-g3" class="wsi-input" type="text" placeholder="مثال: صوت التكييف، الشارع بره، نفَسي..."></div>
            <div class="wsi-ground-row"><div class="wsi-ground-label">حاجتين شاممهم</div><input data-wsi-field="pan-g2" class="wsi-input" type="text" placeholder="مثال: قهوة، هواء، عطر خفيف..."></div>
            <div class="wsi-ground-row"><div class="wsi-ground-label">حاجة واحدة مريحة أعملها</div><input data-wsi-field="pan-g1" class="wsi-input" type="text" placeholder="مثال: أشرب مية ساقعة، أغسل وشي، أتمشى دقيقتين..."></div>
          </div>
          <div class="wsi-step tint-rose">
            <label class="wsi-label" for="wsi-pan-sup"><span class="wsi-badge">4</span>شبكة الأمان والدعم</label>
            <div class="wsi-two-col">
              <input id="wsi-pan-sup" data-wsi-field="pan-sup" class="wsi-input" type="text" placeholder="شخص آمن أقدر أكلمه: الاسم / الرقم">
              <input data-wsi-field="pan-place" class="wsi-input" type="text" placeholder="مكان أو نشاط بيهدّيني بسرعة">
            </div>
            <div style="margin-top:10px;font-size:12.5px;color:#7c3329"><strong>أرقام الطوارئ والدعم العاجل:</strong> خط الدعم النفسي في مصر <strong>16328</strong> • خط الأزمات في أمريكا <strong>988</strong> • أو التوجه لأقرب طوارئ.</div>
          </div>
        </article>

        <article id="wsi-panel-mood" class="wsi-panel" aria-labelledby="wsi-title-mood">
          <div class="wsi-paper-header">
            <div>
              <div class="wsi-kicker">ورقة عمل • مستوحاة من كتاب «بطاريتي 1%»</div>
              <h2 id="wsi-title-mood" class="wsi-paper-title">متابع الطاقة والمزاج الأسبوعي (7 أيام)</h2>
              <p class="wsi-paper-desc">في دقيقتين كل ليلة، سجّل شحن بطاريتك وإيه اللي سحب منها وإيه اللي شحنها — بعد أسبوع واحد هتكتشف النمط الحقيقي لطاقتك بوضوح.</p>
            </div>
            <div class="wsi-stamp"><strong>د. ميلاد ميخائيل</strong><span>drmilladmikhail.com</span></div>
          </div>
          <div class="wsi-meta-strip">
            <div><label class="wsi-label" for="wsi-mood-week">أسبوع يبدأ من تاريخ</label><input id="wsi-mood-week" data-wsi-field="mood-week" class="wsi-input" type="text" placeholder="مثال: السبت 20 ديسمبر"></div>
            <div><label class="wsi-label" for="wsi-mood-goal">نية هادئة للأسبوع ده</label><input id="wsi-mood-goal" data-wsi-field="mood-goal" class="wsi-input" type="text" placeholder="مثال: أنام قبل 12 وأقلل الشاشات بالليل"></div>
          </div>
          <div class="wsi-table-wrap">
            <table class="wsi-table">
              <thead>
                <tr>
                  <th>اليوم</th>
                  <th style="width:96px">البطارية %</th>
                  <th>الشعور الغالب</th>
                  <th>إيه اللي سحب طاقتي؟</th>
                  <th>إيه اللي شحنّي؟</th>
                </tr>
              </thead>
              <tbody id="wsi-mood-tbody"></tbody>
            </table>
          </div>
          <div class="wsi-step tint-mint">
            <label class="wsi-label" for="wsi-mood-rev">ملخص آخر الأسبوع: لاحظت إيه؟</label>
            <p class="wsi-hint">إيه الحاجة اللي اتكررت إنها بتسحب طاقتك؟ وإيه العادة البسيطة اللي فرقت معاك وعايز تكررها؟</p>
            <textarea id="wsi-mood-rev" data-wsi-field="mood-rev" class="wsi-textarea" placeholder="اكتب ملاحظتك في نهاية اليوم السابع..."></textarea>
          </div>
        </article>

        <div class="wsi-paper-footer">
          <span>هذه الورقة أداة توعوية ومساعدة ذاتية ولا تغني عن التقييم أو العلاج المتخصص عند الحاجة.</span>
          <span style="direction:ltr">drmilladmikhail.com/worksheets/interactive</span>
        </div>
      </div>
    </div>
  </section>'''
    ld = {"@context": "https://schema.org", "@type": "CollectionPage",
          "name": "أوراق العمل والتمارين النفسية التفاعلية (PDF)",
          "url": f"{SITE}/worksheets/interactive/",
          "inLanguage": "ar",
          "author": {"@id": f"{SITE}/#person"},
          "description": "أوراق عمل نفسية عربية قابلة للملء أونلاين بخصوصية تامة أو الطباعة وحفظها كـ PDF: تفكيك الأفكار CBT، خريطة الحدود الصحية، خطة نوبة القلق، ومتابع الطاقة الأسبوعي."}
    html = page("worksheets/interactive", "أوراق العمل والتمارين النفسية التفاعلية (PDF)",
                "املأ أوراق العمل النفسية أونلاين بخصوصية كاملة أو اطبعها واحفظها PDF: تفكيك الأفكار CBT، خريطة الحدود الشخصية، خطة نوبة القلق، ومتابع الطاقة الأسبوعي — د. ميلاد ميخائيل.",
                body, ld)
    html = html.replace("</head>", '<link rel="stylesheet" href="/assets/worksheets-interactive.css">\n</head>', 1)
    html = html.replace('<script src="/assets/share.js" defer></script>',
                        '<script src="/assets/worksheets-interactive.js" defer></script>\n<script src="/assets/share.js" defer></script>', 1)
    write("worksheets/interactive", html)


# ------------------------------------------------------------------ ask anonymously
def ask_page():
    """«اسأل من غير اسمك». Built only when content/ask.json has a form_url (a Google Form he owns)."""
    cfg = load("content/ask.json", {})
    url = cfg.get("form_url", "").strip()
    if not url.startswith("https://"):
        return False
    wa = "".join(ch for ch in cfg.get("whatsapp", "") if ch.isdigit())
    sessions = ""
    if wa:
        from urllib.parse import quote
        msg = quote("أهلًا د. ميلاد، أنا جاي من الموقع وعايز أحجز جلسة نفسية أونلاين. أنا مقيم في: ")
        sessions = f'''<div class="note-box sessions-box">
        <h2>عايز جلسة مع د. ميلاد؟</h2>
        <p>متاح جلسات نفسية أونلاين لأهلنا في مصر والوطن العربي، لو محتاج حد يسمعك ويتابع معاك بشكل شخصي. ابعت رسالة على واتساب ونتفق على التفاصيل.</p>
        <div class="actions"><a class="btn primary" href="https://wa.me/{wa}?text={msg}" target="_blank" rel="noopener">كلّمني على واتساب</a></div>
      </div>'''
    body = f'''  <section class="page-hero">
    <div class="wrap narrow">
      <p class="kicker-g">من غير كسوف ومن غير اسم</p>
      <h1>اسأل من غير اسمك</h1>
      <p class="lead">فيه سؤال محرج مش قادر تسأله لحد؟ ابعته هنا. مش هنطلب اسمك ولا إيميلك ولا رقمك، ومحدش هيعرف مين بعت.</p>
    </div>
  </section>
  <section class="section">
    <div class="wrap narrow">
      <ol class="ask-steps">
        <li><b>اكتب سؤالك</b><span>زي ما بتقوله لنفسك، بالعامية. ماتكتبش اسمك أو أي حاجة تعرّف بيك.</span></li>
        <li><b>اختار إذا كنت موافق ننشره</b><span>لو وافقت، ممكن نجاوبه في صفحة «أسئلة محرجة» من غير أي بيانات عنك.</span></li>
        <li><b>عايز رد ليك انت؟ (اختياري)</b><span>اكتب إيميلك في آخر خانة في الفورم. لو سيبتها فاضية، سؤالك يفضل من غير أي بيانات عنك خالص.</span></li>
        <li><b>تابع صفحة الأسئلة</b><span>بنضيف إجابات جديدة كل أسبوع، مبنية على العلم ومن غير حكم.</span></li>
      </ol>
      <div class="actions"><a class="btn primary big" href="{esc(url)}" target="_blank" rel="noopener">اكتب سؤالك دلوقتي</a>
        <a class="btn" href="/questions/">شوف الأسئلة اللي اتجاوبت</a></div>
      <p class="privacy">🔒 الفورم على Google Forms. مش بيطلب تسجيل دخول، واسمك مش بيوصلنا. الإيميل بيوصل بس لو انت كتبته بنفسك.</p>
      <div class="note-box">
        <h2>الرد الشخصي بيبقى إزاي؟</h2>
        <p>لو كتبت إيميلك، بنحاول نبعتلك رد قصير بإيميل. الرد ده توعوي وعام، ومش استشارة ولا تشخيص، وممكن ياخد وقت.</p>
      </div>
      {sessions}
      <div class="safety-note" role="note"><p><b>الصندوق ده مش للطوارئ</b>، والرد ممكن ياخد أسابيع، ومش كل سؤال هيتنشر. ولا هو بديل عن استشارة شخصية. لو حاسس إنك في خطر أو بتفكر تأذي نفسك، كلّم حد دلوقتي: مصر <a href="tel:16328">16328</a> أو <a href="tel:122">122</a> · أمريكا <a href="tel:988">988</a> أو <a href="tel:911">911</a>.</p></div>
      {ba.share_block(SITE + "/ask/", "اسأل د. ميلاد من غير اسمك: سؤالك المحرج ليه إجابة علمية", "شارك الصفحة")}
    </div>
  </section>'''
    ld = {"@context": "https://schema.org", "@type": "WebPage", "name": "اسأل من غير اسمك", "url": f"{SITE}/ask/",
          "inLanguage": "ar", "author": {"@id": f"{SITE}/#person"}}
    write("ask", page("ask", "اسأل من غير اسمك", "ابعت سؤالك المحرج عن المشاعر أو العلاقات أو الجنس من غير اسمك، وممكن نجاوبه علميًا في صفحة «أسئلة محرجة».", body, ld))
    return True



# ------------------------------------------------------------------ porn addiction / CSBD (special page, 2026-11-05)
def csbd_page():
    toc = [("what", "يعني إيه؟"), ("signs", "العلامات"), ("not", "إمتى مش مشكلة؟"), ("why", "ليه بيحصل؟"),
           ("cycle", "الدايرة"), ("steps", "خطوات التعافي"), ("relapse", "لو وقعت"), ("partner", "لشريك الحياة"),
           ("help", "إمتى تكلّم متخصص؟")]
    chips = "".join(f'<a href="#{i}">{t}</a>' for i, t in toc)
    body = f'''  <section class="page-hero">
    <div class="wrap narrow">
      <p class="kicker-g">صفحة خاصة · للكبار <bdi dir="ltr">18+</bdi></p>
      <h1>التعافي من إدمان الإباحية والسلوك الجنسي القهري</h1>
      <p class="lead">لو حاسس إنك مش قادر تتحكم في مشاهدة الإباحية أو في سلوك جنسي معيّن، ونفسك تبطّل ومش عارف، الصفحة دي ليك. كلام علمي، بالمصري، ومن غير حكم عليك.</p>
      <p class="privacy">🔒 الصفحة مش بتسجل أي حاجة عنك، ومحدش يعرف إنك فتحتها.</p>
    </div>
  </section>
  <section class="section">
    <div class="wrap narrow">
      <nav class="vchips" aria-label="محتوى الصفحة">{chips}</nav>
      <div class="post-body csbd">

<p>أول حاجة عايز أقولهالك: <strong>انت مش وحش، ومش ضعيف، ومش لوحدك.</strong> ناس كتير جداً، رجالة وستات، من كل الأعمار والخلفيات، بيعانوا من نفس الحاجة وساكتين من الكسوف. والكسوف ده نفسه، زي ما هتشوف تحت، من أكتر الحاجات اللي بتخلي السلوك يكمّل.</p>

<h2 id="what">يعني إيه «إدمان الإباحية» أو «إدمان الجنس»؟</h2>
<p>الكلمة اللي الناس بتستخدمها هي «إدمان». بس الاسم العلمي في التصنيف الدولي للأمراض بتاع منظمة الصحة العالمية (<bdi dir="ltr">ICD-11</bdi>) هو <strong>«اضطراب السلوك الجنسي القهري»</strong>. التصنيف حاطه مع اضطرابات التحكم في الاندفاع، والعلماء لسه بيتناقشوا هل هو «إدمان» بالمعنى الحرفي ولا لأ.</p>
<p>ببساطة: هو <strong>نمط مستمر من عدم القدرة على التحكم في رغبات ودوافع جنسية قوية ومتكررة</strong>، فالشخص يلاقي نفسه بيكرر سلوك جنسي معيّن (زي مشاهدة الإباحية لساعات) لمدة طويلة، غالباً 6 شهور أو أكتر، والموضوع ده بيسبب له ضيق شديد أو بيأثر بشكل واضح على حياته: شغله أو دراسته أو علاقاته أو صحته.</p>

<h2 id="signs">علامات إن الموضوع بقى مشكلة</h2>
<ul>
<li>السلوك بقى <strong>مركز حياتك</strong>، لدرجة إنك بتهمل نومك أو صحتك أو شغلك أو الناس اللي بتحبهم.</li>
<li>حاولت <strong>كذا مرة</strong> تقلل أو تبطّل، ومقدرتش.</li>
<li>بتكمّل <strong>رغم إنك شايف الضرر</strong>: مشاكل في العلاقة، فلوس، كذب، خوف من الفضيحة.</li>
<li>بتكمّل <strong>حتى لما مبقتش بتستمتع</strong>، وبقى أقرب لحاجة لازم تعملها عشان تهدى.</li>
<li>بتحتاج <strong>وقت أطول أو حاجة أكتر</strong> عشان توصل لنفس الإحساس.</li>
<li>بتحس بعدها بـ<strong>ندم وخجل</strong> كبير، وبتخبي الموضوع عن كل الناس.</li>
</ul>
<p class="test-cta">📝 عايز تقيس نفسك؟ جرّب <a href="/tests/porn-use-bps/">اختبار مشاهدة الإباحية (BPS)</a>: 5 أسئلة علمية، والنتيجة بتطلع على جهازك بس.</p>
<p>لو كذا علامة من دول بتنطبق عليك من شهور، ده مش معناه إنك «مريض» بالضرورة. ده معناه إن الموضوع يستاهل تاخده بجد، وإن فيه طرق حقيقية بتساعد.</p>

<h2 id="not">إمتى ميبقاش ده اضطراب؟</h2>
<ul>
<li><strong>الرغبة الجنسية العالية</strong> لوحدها مش مرض، طول ما انت متحكم فيها ومش بتأذيك.</li>
<li><strong>الممارسة الفردية</strong> لوحدها مش مرض من الناحية الطبية. اللي بيفرق هو فقدان التحكم والضرر.</li>
<li><strong>الإحساس بالذنب بسبب قيمك أو دينك</strong> لوحده مش كفاية عشان نسميه اضطراب، والتصنيف الدولي بيقول كده صراحة. ده إحساس حقيقي ومحترم، بس ليه كلام تاني: الحكم الديني تسأل فيه رجل دين تثق فيه، والمعالج يساعدك تتصالح مع قيمك من غير جلد للذات.</li>
</ul>

<h2 id="why">ليه بيحصل؟</h2>
<p>مفيش سبب واحد، بس فيه حاجات بتتكرر كتير:</p>
<ul>
<li><strong>هروب من مشاعر صعبة:</strong> عند ناس كتير، السلوك ده مش عن الجنس أصلاً، هو طريقة سريعة يهربوا بيها من الوحدة أو القلق أو الضغط أو الملل أو الحزن. بيدّي راحة مؤقتة، وبعدها المشاعر بترجع أتقل.</li>
<li><strong>دماغ بيتعلم بسرعة:</strong> المخ بيحب أي حاجة بتدّي مكافأة فورية. ومع التكرار، السلوك بيبقى عادة أوتوماتيك بتشتغل لوحدها في مواقف معيّنة (زي الموبايل في السرير بالليل).</li>
<li><strong>سهولة الوصول:</strong> المحتوى موجود 24 ساعة، ببلاش، ومن غير ما حد يعرف. ده بيخلي الوقوع أسهل كتير من أي وقت فات.</li>
<li><strong>حاجات تانية ممكن تكون معاه:</strong> ساعات بيبقى فيه اكتئاب أو قلق أو تشتت انتباه، أو تجارب صعبة في الطفولة. ولما الحاجات دي تتعالج، السلوك بيبقى أسهل في التحكم.</li>
</ul>

<h2 id="cycle">الدايرة اللي بتتكرر</h2>
<ol class="cycle">
<li><b>محفّز</b><span>زهق، وحدة، خناقة، تعب، موبايل في السرير</span></li>
<li><b>رغبة قوية</b><span>«مرة واحدة بس»</span></li>
<li><b>السلوك</b><span>غالباً أطول من اللي كنت ناويه</span></li>
<li><b>راحة مؤقتة</b><span>دقايق</span></li>
<li><b>ندم وخجل</b><span>«أنا وحش، مفيش فايدة»</span></li>
<li><b>ضغط ومشاعر أصعب</b><span>وده نفسه بيبقى محفّز جديد ←</span></li>
</ol>
<p>عشان كده <strong>جلد الذات مش بيساعد</strong>، بالعكس، بيقفل الدايرة. التعافي بيبدأ لما تفهم الدايرة بتاعتك وتكسرها من أكتر من نقطة.</p>

<h2 id="steps">خطوات عملية للتعافي</h2>
<p><strong>١. اعرف محفّزاتك.</strong> لمدة أسبوع، كل ما تحس بالرغبة، اكتب: الساعة كام؟ كنت فين؟ حاسس بإيه؟ هتلاقي نمط. فيه اختصار مشهور بيساعد: لما الرغبة تيجي، اسأل نفسك هل أنا <strong>جعان، متضايق، وحيد، ولا تعبان؟</strong> غالباً الإجابة واحدة من دول، والحل يبقى للاحتياج ده، مش للسلوك.</p>
<p><strong>٢. صعّب الوصول.</strong> مش عشان انت ضعيف، عشان كل خطوة زيادة بتدّي دماغك فرصة يفكر. استخدم برامج حجب المحتوى، وطلّع الموبايل من أوضة النوم بالليل، وقلل الوقت لوحدك مع الأجهزة في الأوقات اللي بتقع فيها.</p>
<p><strong>٣. «اركب الموجة».</strong> الرغبة زي الموجة: بتعلى، وبتوصل لقمتها، وبعدين بتهدى لوحدها لو مسبتهاش تتحكم فيك. لما تيجي، أجّل 15 دقيقة، وقوم من مكانك، واعمل حاجة بجسمك: مشي، دش، تمرين، كوباية مية. ولاحظ الإحساس من غير ما تنفذه.</p>
<p><strong>٤. اتعامل مع الشعور الحقيقي.</strong> لو وحيد، كلّم صاحب. لو مضغوط، اتنفس ببطء أو اكتب اللي مضايقك. لو زهقان، خلّي عندك قايمة حاجات بتحبها تعملها. السلوك كان بيحل مشكلة غلط، فلازم تلاقي حل صح للمشكلة الأصلية.</p>
<p><strong>٥. متبقاش لوحدك.</strong> السر بيقوّي الدايرة. قول لشخص واحد تثق فيه، أو لمعالج، أو انضم لمجموعة دعم. مجرد إنك تتكلم بيقلل الخجل كتير.</p>
<p><strong>٦. ابني حياة تستاهل.</strong> نوم كفاية، رياضة، علاقات حقيقية، هدف بتشتغل عليه. كل ما حياتك يبقى فيها معنى ومصادر راحة تانية، السلوك ده بيقل احتياجك ليه.</p>

<div class="exercise"><p class="exercise-title">تمرين النهارده: خريطة صغيرة</p>
<p>هات ورقة واكتب 3 أعمدة: <strong>المحفّز</strong> (إيه اللي حصل قبلها؟)، <strong>الإحساس</strong> (كنت حاسس بإيه؟)، <strong>البديل</strong> (إيه الحاجة اللي ممكن تعملها المرة الجاية بدل السلوك؟). املاها لآخر 3 مرات تفتكرها. الهدف مش إنك تحاسب نفسك، الهدف إنك تشوف الخريطة.</p>
<p>وعايز النسخة الكاملة؟ حمّل <a href="/worksheets/#triggers-map">ورقة «خريطة المحفّزات»</a> واطبعها، وابدأ معاها <a href="/challenges/#urge-awareness">تحدّي «7 أيام وعي»</a>.</p></div>

<h2 id="relapse">لو وقعت تاني</h2>
<p>ده بيحصل لناس كتير في رحلة التعافي، ومش معناه إنك فشلت. أخطر حاجة بعد الوقوع هي فكرة <strong>«خلاص باظت، يبقى أكمّل»</strong>. الفكرة دي بتحوّل مرة واحدة لأسبوع.</p>
<p>بدل كده: وقّف، واسأل نفسك بهدوء إيه اللي حصل قبلها؟ وإيه اللي هتغيّره المرة الجاية؟ وبعدين ارجع لخطتك. التعافي مش خط مستقيم، هو اتجاه عام للأحسن.</p>

<h2 id="partner">لو انت شريك أو شريكة حياة حد بيعاني من ده</h2>
<p>إحساسك بالخيانة أو الجرح أو إنك «مش كفاية» إحساس حقيقي ومفهوم. بس اعرف إن السلوك ده <strong>مش بسببك</strong>، ومش مقياس لقيمتك أو جمالك. انت كمان محتاج دعم، مش بس هو. العلاج الزوجي مع متخصص ممكن يساعدكم تتكلموا بأمان وتبنوا الثقة من جديد، لو الاتنين عايزين كده.</p>

<h2 id="help">إمتى تكلّم متخصص؟</h2>
<ul>
<li>لو حاولت كذا مرة بجد ومقدرتش تبطّل لوحدك.</li>
<li>لو الموضوع بيأثر على شغلك أو علاقتك أو فلوسك، أو بتكذب عشان تخبيه.</li>
<li>لو فيه اكتئاب أو قلق شديد أو إحساس دايم بالفراغ.</li>
<li>لو السلوك فيه مخاطرة على صحتك، زي علاقات مش آمنة. هنا كمان اعمل الكشف والتحاليل اللازمة عند دكتور.</li>
</ul>
<p><strong>العلاج المعرفي السلوكي</strong> و<strong>علاج القبول والالتزام</strong> من أكتر الطرق اللي بتساعد. وفيه حالات دكتور نفسي بيقرر فيها علاج دوائي، وده <strong>بيتاخد بس تحت إشراف دكتور</strong>، ومتاخدش أي دوا من نفسك.</p>
<p>ولو حابب تتكلم مع متخصص، أنا بقدّم <a href="/sessions/">جلسات نفسية أونلاين لأهلنا في مصر والوطن العربي</a>، وكل اللي بيتقال فيها سري.</p>
<p class="safety"><strong>وقفة أمان:</strong> لو عندك أفكار تأذي بيها نفسك، كلّم حد فوراً: مصر <a href="tel:16328">16328</a> · أمريكا <a href="tel:988">988</a>. ولو عندك أي أفكار أو رغبات ناحية أطفال، حتى لو عمرك ما عملت حاجة، اطلب مساعدة متخصصة سرية فوراً. فيه جهات متخصصة في ده زي <a href="https://www.stopitnow.org/" target="_blank" rel="noopener">Stop It Now</a>.</p>
      </div>

      <h2 class="sec-h">ممكن يفيدك كمان</h2>
      <ul class="link-grid">
        <li><a href="/tests/porn-use-bps/"><b>اختبار مشاهدة الإباحية (BPS)</b><span>5 أسئلة علمية، والنتيجة فوراً.</span></a></li>
        <li><a href="/worksheets/#triggers-map"><b>ورقة تمرين: خريطة المحفّزات</b><span>PDF مجاني تطبعه وتملاه أسبوع.</span></a></li>
        <li><a href="/challenges/#urge-awareness"><b>تحدّي: 7 أيام وعي</b><span>مهمة صغيرة كل يوم، وتقدّمك بيتحفظ على جهازك.</span></a></li>
        <li><a href="/questions/#porn"><b>«مش قادر أبطّل أتفرج… ده إدمان؟»</b><span>من قسم أسئلة محرجة وإجابات علمية.</span></a></li>
        <li><a href="/tests/anxiety-gad7/"><b>اختبار القلق (GAD-7)</b><span>القلق من أكتر المحفّزات اللي ورا السلوك ده.</span></a></li>
        <li><a href="/tests/depression-phq8/"><b>اختبار الاكتئاب (PHQ-8)</b><span>لو حاسس بفراغ أو حزن مستمر.</span></a></li>
        <li><a href="/challenges/"><b>تحديات قصيرة</b><span>عادات صغيرة بتبني حياة أهدى.</span></a></li>
      </ul>
      <div class="safety-note" role="note">
        <p><b>تنبيه:</b> الصفحة دي للتوعية وفهم النفس، ومش تشخيص ولا بديل عن العلاج النفسي مع متخصص.</p>
      </div>
      {ba.share_block(SITE + "/porn-addiction/", "التعافي من إدمان الإباحية والسلوك الجنسي القهري — د. ميلاد ميخائيل", "ابعتها لحد ممكن يحتاجها")}
    </div>
  </section>'''
    ld = {"@context": "https://schema.org", "@type": "MedicalWebPage", "inLanguage": "ar", "url": f"{SITE}/porn-addiction/",
          "name": "التعافي من إدمان الإباحية والسلوك الجنسي القهري",
          "author": {"@id": f"{SITE}/#person", "@type": "Person", "name": "Dr. Millad Mikhail"},
          "audience": {"@type": "PeopleAudience", "suggestedMinAge": 18},
          "about": {"@type": "MedicalCondition", "name": "Compulsive sexual behaviour disorder",
                    "alternateName": ["اضطراب السلوك الجنسي القهري", "إدمان الإباحية", "إدمان الجنس"],
                    "code": {"@type": "MedicalCode", "code": "6C72", "codingSystem": "ICD-11"}},
          "datePublished": "2026-11-05"}
    write("porn-addiction", page("porn-addiction", "التعافي من إدمان الإباحية والسلوك الجنسي القهري",
                                  "إدمان الإباحية والسلوك الجنسي القهري: يعني إيه، علاماته، ليه بيحصل، وخطوات عملية للتعافي ولو وقعت تاني، بالمصري ومن غير حكم.", body, ld))


def main():
    import pages_trust
    pages_trust.build_all(ba, page, write, SITE)
    import build_identity
    build_identity.build_all(ba, page, write, SITE)
    import build_extras
    build_extras.build_all(ba, page, write, SITE)
    import build_partner_series
    build_partner_series.build_all(ba, page, write, SITE)
    import build_newsletter
    build_newsletter.build_all(ba, page, write, SITE)
    ask_page()
    feelings_page()
    relationship_check_page()
    import build_game
    build_game.build(ba, page, write, SITE)
    battery_check_page()
    import build_difference_between
    build_difference_between.build(ba, page, write, SITE)
    worksheets_page()
    worksheets_interactive_page()
    questions_page()
    csbd_page()
    challenges_page()
    import build_glossary
    build_glossary.build()
    import build_cinema
    build_cinema.build()
    start_page()
    book_page()
    battery_page()
    calm_book_page()
    import build_year_review  # «حصاد 2026» (2026-12-27)
    build_year_review.build_all(ba, page, write)
    print("pages: exercise, stories, shelf, sessions, contact, help-now, privacy, terms, feelings, relationship-check, battery-check, worksheets, worksheets/interactive, questions, porn-addiction, challenges, start, book, battery")


if __name__ == "__main__":
    main()
    import subprocess
    subprocess.run([sys.executable, os.path.join(ROOT, "tools", "add_analytics.py")], check=True)
