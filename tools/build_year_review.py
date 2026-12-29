#!/usr/bin/env python3
"""«حصاد 2026» — Dr. Millad Mikhail's year in books (2026-12-27, his request).

  year-2026/index.html     Arabic page
  en/year-2026/index.html  English page (header/footer taken from /en/, like /en/about/)

Books in release order. Months come from the KDP "now live / published" mails;
ASINs and covers are the same ones used on /book/ and in books_ld.py.
Called by build_pages.main(). Also writes assets/og/year-2026.jpg (covers only, no people).
"""
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://drmilladmikhail.com"
AMZ = "https://www.amazon.com/dp/"
AUTHOR_PAGE = "https://www.amazon.com/stores/DR.-Millad-Mikhail/author/B0HW6L21FN"
AR_CHAMPION_BUY = AMZ + "B0HTKDF3H4"  # from the Amazon link he sent (Dec 28)

# (month, id, cover, (w, h), ar_title, en_title, lang, ar_line, en_line, [(ar_label, en_label, url)], page)
BOOKS = [
    ("10", "love-ar", "love-cover-ar", (480, 768), "ليه بنحب اللي بيوجعنا؟", "Why Do We Love What Hurts Us? (Arabic)", "ar",
     "دليل عملي تفهم بيه نمط تعلقك، وليه بتتشد لعلاقات بتوجعك، وإزاي تختار شريك حياتك صح.",
     "A practical guide to your attachment style, why we're drawn to relationships that hurt, and how to choose a partner well.",
     [("Kindle", "Kindle", AMZ + "B0HPNCYWWS")], None),
    ("10", "love-en", "love-cover-en", (480, 768), "Why Do We Love What Hurts Us?", "Why Do We Love What Hurts Us?", "en",
     "النسخة الإنجليزي من نفس الكتاب، Kindle وورقي.",
     "The English edition of the same book, in Kindle and paperback.",
     [("Kindle", "Kindle", AMZ + "B0HPRPSPWF"), ("ورقي", "Paperback", AMZ + "B0HPSQM1CV")], None),
    ("11", "battery", "battery-cover", (480, 720), "بطاريتي 1%", "My Battery Is at 1% (Arabic)", "ar",
     "إزاي تشحن نفسك من جديد وتلاقي معنى لحياتك، في الأيام اللي بتحس فيها إن طاقتك خلصت.",
     "How to recharge and find meaning again on the days when you feel completely drained.",
     [("Kindle", "Kindle", AMZ + "B0HS9KPSRT")], "/battery/"),
    ("12", "calm-mind", "calm-mind-cover", (480, 627), "Calm Mind", "Calm Mind", "en",
     "كتاب تلوين للكبار: 60 رسمة هادية، وعلى كل صفحة جملة تفكّرك تاخد نفس.",
     "An adult coloring book: 60 calm designs, each with a short line that reminds you to breathe.",
     [("ورقي", "Paperback", AMZ + "B0HVXD2SD6")], None),
    ("12", "planner-2027", "planner-2027-cover", (480, 720), "The Balanced Mind Planner 2027", "The Balanced Mind Planner 2027", "en",
     "أجندة 2027 للتوازن النفسي: مزاجك ونومك كل يوم، وتمرين قصير كل أسبوع.",
     "A 2027 planner for mental well-being: daily mood and sleep, and a short practice every week.",
     [("ورقي", "Paperback", AMZ + "B0HVZVMG1M")], None),
    ("12", "calm-mind-2", "calm-mind-2-cover", (480, 621), "Calm Mind 2: A Peaceful Day", "Calm Mind 2: A Peaceful Day", "en",
     "الكتاب التاني في سلسلة Calm Mind: يوم كامل هادي في 60 رسمة جديدة.",
     "Book 2 of the Calm Mind series: one calm day in 60 new designs.",
     [("ورقي", "Paperback", AMZ + "B0HW1MLRRJ")], None),
    ("12", "science-of-calm", "science-of-calm-cover", (480, 766), "علم الهدوء", "The Science of Calm (Arabic)", "ar",
     "إزاي تفهم عقلك وتنظّم مشاعرك وترجع لهدوئك وقت القلق، ومعاه خطة 30 يوم.",
     "Understanding your mind, managing your emotions and finding calm again, with a 30-day plan.",
     [("Kindle", "Kindle", AMZ + "B0HXLGDNZ4")], "/science-of-calm/"),
    ("12", "science-of-calm-en", "science-of-calm-cover-en", (480, 766), "The Science of Calm", "The Science of Calm", "en",
     "النسخة الإنجليزي من «علم الهدوء».",
     "The English edition of «علم الهدوء».",
     [("Kindle", "Kindle", AMZ + "B0HXMTLXDY"), ("Apple Books", "Apple Books", "https://books.apple.com/us/book/the-science-of-calm/id6851871465")], None),
    ("12", "psychology-of-a-champion", "psychology-of-a-champion-cover", (480, 720), "The Psychology of a Champion", "The Psychology of a Champion", "en",
     "7 مهارات يومية للصلابة النفسية والتركيز والمرونة، وخطة 30 يوم.",
     "7 everyday skills for mental toughness, focus and resilience, with a 30-day playbook.",
     [("Kindle", "Kindle", AMZ + "B0HXXXDQZW"), ("ورقي", "Paperback", AMZ + "B0HXV3LM1D"),
      ("Apple Books", "Apple Books", "https://books.apple.com/us/book/the-psychology-of-a-champion/id6853363928")], None),
    # Arabic edition: KDP "now live" mail Dec 27 2026; Amazon link from his own message (Dec 28).
    ("12", "psychology-of-a-champion-ar", "psychology-of-a-champion-ar-cover", (480, 720), "سيكولوجية البطل",
     "The Psychology of a Champion (Arabic)", "ar",
     "النسخة العربي من The Psychology of a Champion، مكتوبة بالعامية المصرية: 7 مهارات يومية للصلابة النفسية والتركيز.",
     "The Arabic edition of The Psychology of a Champion, written in Egyptian Arabic: 7 everyday skills for mental toughness and focus.",
     [("Kindle", "Kindle", AR_CHAMPION_BUY)], None),
]
BTN = {"Kindle": ("اشتري نسخة Kindle", "Get the Kindle edition"), "Paperback": ("اشتري النسخة الورقي", "Get the paperback"),
       "Apple Books": ("اقراه على Apple Books", "Read on Apple Books")}
