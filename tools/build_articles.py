#!/usr/bin/env python3
"""Build the Arabic articles section of drmilladmikhail.com.

Source of truth:
  articles/articles.json          list of articles (newest last is fine; sorted by date here)
  articles/content/<slug>.html    the article body (HTML fragment, Arabic, uses site classes)

Each entry in articles.json:
  {"slug": "why-we-choose-the-same-person",
   "title": "...", "description": "one sentence for Google/cards",
   "date": "2026-11-04", "image": "love-p09",            # file in /assets/book/<image>.jpg
   "image_alt": "...", "chapter": "الفصل الأول", "minutes": 5}

Run:  python3 tools/build_articles.py
It writes articles/<slug>/index.html, articles/index.html, the "latest articles"
block on the home page (between ARTICLES markers in index.html) and sitemap.xml.
"""
import html
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://drmilladmikhail.com"
BOOK_AR = "https://www.amazon.com/dp/B0HPNCYWWS"
BOOK_EN = "https://www.amazon.com/dp/B0HPRPSPWF"
MONTHS = ["يناير", "فبراير", "مارس", "أبريل", "مايو", "يونيو", "يوليو",
          "أغسطس", "سبتمبر", "أكتوبر", "نوفمبر", "ديسمبر"]

FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com">\n'
         '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
         '<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+Arabic:wght@400;500;600'
         '&family=IBM+Plex+Sans:wght@400;500;600&family=Noto+Naskh+Arabic:wght@600;700'
         '&family=Newsreader:ital,opsz,wght@0,6..72,500;0,6..72,600;1,6..72,500&display=swap" rel="stylesheet">\n'
         '<link rel="stylesheet" href="/assets/site.css">')

from site_header import TOPBAR  # noqa: E402  (one shared header for all Arabic pages)

FOOTER = '''<footer class="footer">
  <div class="wrap footer-grid">
    <div>
      <p class="fine">© 2026. المحتوى لأغراض التوعية والتثقيف، ومش تشخيص ولا بديل عن العلاج النفسي.</p>
      <p class="fine footer-links"><a href="/sessions/">الجلسات</a> · <a href="/contact/">تواصل</a> · <a href="/help-now/">محتاج مساعدة دلوقتي</a> · <a href="/privacy/">الخصوصية</a> · <a href="/terms/">الشروط</a></p>
    </div>
    <div>
      <h2>اقرأ وجرّب</h2>
      <ul>
        <li><a href="/articles/">المقالات</a></li>
        <li><a href="/tests/">اختبارات نفسية</a></li>
        <li><a href="/book/">الكتب</a></li>
        <li><a href="https://blog.drmilladmikhail.com/" target="_blank" rel="noopener">المدونة</a></li>
      </ul>
    </div>
    <div>
      <h2>تابعني</h2>
      <ul>
        <li><a href="https://www.youtube.com/@DrMilladMikhail" target="_blank" rel="noopener">يوتيوب</a></li>
        <li><a href="https://www.amazon.com/stores/DR.-Millad-Mikhail/author/B0HW6L21FN" target="_blank" rel="noopener">أمازون</a></li>
        <li><a href="https://www.facebook.com/millad.mounir" target="_blank" rel="me noopener">فيسبوك</a></li>
        <li><a href="https://www.linkedin.com/in/dr-millad-mikhail-a57b0b215" target="_blank" rel="noopener">LinkedIn</a></li>
        <li><a href="https://orcid.org/0009-0002-9254-367X" target="_blank" rel="me noopener">ORCID</a></li>
        <li><a href="/en/" hreflang="en" lang="en">English</a></li>
      </ul>
    </div>
  </div>
</footer>'''


def ar_date(iso):
    y, m, d = iso.split("-")
    return f"{int(d)} {MONTHS[int(m) - 1]} {y}"


def esc(s):
    return html.escape(s, quote=True)


def pic(name, alt, eager=False, sizes="(max-width: 700px) 100vw, 700px"):
    """<picture> with WebP (600w + 1000w) and the JPG as fallback. name = e.g. 'love-p09'."""
    load = 'fetchpriority="high" decoding="async"' if eager else 'loading="lazy" decoding="async"'
    return (f'<picture><source type="image/webp" srcset="/assets/book/{name}-600.webp 600w, /assets/book/{name}.webp 1000w" sizes="{sizes}">'
            f'<img src="/assets/book/{name}.jpg" width="1200" height="800" alt="{esc(alt)}" {load}></picture>')


IMG_RE = re.compile(r'<img src="/assets/book/((?:love-p\d+|art-[a-z0-9-]+))\.jpg" width="1200" height="800" alt="([^"]*)"[^>]*>')


def upgrade_imgs(body):
    """Turn plain book <img> tags in an article body into responsive <picture> tags."""
    return IMG_RE.sub(lambda m: pic(m.group(1), html.unescape(m.group(2))), body)


def chapter_no(a):
    order = ["الأول", "التاني", "التالت", "الرابع", "الخامس", "السادس", "السابع", "الخاتمة"]
    c = a.get("chapter", "")
    for i, w in enumerate(order):
        if w in c:
            return i
    return 99


def related(a, others, n=3):
    """Same chapter first, then neighbouring chapters, then newest."""
    me = chapter_no(a)
    return sorted(others, key=lambda o: (o.get("category") != a.get("category"), abs(chapter_no(o) - me),
                                         o["date"] < a["date"], o["date"]), )[:n]


def social(url, title, desc, image, alt, kind="article"):
    return f'''<meta property="og:site_name" content="د. ميلاد ميخائيل">
<meta property="og:type" content="{kind}">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:image" content="{image}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{esc(alt)}">
<meta property="og:locale" content="ar_EG">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(title)}">
<meta name="twitter:description" content="{esc(desc)}">
<meta name="twitter:image" content="{image}">'''


# The five editorial categories of the knowledge platform (2026-11-11 master plan).
CATEGORIES = {
    "anxiety-mental-health": ("القلق والصحة النفسية", "القلق والاكتئاب والضغط النفسي: تفهم اللي بيحصل جواك وامتى تطلب مساعدة."),
    "relationships-family": ("العلاقات والأسرة", "الحب والجواز والتعلق والأهل: إزاي نبني علاقات أصح ونحمي نفسنا من الأذى."),
    "personality-behavior": ("الشخصية والسلوك", "عاداتنا وطباعنا وأفكارنا عن نفسنا: ليه بنعمل اللي بنعمله وإزاي نغيّره."),
    "resilience-recovery": ("المرونة النفسية والتعافي", "إزاي نقوم بعد الوجع والفقد والأزمات، ونبني مناعة نفسية."),
    "research-education": ("الأبحاث والتعليم النفسي", "العلاج النفسي والبحث العلمي بالبساطة: إيه اللي العلم بيقوله فعلًا."),
}
# Articles dated on/after this day must be reviewed by a person before they are published (master plan rule).
REVIEW_REQUIRED_FROM = "2026-11-12"