MONTHS = {"10": ("أكتوبر", "October"), "11": ("نوفمبر", "November"), "12": ("ديسمبر", "December")}


def esc(s):
    return (s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;"))


def stats():
    n = len(BOOKS)
    ar = sum(1 for b in BOOKS if b[6] == "ar")
    kindle = sum(1 for b in BOOKS for l in b[9] if l[1] == "Kindle")
    paper = sum(1 for b in BOOKS for l in b[9] if l[1] == "Paperback")
    return n, ar, n - ar, kindle, paper


CSS = """<style>
.yr-stats{list-style:none;margin:28px 0 0;padding:0;display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:12px}
.yr-stats li{padding:18px 14px;border:1px solid var(--line);border-radius:14px;background:var(--surface);text-align:center}
.yr-stats b{display:block;font-size:34px;line-height:1.2;color:var(--eucalyptus);font-variant-numeric:lining-nums}
.yr-stats span{color:var(--muted);font-size:15px}
.yr-month{margin:44px 0 14px;font-family:var(--display);font-size:clamp(22px,3vw,28px)}
.yr-month small{margin-inline-start:10px;color:var(--muted);font-size:15px;font-weight:400}
.yr-grid{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,320px),1fr));gap:16px}
.yr-card{display:grid;grid-template-columns:92px 1fr;gap:16px;align-items:start;padding:16px;border:1px solid var(--line);border-radius:16px;background:var(--surface);height:100%;box-sizing:border-box}
.yr-card img{display:block;width:100%;height:auto;border-radius:4px;box-shadow:0 8px 20px rgba(24,35,58,.22)}
.yr-card h3{margin:0 0 4px;font-size:18px;line-height:1.45}
.yr-card .yr-meta{margin:0 0 6px;color:var(--eucalyptus);font-size:14px;font-weight:600}
.yr-card p{margin:0 0 10px;font-size:15.5px;line-height:1.7}
.yr-card .actions{margin-top:0;gap:8px}
.yr-card .btn{min-height:36px;padding:4px 12px;font-size:14px}
.yr-thanks{margin:44px 0 0;padding:22px;border-radius:16px;background:var(--mist)}
.yr-thanks p{margin:0 0 8px}
</style>"""


def cover(b, alt):
    _, _, name, (w, h) = b[:4]
    return (f'<picture><source srcset="/assets/{name}.webp" type="image/webp">'
            f'<img src="/assets/{name}.jpg" width="{w}" height="{h}" alt="{esc(alt)}" loading="lazy" decoding="async"></picture>')


def card(b, en):
    month, bid, _, _, ar_t, en_t, lang, ar_line, en_line, links, page = b
    title = en_t if en else ar_t
    if en and lang == "ar":
        h3 = f'<h3><span lang="ar" dir="rtl">«{esc(ar_t)}»</span></h3>'
        meta = f'Arabic · {" and ".join(l[1] for l in links)}'
    elif not en and lang == "en":
        h3 = f'<h3 lang="en" dir="ltr">{esc(en_t)}</h3>'
        meta = "بالإنجليزي · " + " و".join(l[0] for l in links)
    else:
        h3 = f'<h3>{esc(title)}</h3>'
        meta = ("بالعربي · " + " و".join(l[0] for l in links)) if not en else ("English · " + " and ".join(l[1] for l in links))
    btns = "".join(f'<a class="btn{" primary" if i == 0 else ""}" href="{u}" target="_blank" rel="noopener">'
                   f'{esc(BTN[en_l][1 if en else 0])}</a>' for i, (ar_l, en_l, u) in enumerate(links))
    if page and not en:
        btns += f'<a class="btn" href="{page}">اعرف أكتر</a>'
    alt = (f"Cover of {en_t}" if en else f"غلاف {'كتاب' if bid != 'planner-2027' else 'أجندة'} {ar_t}")
    line = en_line if en else ar_line
    return (f'<li id="{bid}"><article class="yr-card">{cover(b, alt)}<div>{h3}'
            f'<p class="yr-meta">{esc(meta)}</p><p>{esc(line)}</p><div class="actions">{btns}</div></div></article></li>')


def timeline(en):
    out = []
    for m in ("10", "11", "12"):
        items = [b for b in BOOKS if b[0] == m]
        name = MONTHS[m][1 if en else 0]
        count = (f"{len(items)} book{'s' if len(items) > 1 else ''}" if en else
                 ("كتاب واحد" if len(items) == 1 else ("كتابين" if len(items) == 2 else f"{len(items)} كتب")))
        out.append(f'<h2 class="yr-month">{name} 2026<small>{count}</small></h2>\n'
                   f'<ul class="yr-grid">{"".join(card(b, en) for b in items)}</ul>')
    return "\n".join(out)


def ld(lang, url, name, desc):
    import books_ld
    person = {"@id": f"{SITE}/#person", "@type": "Person", "name": "Dr. Millad Mikhail"}
    graph = books_ld.books(person)
    order = {b[1]: i for i, b in enumerate(BOOKS)}
    have = {g["@id"].split("#")[-1] for g in graph}
    for b in BOOKS:
        if b[1] not in have:
            graph.append({"@type": "Book", "@id": f"{SITE}/book/#{b[1]}", "name": b[4], "inLanguage": b[6],
                          "bookFormat": "https://schema.org/EBook", "author": person,
                          "image": f"{SITE}/assets/{b[2]}.jpg", "url": f"{SITE}/year-2026/#{b[1]}",
                          "sameAs": [b[9][0][2]], "datePublished": "2026-12-27"})
    graph = sorted([g for g in graph if g["@id"].split("#")[-1] in order], key=lambda g: order[g["@id"].split("#")[-1]])
    page = {"@type": "CollectionPage", "@id": url, "url": url, "name": name, "description": desc, "inLanguage": lang,
            "author": person, "datePublished": "2026-12-27",
            "mainEntity": {"@type": "ItemList", "numberOfItems": len(graph),
                           "itemListElement": [{"@type": "ListItem", "position": i + 1, "item": {"@id": g["@id"]}}
                                               for i, g in enumerate(graph)]}}
    return {"@context": "https://schema.org", "@graph": [page] + graph}


def ar_page(ba, page, write):
    n, ar, en_n, kindle, paper = stats()
    url = f"{SITE}/year-2026/"
    desc = (f"حصاد 2026: {n} كتب نزلت لـ د. ميلاد ميخائيل من أكتوبر لديسمبر، بالعربي والإنجليزي، "
            "عن الحب والتعلّق، والإرهاق والمعنى، والقلق والهدوء، والصلابة النفسية. كل الكتب بأغلفتها ولينكاتها على أمازون.")
    body = f'''  <section class="page-hero">
    <div class="wrap">
      <p class="kicker-g">حصاد السنة</p>
      <h1>حصاد 2026: {n} كتب في سنة واحدة</h1>
      <p class="lead">السنة دي كانت سنة الكتابة بالنسبة لي. من أكتوبر لديسمبر نزل لي {n} كتب بالعربي والإنجليزي: عن الحب والتعلّق، والإرهاق والبحث عن المعنى، والقلق والهدوء، والصلابة النفسية. كل كتاب فيهم محاولة إني أجاوب على سؤال بيشغلنا، بلغة بسيطة وتمارين تقدر تطبّقها في حياتك.</p>
      <ul class="yr-stats">
        <li><b>{n}</b><span>كتب في 2026</span></li>
        <li><b>{ar}</b><span>بالعربي</span></li>
        <li><b>{en_n}</b><span>بالإنجليزي</span></li>
        <li><b>{kindle}</b><span>نسخ Kindle</span></li>
        <li><b>{paper}</b><span>نسخ ورقي</span></li>
      </ul>
    </div>
  </section>
  <section class="section">
    <div class="wrap">
{timeline(False)}
      <div class="yr-thanks">
        <p><b>شكرًا ليك.</b> لكل حد قرا كتاب، أو شاركه مع حد محتاجه، أو بعتلي رأيه. انتو السبب إن الكتب دي كمّلت.</p>
        <p>عايز تعرف أول ما ينزل حاجة جديدة؟ <a href="/newsletter/">اشترك في النشرة</a>، أو شوف <a href="/book/">صفحة الكتب</a> بالتفاصيل والفصول.</p>
      </div>
      <p class="note-free">كل الكتب على <a href="{AUTHOR_PAGE}" target="_blank" rel="noopener">صفحتي على أمازون</a>. والكتب للتوعية ومش بديل عن متخصص.</p>
      {ba.share_block(url, f"حصاد 2026: {n} كتب لـ د. ميلاد ميخائيل", "شارك الصفحة")}
    </div>
  </section>'''
    html_ = page("year-2026", "حصاد 2026", desc, body, ld("ar", url, "حصاد 2026", desc), og=f"{SITE}/assets/og/year-2026.jpg")
    html_ = html_.replace("</head>", CSS + "\n</head>", 1)
    html_ = html_.replace('<link rel="canonical"', f'<link rel="alternate" hreflang="ar" href="{url}">\n'
                          f'<link rel="alternate" hreflang="en" href="{SITE}/en/year-2026/">\n<link rel="canonical"', 1)
    write("year-2026", html_)


def en_page():
    n, ar, en_n, kindle, paper = stats()
    src = open(os.path.join(ROOT, "en", "index.html"), encoding="utf-8").read()
    head = src.split("</head>")[0]
    head_links = "\n".join(l for l in re.findall(r'<link [^>]*>', head)
                           if ("stylesheet" in l or "preconnect" in l) and "canonical" not in l and "alternate" not in l)
    header = re.search(r'(<a class="skip-link".*?</header>)', src, re.S)
    header = header.group(1) if header else ""
    footer = re.search(r'(<footer class="footer">.*?</footer>)', src, re.S)
    footer = footer.group(1) if footer else ""
    header = re.sub(r'href="#(?!main")([^"]+)"', r'href="/en/#\1"', header)
    footer = re.sub(r'href="#(?!main")([^"]+)"', r'href="/en/#\1"', footer)
    url = f"{SITE}/en/year-2026/"
    og = f"{SITE}/assets/og/year-2026.jpg"
    title = f"2026 in Review: {n} Books in One Year"
    desc = (f"Dr. Millad Mikhail's 2026 in books: {n} books published between October and December, in Arabic and English, "
            "on love and attachment, burnout and meaning, anxiety and calm, and mental toughness. Every book with its cover and Amazon links.")
    page_ = f'''<!doctype html>
<html lang="en" dir="ltr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)} | Dr. Millad Mikhail</title>
<meta name="description" content="{esc(desc)}">
<link rel="alternate" hreflang="ar" href="{SITE}/year-2026/">
<link rel="alternate" hreflang="en" href="{url}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:image" content="{og}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Covers of Dr. Millad Mikhail's 2026 books">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(title)}">
<meta name="twitter:description" content="{esc(desc)}">
<meta name="twitter:image" content="{og}">
<meta name="theme-color" content="#2f6f62">
{head_links}
<script type="application/ld+json">
{json.dumps(ld("en", url, title, desc), ensure_ascii=False, indent=2)}
</script>
{CSS}
</head>
<body>
{header}
<main id="main">
  <section class="page-hero">
    <div class="wrap">
      <nav class="crumbs" aria-label="Breadcrumb"><a href="/en/">Home</a> <span aria-hidden="true">›</span> <span aria-current="page">2026 in Review</span></nav>
      <h1>{esc(title)}</h1>
      <p class="lead">2026 was my year of writing. Between October and December I published {n} books in Arabic and English: on love and attachment, burnout and the search for meaning, anxiety and calm, and mental toughness. Each one is my attempt to answer a question many of us live with, in plain words and with exercises you can actually use.</p>
      <ul class="yr-stats">
        <li><b>{n}</b><span>books in 2026</span></li>
        <li><b>{ar}</b><span>in Arabic</span></li>
        <li><b>{en_n}</b><span>in English</span></li>
        <li><b>{kindle}</b><span>Kindle editions</span></li>
        <li><b>{paper}</b><span>paperbacks</span></li>
      </ul>
    </div>
  </section>
  <section class="section">
    <div class="wrap">
{timeline(True)}
      <div class="yr-thanks">
        <p><b>Thank you.</b> To everyone who read a book, shared it with someone who needed it, or sent me their thoughts: you are the reason these books got finished.</p>
        <p>See all of them on my <a href="{AUTHOR_PAGE}" target="_blank" rel="noopener">Amazon author page</a>, or read <a href="/en/about/#books">about the books</a>.</p>
      </div>
      <p class="note-free">These books are for education and self-understanding, not a replacement for professional care. <a href="/year-2026/" hreflang="ar" lang="ar">هذه الصفحة بالعربي</a></p>
    </div>
  </section>
</main>
{footer}
<script src="/assets/nav.js" defer></script>
</body>
</html>
'''
    os.makedirs(os.path.join(ROOT, "en", "year-2026"), exist_ok=True)
    with open(os.path.join(ROOT, "en", "year-2026", "index.html"), "w", encoding="utf-8") as f:
        f.write(page_)


def og_image():
    """1200x630 share image: the nine covers in a row on the site's green. Rebuilt only if missing."""
    out = os.path.join(ROOT, "assets", "og", "year-2026.jpg")
    if os.path.exists(out):
        return
    try:
        from PIL import Image
    except ImportError:
        return
    W, H = 1200, 630
    img = Image.new("RGB", (W, H), (47, 111, 98))
    covers = [Image.open(os.path.join(ROOT, "assets", b[2] + ".jpg")).convert("RGB") for b in BOOKS]
    h = 285
    covers = [c.resize((round(c.width * h / c.height), h), Image.LANCZOS) for c in covers]
    gap = 14
    # two rows: 5 on top, 4 below
    rows = [covers[:5], covers[5:]]
    y = (H - 2 * h - 20) // 2
    for row in rows:
        total = sum(c.width for c in row) + gap * (len(row) - 1)
        x = (W - total) // 2
        for c in row:
            img.paste(c, (x, y))
            x += c.width + gap
        y += h + 20
    img.save(out, "JPEG", quality=85, optimize=True)


def build_all(ba, page, write):
    og_image()
    ar_page(ba, page, write)
    en_page()