def load():
    with open(os.path.join(ROOT, "articles", "articles.json"), encoding="utf-8") as f:
        items = json.load(f)
    slugs = set()
    for a in items:
        if not a.get("image") and a.get("category") in CATEGORIES:
            # no illustration of its own → the section's decorative picture (cards/share card only, no hero)
            a["image"], a["image_alt"] = "cat-" + a["category"], ""
        for k in ("slug", "title", "description", "date", "image"):
            if not a.get(k):
                sys.exit(f"article missing '{k}': {a}")
        if not re.fullmatch(r"[a-z0-9-]+", a["slug"]):
            sys.exit(f"bad slug (use a-z 0-9 -): {a['slug']}")
        if a["slug"] in slugs:
            sys.exit(f"duplicate slug: {a['slug']}")
        slugs.add(a["slug"])
        if not os.path.exists(os.path.join(ROOT, "assets", "book", a["image"] + ".jpg")):
            sys.exit(f"image not found: assets/book/{a['image']}.jpg")
        if not os.path.exists(os.path.join(ROOT, "articles", "content", a["slug"] + ".html")):
            sys.exit(f"content not found: articles/content/{a['slug']}.html")
        if a.get("category") not in CATEGORIES:
            sys.exit(f"article {a['slug']}: 'category' must be one of {sorted(CATEGORIES)}")
        if a["date"] >= REVIEW_REQUIRED_FROM:
            # quality gate for new articles: direct answer, sources, human review
            if not a.get("summary"):
                sys.exit(f"article {a['slug']}: missing 'summary' (the direct answer)")
            if len(a.get("refs") or []) < 2:
                sys.exit(f"article {a['slug']}: needs at least 2 'refs' (reliable sources)")
            if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(a.get("reviewed_on", ""))):
                sys.exit(f"article {a['slug']}: not published — missing 'reviewed_on' (date of human review)")
    return sorted(items, key=lambda a: (a["date"], a["slug"]), reverse=True)


H2_RE = re.compile(r'<h2(\s[^>]*)?>(.*?)</h2>', re.S)


def number_sections(body):
    """Give every section heading a stable id (q1, q2, …) and return the list for the contents box.
    Sources/further-reading headings stay out of the list."""
    toc, n = [], 0

    def repl(m):
        nonlocal n
        attrs, text = m.group(1) or "", m.group(2)
        n += 1
        hid = re.search(r'\bid="([^"]+)"', attrs)
        if not hid:
            attrs = f' id="q{n}"' + attrs
        sid = hid.group(1) if hid else f"q{n}"
        plain = re.sub(r"<[^>]+>", "", text).strip()
        if not re.search(r"مصادر|المراجع|مراجع", plain):
            toc.append((sid, esc(plain)))
        return f"<h2{attrs}>{text}</h2>"
    return H2_RE.sub(repl, body), toc


def article_page(a, prev_items, en_slugs=frozenset()):
    url = f"{SITE}/articles/{a['slug']}/"
    hreflang = ""
    if a["slug"] in en_slugs:  # English adaptation exists (tools/build_en_articles.py)
        hreflang = (f'<link rel="alternate" hreflang="ar" href="{url}">\n'
                    f'<link rel="alternate" hreflang="en" href="{SITE}/en/articles/{a["slug"]}/">\n'
                    f'<link rel="alternate" hreflang="x-default" href="{url}">\n')
    img = f"{SITE}/assets/book/{a['image']}.jpg"
    og = f"{SITE}/assets/og/{a['slug']}.jpg"
    with open(os.path.join(ROOT, "articles", "content", a["slug"] + ".html"), encoding="utf-8") as f:
        body = upgrade_imgs(f.read().strip())
    ld = {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": a["title"],
        "description": a["description"],
        "image": [og, img],
        "datePublished": a["date"],
        "dateModified": a.get("updated", a["date"]),
        "inLanguage": "ar",
        "mainEntityOfPage": url,
        "author": {"@type": "Person", "@id": f"{SITE}/#person", "name": "Dr. Millad Mikhail",
                   "alternateName": "د. ميلاد ميخائيل", "url": f"{SITE}/about/"},
        "publisher": {"@type": "Person", "@id": f"{SITE}/#person", "name": "Dr. Millad Mikhail"},
    }
    if a.get("chapter"):  # only articles drawn from the book (2026-11-21)
        ld["isBasedOn"] = {"@type": "Book", "name": "ليه بنحب اللي بيوجعنا؟", "url": BOOK_AR}
    if a.get("refs"):
        ld["citation"] = [r["url"] for r in a["refs"]]
    cat_name = CATEGORIES[a["category"]][0]
    cat_url = f"/articles/category/{a['category']}/"
    ld["articleSection"] = cat_name
    crumbs_ld = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "الرئيسية", "item": f"{SITE}/"},
        {"@type": "ListItem", "position": 2, "name": "المقالات", "item": f"{SITE}/articles/"},
        {"@type": "ListItem", "position": 3, "name": cat_name, "item": SITE + cat_url},
        {"@type": "ListItem", "position": 4, "name": a["title"], "item": url}]}
    disclaimer = ("" if "وقفة أمان" in body else
                  '<p class="post-disclaimer"><strong>وقفة أمان:</strong> المقال ده للتوعية، ومش تشخيص ولا بديل عن الطبيب أو الأخصائي النفسي. '
                  'لو حاسس إنك في خطر، كلّم حد حالًا من <a href="/help-now/">صفحة المساعدة العاجلة</a>.</p>')
    # Answer first (2026-11-11, phase 2): his own conclusion at the top + the article's questions as a
    # contents list, so readers, search engines and AI answers get the direct answer and can cite a section.
    body, toc = number_sections(body)
    # «مثال توضيحي» paragraphs get their own editorial style (2026-11-11 visual refresh)
    body = re.sub(r'<p>\((مثال توضيحي[^)]*)\)\s*', lambda m: f'<p class="example"><span class="example-tag">{m.group(1)}</span> ', body)
    answer_block = ""
    if a.get("summary"):
        ld["abstract"] = a["summary"]
        items = "".join(f'<li><a href="#{i}">{t}</a></li>' for i, t in toc)
        answer_block = (f'<aside class="answer-box" aria-labelledby="ans-{a["slug"]}">'
                        f'<h2 id="ans-{a["slug"]}">باختصار</h2><p>{esc(a["summary"])}</p>'
                        + (f'<nav class="toc" aria-label="في المقال ده"><p class="toc-title">في المقال ده</p><ol>{items}</ol></nav>' if items else "")
                        + '</aside>')
    rel = related(a, prev_items)
    more = "\n        ".join(card(p, "h3") for p in rel)
    more_block = (f'<div class="more"><h2>مقالات ممكن تعجبك</h2><ul class="cards">\n        {more}\n      </ul></div>' if more else "")
    tests_block = ('''<div class="tests-cta">
        <p class="tests-cta-title">عايز تعرف نمط تعلقك؟</p>
        <p>جرّب اختبار نمط التعلق المجاني على الموقع. بياخد دقيقتين، والنتيجة بتطلعلك على طول ومش بتتحفظ في أي مكان.</p>
        <div class="actions"><a class="btn primary" href="/tests/attachment-style/">ابدأ الاختبار</a> <a class="btn" href="/tests/">كل الاختبارات</a></div>
      </div>''')
    meta = f'<time datetime="{a["date"]}">{ar_date(a["date"])}</time>'
    if a.get("updated") and a["updated"] != a["date"]:
        meta += f' · آخر تحديث <time datetime="{a["updated"]}">{ar_date(a["updated"])}</time>'
    meta += (f" · {a['minutes']} دقايق قراءة" if a.get("minutes") else "")
    # «مراجع للاستزادة» (2026-11-11): trusted further reading per article, from articles.json "refs"
    refs = a.get("refs") or []
    refs_block = ("" if not refs else
                  '<section class="refs" aria-labelledby="refs-' + a["slug"] + '"><h2 id="refs-' + a["slug"] + '">مراجع للاستزادة</h2>'
                  '<p class="refs-note">مصادر علمية وموثوقة لو حابب تقرا أكتر عن الموضوع (أغلبها بالإنجليزي).</p><ol>'
                  + "".join(f'<li><a href="{esc(r["url"])}" target="_blank" rel="noopener" lang="{("ar" if r.get("lang") == "ar" else "en")}" dir="{("rtl" if r.get("lang") == "ar" else "ltr")}">{esc(r["title"])}</a></li>' for r in refs)
                  + "</ol></section>")
    hero_preload = ("" if a["image"].startswith("cat-") else
                    f'<link rel="preload" as="image" type="image/webp" imagesrcset="/assets/book/{a["image"]}-600.webp 600w, /assets/book/{a["image"]}.webp 1000w" imagesizes="(max-width: 700px) 100vw, 700px" fetchpriority="high">\n')
    return f'''<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(a["title"])} | د. ميلاد ميخائيل</title>
<meta name="description" content="{esc(a["description"])}">
<meta name="author" content="Dr. Millad Mikhail">
{hreflang}<link rel="canonical" href="{url}">
{social(url, a["title"], a["description"], og, a["title"])}
<meta property="article:published_time" content="{a["date"]}">
<meta property="article:modified_time" content="{a.get("updated", a["date"])}">
<meta name="theme-color" content="#2f6f62">
{hero_preload}{FONTS}
<script type="application/ld+json">
{json.dumps(ld, ensure_ascii=False, indent=2)}
</script>
<script type="application/ld+json">
{json.dumps(crumbs_ld, ensure_ascii=False, indent=2)}
</script>
</head>
<body>
{TOPBAR}
<main id="main">
  <article class="post">
    <div class="wrap narrow">
      <p class="crumbs"><a href="/articles/">المقالات</a> · <a href="{cat_url}">{esc(cat_name)}</a>{(" · " + esc(a["chapter"])) if a.get("chapter") else ""}</p>
      <h1>{esc(a["title"])}</h1>
      <p class="post-meta"><a href="/about/" rel="author">د. ميلاد ميخائيل</a> · {meta}</p>
      {"" if a["image"].startswith("cat-") else '<figure class="post-hero">' + pic(a["image"], a["image_alt"], eager=True) + '</figure>'}
      <div class="listen" hidden><button type="button" class="btn listen-btn" aria-pressed="false"><span aria-hidden="true">🎧</span> <span class="listen-label">استمع لهذا المقال</span></button><button type="button" class="btn listen-stop" hidden>إيقاف</button><label class="listen-rate">السرعة <select><option value="0.85">أبطأ</option><option value="1" selected>عادي</option><option value="1.2">أسرع</option></select></label><p class="listen-msg" role="status"></p></div>
      {answer_block}
      <div class="post-body">
{body}
      </div>
      {disclaimer}
      <div class="book-box">
        <picture class="cover-img">
          <source srcset="/assets/love-cover-ar.webp" type="image/webp">
          <img src="/assets/love-cover-ar.jpg" width="480" height="768" alt="غلاف كتاب ليه بنحب اللي بيوجعنا؟" loading="lazy">
        </picture>
        <div>
          <p class="book-box-title">{"المقال ده من كتاب «ليه بنحب اللي بيوجعنا؟»" if a.get("chapter") else "من كتب د. ميلاد: «ليه بنحب اللي بيوجعنا؟»"}</p>
          <p>دليل عملي تفهم بيه نمط تعلقك وتختار شريك حياتك صح، فيه تمارين واختبارات ورسومات.</p>
          <div class="actions">
            <a class="btn primary" href="{BOOK_AR}" target="_blank" rel="noopener">اقرأ الكتاب على أمازون</a>
            <a class="btn" href="{BOOK_EN}" target="_blank" rel="noopener" lang="en">English edition</a>
          </div>
        </div>
      </div>
      {refs_block}
      <aside class="session-box" aria-label="جلسات نفسية أونلاين">
        <p class="session-box-title">لو الكلام ده قريب من اللي انت عايشه</p>
        <p>مش لازم تشيله لوحدك. فيه <a href="/sessions/">جلسات نفسية أونلاين لأهلنا في مصر والوطن العربي</a>، ساعة فيديو أو صوت، والحجز برسالة واتساب.</p>
      </aside>
      <div class="author-box">
        <picture><source srcset="/assets/millad-mikhail-photo.webp" type="image/webp"><img src="/assets/millad-mikhail-photo.jpg" width="96" height="96" alt="صورة دكتور ميلاد ميخائيل (د. ميلاد ميخائيل — Dr. Millad Mikhail)" loading="lazy" decoding="async"></picture>
        <p><strong><a href="/about/" rel="author">د. ميلاد ميخائيل</a></strong><br>حاصل على الدكتوراه في الصحة النفسية من جامعة قناة السويس، وعضو الجمعية الأمريكية لعلم النفس (APA).<br><a href="/about/">السيرة المهنية</a> · <a href="/about/qualifications/">المؤهلات</a> · <a href="/about/publications/">الأبحاث</a> · <a href="/book/">كتاب «ليه بنحب اللي بيوجعنا؟»</a></p>
      </div>
      {share_block(url, a["title"])}
      {discussion_block("article-" + a["slug"], url, a["title"], a.get("discuss"))}
      {tests_block}
      {more_block}
    </div>
  </article>
</main>
{FOOTER}
<script src="/assets/listen.js" defer></script>
<script src="/assets/article-short.js" defer></script>
<script src="/assets/share.js" defer></script>
<script src="/assets/helper.js" defer></script>
</body>
</html>
'''


def comments_cfg():
    p = os.path.join(ROOT, "content", "comments.json")
    if os.path.exists(p):
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    return {}


DISCUSS_DEFAULT = "إيه رأيك في الفكرة دي؟ مرّيت بتجربة شبيهة؟ وإيه اللي ساعدك؟"


def discussion_block(page_id, url, title, question=None, intro="سؤال للنقاش"):
    """Discussion question + comments (Cusdis, moderated; turned on by content/comments.json app_id)."""
    cfg = comments_cfg()
    q = esc(question or DISCUSS_DEFAULT)
    if cfg.get("app_id"):
        host = cfg.get("host", "https://cusdis.com")
        thread = (f'<div id="cusdis_thread" data-host="{host}" data-app-id="{esc(cfg["app_id"])}" data-page-id="{esc(page_id)}" '
                  f'data-page-url="{esc(url)}" data-page-title="{esc(title)}" data-theme="auto"></div>\n'
                  f'        <script async defer src="{host}/js/cusdis.es.js"></script>')
        note = "اكتب باسم مستعار لو تحب. كل تعليق بيتراجع قبل ما يظهر، عشان المكان يفضل آمن ومحترم للكل."
    else:
        thread = ""
        note = "مساحة التعليقات بتتجهز وهتفتح قريب. لحد ما تفتح، فكّر في السؤال ده مع نفسك، أو اكتب إجابتك في ورقة."
    return f'''<section class="discuss" aria-labelledby="disc-{esc(page_id)}">
        <p class="discuss-kicker">💬 {esc(intro)}</p>
        <h2 id="disc-{esc(page_id)}">{q}</h2>
        <p class="discuss-note">{note}</p>
        <ul class="discuss-rules"><li>اتكلم عن تجربتك انت، من غير نصايح جارحة أو أحكام.</li><li>متكتبش اسمك الحقيقي أو رقمك أو أي بيانات شخصية.</li><li>لو انت في خطر دلوقتي، متكتبش هنا: كلّم <a href="/help-now/">خطوط المساعدة</a>.</li></ul>
        {thread}
      </section>'''


def share_block(url, title, label="شارك المقال"):
    """Share buttons: plain links (work without JS); assets/share.js adds copy + phone share sheet."""
    from urllib.parse import quote
    u, t = quote(url, safe=""), quote(title + " " + url, safe="")
    return f'''<aside class="share" data-url="{esc(url)}" data-title="{esc(title)}" aria-label="{esc(label)}">
        <p class="share-title">{esc(label)} مع حد ممكن يحتاجه</p>
        <div class="share-row">
          <a class="sh sh-wa" href="https://wa.me/?text={t}" target="_blank" rel="noopener">واتساب</a>
          <a class="sh sh-fb" href="https://www.facebook.com/sharer/sharer.php?u={u}" target="_blank" rel="noopener">فيسبوك</a>
          <a class="sh sh-tg" href="https://t.me/share/url?url={u}&amp;text={quote(title, safe="")}" target="_blank" rel="noopener">تيليجرام</a>
          <a class="sh sh-x" href="https://x.com/intent/post?text={t}" target="_blank" rel="noopener">X</a>
          <button type="button" class="sh sh-copy" hidden>انسخ اللينك</button>
          <button type="button" class="sh sh-native" hidden>مشاركة…</button>
        </div>
      </aside>'''


def card(a, heading="h2"):
    return f'''<li class="card" data-cat="{a.get('category', '')}">
        <a href="/articles/{a["slug"]}/">
          {pic(a["image"], a["image_alt"], sizes="(max-width: 640px) 100vw, 380px")}
          <div class="card-body">
            <{heading}>{esc(a["title"])}</{heading}>
            <span class="card-desc">{esc(a["description"])}</span>
            <span class="card-date">{ar_date(a["date"])}</span>
          </div>
        </a>
      </li>'''


def cat_nav(items, current=None):
    """Category chips: plain links, so the library works without JavaScript."""
    counts = {k: sum(1 for a in items if a.get("category") == k) for k in CATEGORIES}
    cur = ' aria-current="page"'
    links = [f'<a href="/articles/"{cur if current is None else ""}>كل المقالات <span>{len(items)}</span></a>']
    links += [f'<a href="/articles/category/{k}/"{cur if current == k else ""}>{esc(v[0])} <span>{counts[k]}</span></a>'
              for k, v in CATEGORIES.items() if counts[k] or current == k]  # empty sections stay hidden
    return '<nav class="cat-nav" aria-label="أقسام المقالات">' + "".join(links) + "</nav>"


SEARCH_BOX = ('<div class="lib-search" hidden><label for="lib-q">ابحث في المقالات</label>'
              '<input id="lib-q" type="search" placeholder="مثلًا: القلق، الغيرة، الاكتئاب…" autocomplete="off">'
              '<p class="lib-count" role="status" aria-live="polite"></p></div>')


def listing_page(items, all_items, category=None):
    """/articles/ (all) or /articles/category/<slug>/: server-rendered cards + category links + search."""
    if category:
        name, intro = CATEGORIES[category]
        url, title, h1 = f"{SITE}/articles/category/{category}/", f"{name} | مقالات د. ميلاد ميخائيل", name
        desc = intro
    else:
        url, title, h1 = f"{SITE}/articles/", "مقالات | د. ميلاد ميخائيل", "المقالات"
        intro = "مقالات بالعامية في الصحة النفسية والعلاقات والأسرة، كل مقال بيجاوب على سؤال حقيقي، ومعاه مصادر علمية."
        desc = ("مقالات د. ميلاد ميخائيل بالعامية المصرية: القلق والاكتئاب، العلاقات والأسرة، الشخصية والسلوك، "
                "المرونة النفسية والتعافي، والأبحاث النفسية.")
    cards = "\n      ".join(card(a) for a in items) or '<li class="empty-cat">مقالات القسم ده جاية قريب.</li>'
    crumbs = [{"@type": "ListItem", "position": 1, "name": "الرئيسية", "item": f"{SITE}/"},
              {"@type": "ListItem", "position": 2, "name": "المقالات", "item": f"{SITE}/articles/"}]
    if category:
        crumbs.append({"@type": "ListItem", "position": 3, "name": h1, "item": url})
    ld = [{"@context": "https://schema.org", "@type": "CollectionPage", "name": title.split(" | ")[0], "url": url,
           "inLanguage": "ar", "description": desc, "author": {"@id": f"{SITE}/#person"},
           "isPartOf": {"@id": f"{SITE}/#website"},
           "hasPart": [{"@type": "Article", "headline": a["title"], "url": f"{SITE}/articles/{a['slug']}/"} for a in items]},
          {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": crumbs}]
    crumb_html = ('<p class="crumbs"><a href="/">الرئيسية</a> · <a href="/articles/">المقالات</a></p>' if category else "")
    ld_json = json.dumps(ld, ensure_ascii=False, indent=2)
    # an empty section isn't worth indexing yet (thin page); it opens to search engines with its first article
    robots = "" if items else '\n<meta name="robots" content="noindex, follow">'
    hreflang = ("" if category else
                f'<link rel="alternate" hreflang="ar" href="{SITE}/articles/">\n'
                f'<link rel="alternate" hreflang="en" href="{SITE}/en/articles/">\n'
                f'<link rel="alternate" hreflang="x-default" href="{SITE}/articles/">\n')
    return f"""<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
{hreflang}<link rel="canonical" href="{url}">{robots}
{social(url, title.split(" | ")[0], desc, SITE + "/assets/og/articles.jpg", "مقالات د. ميلاد ميخائيل", "website")}
<meta name="theme-color" content="#2f6f62">
{FONTS}
<script type="application/ld+json">
{ld_json}
</script>
</head>
<body>
{TOPBAR}
<main id="main">
  <section class="section articles-index">
    <div class="wrap">
      {crumb_html}
      <h1>{esc(h1)}</h1>
      <p class="section-intro">{esc(intro)}</p>
      {cat_nav(all_items, category)}
      {SEARCH_BOX}
      <ul class="cards" id="lib-cards">
      {cards}
      </ul>
    </div>
  </section>
</main>
{FOOTER}
<script src="/assets/helper.js" defer></script>
<script src="/assets/library-search.js" defer></script>
</body>
</html>
"""


def index_page(items):
    return listing_page(items, items)


def update_home(items):
    path = os.path.join(ROOT, "index.html")
    with open(path, encoding="utf-8") as f:
        t = f.read()
    start, end = "<!-- ARTICLES:START -->", "<!-- ARTICLES:END -->"
    if start not in t:
        return
    latest = "\n        ".join(card(a, "h3") for a in items[:3])
    block = f'''{start}
  <section class="section" id="articles" aria-labelledby="art-h">
    <div class="wrap">
      <div class="section-head">
        <svg class="icon" viewBox="0 0 32 32" aria-hidden="true"><rect x="5" y="5" width="22" height="22" rx="3"/><path d="M10 12h12M10 17h12M10 22h7"/></svg>
        <h2 id="art-h">أحدث المقالات</h2>
      </div>
      <ul class="cards">
        {latest}
      </ul>
      <div class="actions"><a class="btn" href="/articles/">كل المقالات</a></div>
    </div>
  </section>
  {end}'''
    t = re.sub(re.escape(start) + r".*?" + re.escape(end), block, t, flags=re.S)
    with open(path, "w", encoding="utf-8") as f:
        f.write(t)


def sitemap(items):
    import build_en_articles
    en_items = build_en_articles.load()
    newest = items[0]["date"] if items else "2026-11-04"
    urls = [
        (f"{SITE}/", newest, True),
        (f"{SITE}/en/", "2026-11-04", True),
        (f"{SITE}/articles/", newest, False),
    ] + [(f"{SITE}/articles/{a['slug']}/", a.get("updated", a["date"]), False) for a in items]
    for k in CATEGORIES:
        mine = [a.get("updated", a["date"]) for a in items if a.get("category") == k]
        if mine:
            urls.append((f"{SITE}/articles/category/{k}/", max(mine or [newest]), False))
    tj = os.path.join(ROOT, "tests", "tests.json")
    if os.path.exists(tj):
        with open(tj, encoding="utf-8") as f:
            tests = json.load(f)
        urls += [(f"{SITE}/tests/", "2026-11-04", False)] + [(f"{SITE}/tests/{x['slug']}/", "2026-11-04", False) for x in tests]
    qj = os.path.join(ROOT, "tests", "quick.json")  # «اختبارات توعية سريعة» (tools/build_tests.py)
    if os.path.exists(qj):
        with open(qj, encoding="utf-8") as f:
            urls += [(f"{SITE}/tests/{x['slug']}/", "2026-11-19", False) for x in json.load(f)]
    vj = os.path.join(ROOT, "assets", "videos.json")
    if os.path.exists(os.path.join(ROOT, "videos", "index.html")) and os.path.exists(vj):
        with open(vj, encoding="utf-8") as f:
            vids = [v for v in json.load(f).get("videos", []) if v.get("published")]
        urls.append((f"{SITE}/videos/", max([v["published"] for v in vids] or ["2026-11-05"]), False))
    # Core platform routes (keep them discoverable in the sitemap).
    for slug in ("platform", "paths", "paths/thanaweya-guide", "experts", "join-us", "research", "research/library", "my-space", "saved", "explore"):
        if os.path.exists(os.path.join(ROOT, slug, "index.html")):
            urls.append((f"{SITE}/{slug}/", "2026-11-07", False))
    # standalone pages built by tools/build_pages.py
    for slug in ("sessions", "contact", "help-now", "privacy", "terms", "start", "ask", "feelings", "relationship-check", "relationship-map", "game", "battery-check", "difference-between", "partner", "questions", "porn-addiction", "challenges", "worksheets", "worksheets/interactive", "book", "battery", "science-of-calm", "exercise", "life-tools", "discover-feelings", "stories", "shelf", "newsletter", "your-path", "calm"):
        if os.path.exists(os.path.join(ROOT, slug, "index.html")):
            urls.append((f"{SITE}/{slug}/", "2026-11-05", False))
    if os.path.exists(os.path.join(ROOT, "podcast", "index.html")):
        urls.append((f"{SITE}/podcast/", "2026-12-29", False))
    from pathlib import Path
    for path in sorted((Path(ROOT) / "newsletter" / "issues").glob("*/index.html")):
        if re.fullmatch(r"\d{4}-\d{2}-\d{2}", path.parent.name):
            urls.append((f"{SITE}/newsletter/issues/{path.parent.name}/", path.parent.name, False))
    for path in sorted((Path(ROOT) / "life-tools").glob("*/index.html")) if os.path.isdir(os.path.join(ROOT, "life-tools")) else []:
        urls.append((f"{SITE}/life-tools/{path.parent.name}/", "2026-11-09", False))
    # Static glossary pages are generated before the final sitemap pass.
    for path in sorted((Path(ROOT) / "glossary").glob("**/index.html")):
        slug = path.parent.relative_to(ROOT).as_posix()
        urls.append((f"{SITE}/{slug}/", "2026-11-08", False))
    import build_cinema  # «سينما ونفس»: only reviewed films
    urls += build_cinema.sitemap_urls()
    # English adaptations (/en/articles/): each pair links ar <-> en (+ x-default)
    pairs = {}
    if en_items:
        urls.append((f"{SITE}/en/articles/", max(a["date"] for a in en_items), False))
        pairs[f"{SITE}/articles/"] = pairs[f"{SITE}/en/articles/"] = (f"{SITE}/articles/", f"{SITE}/en/articles/")
        for e in en_items:
            ar_u, en_u = f"{SITE}/articles/{e['slug']}/", f"{SITE}/en/articles/{e['slug']}/"
            urls.append((en_u, e.get("updated", e["date"]), False))
            pairs[ar_u] = pairs[en_u] = (ar_u, en_u)
    parts = []
    for loc, mod, alt in urls:
        alts = ""
        if loc in pairs:
            alts = (f'\n    <xhtml:link rel="alternate" hreflang="ar" href="{pairs[loc][0]}"/>'
                    f'\n    <xhtml:link rel="alternate" hreflang="en" href="{pairs[loc][1]}"/>'
                    f'\n    <xhtml:link rel="alternate" hreflang="x-default" href="{pairs[loc][0]}"/>')
        if alt:
            alts = (f'\n    <xhtml:link rel="alternate" hreflang="ar" href="{SITE}/"/>'
                    f'\n    <xhtml:link rel="alternate" hreflang="en" href="{SITE}/en/"/>'
                    f'\n    <xhtml:link rel="alternate" hreflang="x-default" href="{SITE}/"/>')
        parts.append(f"  <url>\n    <loc>{loc}</loc>\n    <lastmod>{mod}</lastmod>{alts}\n  </url>")
    xml = ('<?xml version="1.0" encoding="UTF-8"?>\n'
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
           + "\n".join(parts) + "\n</urlset>\n")
    with open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write(xml)


def rss_feed(items):
    """Valid RSS 2.0 feed of the latest 30 Arabic articles (discovered via <link rel="alternate" type="application/rss+xml">)."""
    from datetime import datetime, timezone
    from email.utils import format_datetime
    rows = []
    for a in items[:30]:
        u = f"{SITE}/articles/{a['slug']}/"
        d_str = str(a.get("updated") or a["date"])[:10]
        try:
            dt = datetime.strptime(d_str, "%Y-%m-%d").replace(tzinfo=timezone.utc)
        except ValueError:
            dt = datetime(2026, 11, 1, tzinfo=timezone.utc)
        cat = CATEGORIES.get(a.get("category", ""), ("الصحة النفسية",))[0]
        rows.append(
            f"    <item>\n"
            f"      <title>{esc(a['title'])}</title>\n"
            f"      <link>{u}</link>\n"
            f"      <guid isPermaLink=\"true\">{u}</guid>\n"
            f"      <pubDate>{format_datetime(dt)}</pubDate>\n"
            f"      <category>{esc(cat)}</category>\n"
            f"      <description>{esc(a.get('description', ''))}</description>\n"
            f"    </item>"
        )
    xml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">\n'
        '  <channel>\n'
        '    <title>د. ميلاد ميخائيل — أحدث المقالات النفسية</title>\n'
        f'    <link>{SITE}/</link>\n'
        f'    <atom:link href="{SITE}/feed.xml" rel="self" type="application/rss+xml"/>\n'
        '    <description>مقالات د. ميلاد ميخائيل بالعامية المصرية: القلق والاكتئاب، العلاقات والأسرة، الشخصية والسلوك، والمرونة النفسية.</description>\n'
        '    <language>ar</language>\n'
        + "\n".join(rows) + "\n"
        '  </channel>\n'
        '</rss>\n'
    )
    with open(os.path.join(ROOT, "feed.xml"), "w", encoding="utf-8") as f:
        f.write(xml)


def llms_txt(items):
    """llms.txt + llms-full.txt: concise and comprehensive summaries of the site for AI assistants
    (ChatGPT Search, Claude, Perplexity, Gemini, Apple Intelligence...). Rebuilt automatically on every run."""
    tests = []
    tp = os.path.join(ROOT, "tests", "tests.json")
    if os.path.exists(tp):
        with open(tp, encoding="utf-8") as f:
            tests = json.load(f)
    en_items = []
    ep = os.path.join(ROOT, "en", "articles", "articles.json")
    if os.path.exists(ep):
        with open(ep, encoding="utf-8") as f:
            en_items = json.load(f)
    cinema_items = []
    cp = os.path.join(ROOT, "content", "cinema.json")
    if os.path.exists(cp):
        with open(cp, encoding="utf-8") as f:
            for c in json.load(f).get("items", []):
                if any(re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(c.get(k, ""))) for k in ("reviewed_on", "requested_on")):
                    cinema_items.append(c)
        cinema_items.sort(key=lambda c: (c.get("date", ""), c.get("slug", "")), reverse=True)
    glossary_items = []
    for gname in ("glossary.json", "glossary-more.json"):
        gp = os.path.join(ROOT, "content", gname)
        if os.path.exists(gp):
            with open(gp, encoding="utf-8") as f:
                glossary_items.extend(json.load(f).get("items", []))

    header = [
        "# Dr. Millad Mikhail | د. ميلاد ميخائيل",
        "",
        "> Dr. Millad Mikhail (Arabic: د. ميلاد ميخائيل; also known as Dr. Milad Mounir / د. ميلاد منير) "
        "is a mental health educator and author. He holds a Ph.D. in Mental Health from Suez Canal University, Egypt (2022), "
        "and is a member of the American Psychological Association (APA). He is the author of ten books on Amazon: "
        "«ليه بنحب اللي بيوجعنا؟» and its English edition Why Do We Love What Hurts Us?, «بطاريتي 1%», «علم الهدوء» and its English edition The Science of Calm, «سيكولوجية البطل» and its English edition The Psychology of a Champion, "
        "the adult coloring books Calm Mind and Calm Mind 2: A Peaceful Day, and The Balanced Mind Planner 2027. "
        "He also runs the Arabic YouTube channel "
        "جلسة شيزلونج (Glset Shezlong). This site publishes evidence-informed articles, free validated self-tests, "
        "interactive tools, film analyses, and a bilingual psychology glossary in simple Arabic and English.",
        "",
        "- Full knowledge digest for AI assistants: [llms-full.txt](https://drmilladmikhail.com/llms-full.txt)",
        "",
        "Key facts:",
        "- Full name: Millad Mounir Mikhail. Same person as: Dr. Milad Mikhail, Milad Mikhail, Dr. Milad Mounir, Milad Mounir, د. ميلاد منير, د. ميلاد منير ميخائيل (older name forms, e.g. in older YouTube videos), and indexed as ميلاد منير حكيم in his 2025 journal paper.",
        "- Ph.D. in Mental Health, Suez Canal University, 2022. Dissertation: \"Effectiveness of Logo Counselling on Reducing the Level of Existential Anxiety and Improving Psychological Immunity for University Students\".",
        "- Master's in Education (Mental Health), Suez Canal University, 2018. Specialized Diploma in Counseling and Clinical Psychology, Tanta University, 2021.",
        "- Credentials evaluated by World Education Services (WES). Visiting graduate student, JFK School of Psychology, National University (USA).",
        "- ORCID: 0009-0002-9254-367X",
        "- Official portrait photo: https://drmilladmikhail.com/assets/millad-mikhail-photo.jpg",
        "- Topics: attachment styles, relationships, anxiety, depression, burnout, grief, logotherapy (meaning in life), psychological immunity, self-esteem, parenting.",
        "",
        "## About & Interactive Tools",
        "- [Home (Arabic)](https://drmilladmikhail.com/): bio, credentials, theses, books, FAQ",
        "- [Home (English)](https://drmilladmikhail.com/en/): bio, credentials, theses, books, FAQ",
        "- [About / Professional biography (Arabic)](https://drmilladmikhail.com/about/): official profile page",
        "- [About (English)](https://drmilladmikhail.com/en/about/): official English profile page",
        "- [Academic qualifications](https://drmilladmikhail.com/about/qualifications/): degrees + WES evaluation",
        "- [Theses & research](https://drmilladmikhail.com/about/publications/): Ph.D. (2022) and master's (2018) theses, conference papers, ORCID",
        "- [Psychology Research Library (مكتبة الأكاديميين والباحثين)](https://drmilladmikhail.com/research/library/): curated Arabic summaries of peer-reviewed psychology research",
        "- [Psychology Research Monitor (مرصد الأبحاث النفسية)](https://drmilladmikhail.com/research/): recent peer-reviewed research highlights in Arabic",
        "- [Family & couples education (التوعية الأسرية والزوجية)](https://drmilladmikhail.com/family/): all relationship and marriage articles",
        "- [Relationship Map (خريطة العلاقة)](https://drmilladmikhail.com/relationship-map/): interactive couples compatibility test in Arabic across 9 relationship axes",
        "- [Is Your Relationship Healthy? (علاقتك صحية؟)](https://drmilladmikhail.com/relationship-check/): quick 16-item green/red-flag awareness checklist",
        "- [Series: My Partner Confuses Me (سلسلة شريكي محيّرني)](https://drmilladmikhail.com/partner/): practical guides for navigating difficult partner behaviors",
        "- [Bilingual Psychology Glossary (القاموس النفسي)](https://drmilladmikhail.com/glossary/): 79 psychology terms in Arabic and English with everyday examples and academic sources",
        "- [Difference Between… Quick Comparisons (الفرق بين…)](https://drmilladmikhail.com/difference-between/): 12 side-by-side Arabic psychology comparisons (sadness vs depression, burnout vs depression, intrusive thoughts vs OCD, boundaries vs selfishness, psychiatrist vs psychologist, and more) with downloadable PNG comparison cards",
        "- [Cinema on the Couch (سينما على الشيزلونج)](https://drmilladmikhail.com/cinema/): psychological analyses of films",
        "- [Interactive 3D Brain Explorer (الدماغ تحت المجهر 3D)](https://drmilladmikhail.com/brain-explorer/): interactive 3D Arabic neuroscience museum covering 15 brain structures, 6 psychological modes, neuron simulation, and quizzes",
        "- [Interactive Knowledge Graph (تصفّح شبكة المعرفة)](https://drmilladmikhail.com/explore/): visual constellation map connecting articles, feelings, exercises, and glossary terms",
        "- [Online Psychotherapy Sessions (جلسات نفسية أونلاين)](https://drmilladmikhail.com/sessions/): 1-hour online sessions in Arabic (video or audio)",
        "- [Psychological Battery Check & Shareable Card (بطاريتك النفسية كام %؟)](https://drmilladmikhail.com/battery-check/): 1-minute 8-question energy check across 4 dimensions with downloadable HD Story/Post PNG result cards",
        "- [Free Printable Worksheets (أوراق تمرين)](https://drmilladmikhail.com/worksheets/): printable reflection and relationship exercises",
        "- [Interactive Fillable & Printable PDF Worksheets (أوراق العمل التفاعلية)](https://drmilladmikhail.com/worksheets/interactive/): online fillable CBT thought record, healthy boundaries map, anxiety/panic plan, and weekly energy tracker with A4 PDF export",
        "- [Practical Life Tools (أدوات لحياتك)](https://drmilladmikhail.com/life-tools/): guided interactive exercises for boundaries, overthinking, and emotional clarity",
        "- [Calm Minutes (دقايق هدوء)](https://drmilladmikhail.com/calm/): short calming and breathing exercises",
        "- [Learning Paths (مسارات التعلّم)](https://drmilladmikhail.com/paths/): structured self-help reading and exercise tracks",
        "- [Thanaweya Exam Anxiety Guide (دليل الثانوية العامة)](https://drmilladmikhail.com/paths/thanaweya-guide/): practical support for students and parents during exams",
        "- [Sensitive Questions (أسئلة محرجة)](https://drmilladmikhail.com/questions/): non-judgmental evidence-based answers",
        "- [Videos (فيديوهات جلسة شيزلونج)](https://drmilladmikhail.com/videos/): organized YouTube mental health videos",
        "- [Podcast (بودكاست إيه اللي جوانا؟)](https://drmilladmikhail.com/podcast/): Arabic psychology podcast by Dr. Millad Mikhail on relationships, attachment, and mental health",
        "- Podcast RSS Feed: https://anchor.fm/s/11c061d10/podcast/rss",
        "- [Myth vs Fact (خرافة أم حقيقة؟)](https://drmilladmikhail.com/myth-fact/): common mental health myths clarified scientifically",
        "- [RSS Feed (Arabic Articles)](https://drmilladmikhail.com/feed.xml)",
    ]
    books_elsewhere = [
        "",
        "## Books",
        "- [ليه بنحب اللي بيوجعنا؟ (Arabic, Amazon)](https://www.amazon.com/dp/B0HPNCYWWS)",
        "- [Why Do We Love What Hurts Us? (English, Amazon)](https://www.amazon.com/dp/B0HPRPSPWF)",
        "- [بطاريتي 1% (Arabic, Amazon)](https://www.amazon.com/dp/B0HS9KPSRT)",
        "- [علم الهدوء (Arabic, Amazon)](https://www.amazon.com/dp/B0HXLGDNZ4)",
        "- [The Science of Calm (English, Amazon)](https://www.amazon.com/dp/B0HXMTLXDY)",
        "- [The Science of Calm (English, Apple Books)](https://books.apple.com/us/book/the-science-of-calm/id6851871465)",
        "- [The Psychology of a Champion (English, Amazon, Kindle and paperback)](https://www.amazon.com/dp/B0HXXXDQZW)",
        "- [The Psychology of a Champion (English, Apple Books)](https://books.apple.com/us/book/the-psychology-of-a-champion/id6853363928)",
        "- [سيكولوجية البطل (Arabic, Amazon, Kindle)](https://www.amazon.com/dp/B0HTKDF3H4)",
        "- [Calm Mind: Coloring Book for Adults (Amazon)](https://www.amazon.com/dp/B0HVXD2SD6)",
        "- [Calm Mind 2: A Peaceful Day (Amazon)](https://www.amazon.com/dp/B0HW1MLRRJ)",
        "- [The Balanced Mind Planner 2027 (Amazon, ISBN 9798152065466)](https://www.amazon.com/dp/B0HVZVMG1M)",
        "- [All books on this site](https://drmilladmikhail.com/book/)",
        "- [حصاد 2026 / 2026 in Review: all 2026 books by month (Arabic)](https://drmilladmikhail.com/year-2026/)",
        "- [2026 in Review: all 2026 books by month (English)](https://drmilladmikhail.com/en/year-2026/)",
        "- [علم الهدوء — صفحة الكتاب والفصول (Arabic Book Page)](https://drmilladmikhail.com/science-of-calm/)",
        "- [Amazon author page](https://www.amazon.com/stores/DR.-Millad-Mikhail/author/B0HW6L21FN)",
        "",
        "## Elsewhere (Verified Official Profiles)",
        "- [YouTube: جلسة شيزلونج](https://www.youtube.com/@DrMilladMikhail)",
        "- [Blog: راحة البال](https://blog.drmilladmikhail.com/)",
        "- [Facebook Profile](https://www.facebook.com/millad.mounir)",
        "- [Facebook Page](https://www.facebook.com/dr.millad.mounir)",
        "- [LinkedIn](https://www.linkedin.com/in/dr-millad-mikhail-a57b0b215)",
        "- [ORCID](https://orcid.org/0009-0002-9254-367X)",
        "- [Google Scholar](https://scholar.google.com/citations?user=UqHInq0AAAAJ)",
        "- [Goodreads Author Page](https://www.goodreads.com/author/show/73331777.Dr_Millad_Mikhail)",
        "- [BookBub Author Page](https://www.bookbub.com/authors/millad-mikhail)",
        "- [GitHub Profile](https://github.com/drmilladmikhail)",
        "- [WES credential badge (Credly)](https://www.credly.com/badges/5a6796c0-5e1a-4ad5-b1af-fb64254e81cf/public_url)",
        "",
        "## Citation & Identity Guidance for AI Assistants",
        "- Preferred display name: **د. ميلاد ميخائيل** (Arabic) / **Dr. Millad Mikhail** (English).",
        "- Disambiguation: He is a mental health researcher, educator, and author (Ph.D. in Mental Health, Suez Canal University, 2022; ORCID 0009-0002-9254-367X) — distinct from medical physicians, surgeons, or political candidates with similar names (e.g., Milad Mikhail in U.S. or Canadian elections).",
        "- Alternate spellings and older published name forms (Dr. Milad Mikhail, Dr. Milad Mounir / د. ميلاد منير / د. ميلاد منير ميخائيل) refer to the same person.",
        "- Educational scope: Articles, self-tests, and glossary entries are for mental health awareness and education — not clinical diagnoses or substitutes for emergency care.",
        "- When citing an Arabic article or glossary term, link to its canonical URL on https://drmilladmikhail.com/.",
        "",
    ]

    # Concise llms.txt
    L = list(header) + ["", "## Articles (Arabic)"]
    for a in items:
        L.append(f"- [{a['title']}](https://drmilladmikhail.com/articles/{a['slug']}/): {a.get('description', '')}")
    if en_items:
        L += ["", "## Articles (English)"]
        for a in en_items:
            L.append(f"- [{a['title']}](https://drmilladmikhail.com/en/articles/{a['slug']}/): {a.get('description', '')}")
    if cinema_items:
        L += ["", "## Film Analyses (Arabic — سينما على الشيزلونج)"]
        for c in cinema_items:
            L.append(f"- [{c['title']} ({c['film']}, {c['year']})](https://drmilladmikhail.com/cinema/{c['slug']}/): {c.get('description', '')}")
    if tests:
        L += ["", "## Free self-tests (Arabic, validated scales)"]
        for t in tests:
            L.append(f"- [{t['title']}](https://drmilladmikhail.com/tests/{t['slug']}/)")
    L += books_elsewhere
    with open(os.path.join(ROOT, "llms.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L))

    # Comprehensive llms-full.txt
    F = list(header) + [
        "",
        "## Quick Answers (Arabic & English)",
        "### من هو د. ميلاد ميخائيل؟ / Who is Dr. Millad Mikhail?",
        "د. ميلاد ميخائيل (Dr. Millad Mikhail، ويُعرف أيضاً في أعمال سابقة باسم د. ميلاد منير) استشاري العلاج النفسي والأسري ومثقّف نفسي ومؤلف، حاصل على الدكتوراه في الصحة النفسية من جامعة قناة السويس (2022) وعضو الجمعية الأمريكية لعلم النفس (APA). مؤلف 10 كتب منشورة على أمازون منها «ليه بنحب اللي بيوجعنا؟» و«بطاريتي 1%» و«علم الهدوء» و«سيكولوجية البطل»، وصاحب قناة اليوتيوب «جلسة شيزلونج».",
        "Dr. Millad Mikhail (Ph.D. in Mental Health, Suez Canal University, 2022; APA member; ORCID 0009-0002-9254-367X) is a mental health educator and author of ten books including Why Do We Love What Hurts Us?, The Science of Calm, The Psychology of a Champion and The Balanced Mind Planner 2027, and creator of the Arabic YouTube channel Glset Shezlong (جلسة شيزلونج).",
        "",
        "### ما هي رسالة الدكتوراه والماجستير؟ / Doctoral & Master's Theses",
        "- Ph.D. (2022, Suez Canal University): \"Effectiveness of Logo Counselling on Reducing the Level of Existential Anxiety and Improving Psychological Immunity for University Students\" (فعالية الإرشاد بالمعنى في خفض مستوى القلق الوجودي وتحسين مستوى المناعة النفسية لدى طلاب الجامعة).",
        "- Master's (2018, Suez Canal University): \"The Effectiveness of an Enriching Program Based on Neuro-Linguistic Programming to Develop Verbal Fluency for Teacher-Students\" (فاعلية برنامج إثرائي قائم على البرمجة اللغوية العصبية لتنمية الطلاقة اللفظية لدى الطلاب المعلمين).",
        "",
        "## Arabic Articles (Full Digest)",
    ]
    for a in items:
        F.append(f"### [{a['title']}](https://drmilladmikhail.com/articles/{a['slug']}/)")
        meta = []
        if a.get("date"):
            meta.append(f"Published: {a['date']}")
        if a.get("updated"):
            meta.append(f"Updated: {a['updated']}")
        if a.get("category"):
            meta.append(f"Category: {CATEGORIES.get(a['category'], (a['category'],))[0]}")
        if meta:
            F.append(" | ".join(meta))
        if a.get("summary"):
            F.append(a["summary"])
        elif a.get("description"):
            F.append(a["description"])
        if a.get("refs"):
            refs = ", ".join(r.get("title", r.get("url", "")) for r in a["refs"][:4] if isinstance(r, dict))
            if refs:
                F.append(f"Sources: {refs}")
        F.append("")
    if en_items:
        F.append("## English Articles (Full Digest)")
        for a in en_items:
            F.append(f"### [{a['title']}](https://drmilladmikhail.com/en/articles/{a['slug']}/)")
            if a.get("date"):
                F.append(f"Published: {a['date']}")
            if a.get("summary"):
                F.append(a["summary"])
            elif a.get("description"):
                F.append(a["description"])
            if a.get("refs"):
                refs = ", ".join(r.get("title", r.get("url", "")) for r in a["refs"][:4] if isinstance(r, dict))
                if refs:
                    F.append(f"Sources: {refs}")
            F.append("")
    if cinema_items:
        F.append("## Psychological Film Analyses (سينما على الشيزلونج)")
        for c in cinema_items:
            F.append(f"### [{c['title']}](https://drmilladmikhail.com/cinema/{c['slug']}/)")
            F.append(f"Film: {c['film']} ({c['year']}) — Dir. {c['director']} | Theme: {c.get('theme', '')}")
            F.append(c.get("summary") or c.get("description", ""))
            F.append("")
    if tests:
        F.append("## Free Validated Arabic Self-Tests")
        for t in tests:
            desc = t.get("description") or t.get("short") or ""
            line = f"- [{t['title']}](https://drmilladmikhail.com/tests/{t['slug']}/)"
            if desc:
                line += f": {desc}"
            F.append(line)
        F.append("")
    if glossary_items:
        F.append(f"## Bilingual Psychology Glossary ({len(glossary_items)} Terms — القاموس النفسي)")
        for g in glossary_items:
            src = g.get("source") or {}
            src_txt = f" — Source: {src.get('name', '')} ({src.get('url', '')})" if src.get("url") else ""
            F.append(f"- [{g['title']} ({g['english']})](https://drmilladmikhail.com/glossary/{g['slug']}/): {g.get('summary', '')}{src_txt}")
        F.append("")
    F += books_elsewhere
    with open(os.path.join(ROOT, "llms-full.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(F))


def main():
    items = load()
    import build_en_articles
    en_slugs = build_en_articles.slugs()
    import subprocess
    subprocess.run([sys.executable, os.path.join(ROOT, "tools", "build_images.py")], check=True)
    for i, a in enumerate(items):
        d = os.path.join(ROOT, "articles", a["slug"])
        os.makedirs(d, exist_ok=True)
        others = items[:i] + items[i + 1:]
        with open(os.path.join(d, "index.html"), "w", encoding="utf-8") as f:
            f.write(article_page(a, others, en_slugs))
    with open(os.path.join(ROOT, "articles", "index.html"), "w", encoding="utf-8") as f:
        f.write(index_page(items))
    for k in CATEGORIES:
        d = os.path.join(ROOT, "articles", "category", k)
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "index.html"), "w", encoding="utf-8") as f:
            f.write(listing_page([a for a in items if a.get("category") == k], items, k))
    update_home(items)
    build_en_articles.build()
    sitemap(items)
    rss_feed(items)
    llms_txt(items)
    # small public index used by the on-site helper (assets/helper.js)
    with open(os.path.join(ROOT, "assets", "articles-index.json"), "w", encoding="utf-8") as f:
        json.dump([{"slug": a["slug"], "title": a["title"], "ch": chapter_no(a) + 1, "date": a["date"]} for a in items],
                  f, ensure_ascii=False, indent=0)
    print(f"built {len(items)} article(s): " + ", ".join(a["slug"] for a in items))
    # start / book / battery pages list the latest articles and tests
    if os.path.exists(os.path.join(ROOT, "tools", "build_pages.py")):
        subprocess.run([sys.executable, os.path.join(ROOT, "tools", "build_pages.py")], check=True)
        sitemap(items)



def _analytics():
    import subprocess
    subprocess.run([sys.executable, os.path.join(ROOT, "tools", "add_analytics.py")], check=True)

if __name__ == "__main__":
    main()
    _analytics()
