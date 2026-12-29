#!/usr/bin/env python3
"""Finalize navigation, security, analytics, sitemap and reviewed homepage."""
import os
import re
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import identity_ld  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOKEN = "49dc5ec3f58f4825b6e04626f92dd475"
SNIPPET = ("<!-- Cloudflare Web Analytics --><script defer src='https://static.cloudflareinsights.com/beacon.min.js' "
           "data-cf-beacon='{\"token\": \"" + TOKEN + "\"}'></script><!-- End Cloudflare Web Analytics -->")
CSP = ("default-src 'self'; script-src 'self' https://static.cloudflareinsights.com; "
       "style-src 'self' 'unsafe-inline'; font-src 'self'; "
       "img-src 'self' data: https://images.unsplash.com https://i.ytimg.com https://putqeswsycwyxxrdcmyh.supabase.co; "
       "frame-src https://www.youtube-nocookie.com; connect-src 'self' https://cloudflareinsights.com https://putqeswsycwyxxrdcmyh.supabase.co; "
       "object-src 'none'; base-uri 'self'; form-action 'self' https://formsubmit.co; upgrade-insecure-requests")
try:
    import json as _json
    with open(os.path.join(ROOT, "content", "comments.json"), encoding="utf-8") as _f:
        _c = _json.load(_f)
    if _c.get("app_id"):
        _h = _c.get("host", "https://cusdis.com")
        CSP = (CSP.replace("script-src 'self' ", f"script-src 'self' {_h} ")
                  .replace("frame-src ", f"frame-src {_h} ")
                  .replace("connect-src 'self' ", f"connect-src 'self' {_h} "))
except (OSError, ValueError):
    pass
# Google Analytics 4 (2026-11-11 master plan): OFF until his Measurement ID (G-XXXXXXXXXX) is put in
# content/analytics.json → {"ga4_measurement_id": "G-…"}. Then every page loads assets/ga4.js and the CSP
# opens only the Google hosts GA4 needs. Without an ID nothing changes and no Google request is made.
GA4_ID = ""
try:
    with open(os.path.join(ROOT, "content", "analytics.json"), encoding="utf-8") as _f:
        GA4_ID = (_json.load(_f).get("ga4_measurement_id") or "").strip()
except (OSError, ValueError, NameError):
    GA4_ID = ""
if not re.fullmatch(r"G-[A-Z0-9]{4,15}", GA4_ID):
    GA4_ID = ""
if GA4_ID:
    CSP = (CSP.replace("script-src 'self' ", "script-src 'self' https://www.googletagmanager.com ")
              .replace("connect-src 'self' ", "connect-src 'self' https://*.google-analytics.com https://*.analytics.google.com https://www.googletagmanager.com ")
              .replace("img-src 'self' ", "img-src 'self' https://*.google-analytics.com https://www.googletagmanager.com "))
GA4_TAG = f'<script src="/assets/ga4.js" data-ga4="{GA4_ID}" defer></script>' if GA4_ID else ""
GA4_RE = re.compile(r'<script src="/assets/ga4\.js[^"]*" data-ga4="[^"]*" defer></script>\n?')
SECURITY = (f'<meta http-equiv="Content-Security-Policy" content="{CSP}">\n'
            '<meta name="referrer" content="strict-origin-when-cross-origin">\n')
ARTICLE_SHORT_SCRIPT = '<script src="/assets/article-short.js" defer></script>'


def page_security(text):
    sec = SECURITY
    # Only prepared article pages may load the two YouTube IFrame API script paths.
    # The actual player is already permitted by the site's youtube-nocookie frame-src.
    if ARTICLE_SHORT_SCRIPT in text:
        sec = sec.replace(
            "script-src 'self' ",
            "script-src 'self' https://www.youtube.com/iframe_api https://www.youtube.com/s/player/ ",
            1,
        )
    # Only podcast pages embedding Spotify's audio player open open.spotify.com in frame-src.
    if "https://open.spotify.com/embed/" in text:
        sec = sec.replace(
            "frame-src https://www.youtube-nocookie.com",
            "frame-src https://www.youtube-nocookie.com https://open.spotify.com",
            1,
        )
    return sec


SKIP_DIRS = {".git", ".github", "tools", "node_modules", "content", "docs"}



# His request (2026-11-10): drop the footer's name + Ph.D. lines; they are already
# stated higher on the page. One regex here covers every builder and static page.
FOOTER_DUP_RE = re.compile(
    r'\s*<p class="names">د\. ميلاد ميخائيل <span lang="en" dir="ltr">· Dr\. Millad Mikhail</span></p>'
    r'\s*<p>حاصل على الدكتوراه في الصحة النفسية من جامعة قناة السويس، وعضو الجمعية الأمريكية لعلم النفس \(APA\)\.</p>')


# 2026-11-11 SEO brief: personal tools that hold nothing public stay out of Google.
PRIVATE_PAGES = {"saved", "my-space", os.path.join("newsletter", "thanks"), "therapists"}


def ensure_rss_link(t):
    """Advertise /feed.xml on Arabic pages so search engines and readers discover new articles automatically."""
    if 'lang="ar"' not in t[:400] or "</head>" not in t or 'type="application/rss+xml"' in t.split("</head>", 1)[0]:
        return t
    link = '<link rel="alternate" type="application/rss+xml" title="مقالات د. ميلاد ميخائيل" href="https://drmilladmikhail.com/feed.xml">\n'
    return t.replace("</head>", link + "</head>", 1)


def ensure_llms_link(t, rel_dir):
    """Advertise /llms.txt on every public page so AI assistants discover the canonical identity and site index."""
    if rel_dir in PRIVATE_PAGES or "</head>" not in t:
        return t
    head = t.split("</head>", 1)[0]
    if 'href="https://drmilladmikhail.com/llms.txt"' in head or 'title="LLMs.txt"' in head:
        return t
    link = '<link rel="alternate" type="text/plain" title="LLMs.txt" href="https://drmilladmikhail.com/llms.txt">\n'
    return t.replace("</head>", link + "</head>", 1)


def ensure_robots_meta(t, rel_dir):
    if 'name="robots"' in t:
        return t
    content = "noindex, follow" if rel_dir in PRIVATE_PAGES else "index, follow, max-image-preview:large"
    return re.sub(r'(<meta name="viewport"[^>]*>)', rf'\1\n<meta name="robots" content="{content}">', t, count=1)


def ensure_social(t):
    """Open Graph + Twitter card for pages that were built without them, and complete image dimensions."""
    if "</head>" not in t:
        return t
    head, rest = t.split("</head>", 1)
    title = re.search(r"<title>([^<]*)</title>", head)
    desc = re.search(r'<meta name="description" content="([^"]*)"', head)
    canon = re.search(r'<link rel="canonical" href="([^"]+)"[^>]*>', head)
    tt = title.group(1) if title else ""
    dd = desc.group(1) if desc else ""
    is_en = 'lang="en"' in t[:400]
    site_name = "Dr. Millad Mikhail" if is_en else "د. ميلاد ميخائيل"
    locale = "en_US" if is_en else "ar_EG"
    if canon and ("og:title" not in head or "twitter:card" not in head):
        uu = canon.group(1)
        img = "https://drmilladmikhail.com/assets/og/home.jpg"
        tags = []
        if "og:title" not in head:
            tags += [f'<meta property="og:site_name" content="{site_name}">',
                     f'<meta property="og:locale" content="{locale}">',
                     '<meta property="og:type" content="website">', f'<meta property="og:url" content="{uu}">',
                     f'<meta property="og:title" content="{tt}">', f'<meta property="og:description" content="{dd}">',
                     f'<meta property="og:image" content="{img}">',
                     '<meta property="og:image:width" content="1200">',
                     '<meta property="og:image:height" content="630">',
                     f'<meta property="og:image:alt" content="{tt}">']
        if "twitter:card" not in head:
            tags += ['<meta name="twitter:card" content="summary_large_image">', f'<meta name="twitter:title" content="{tt}">',
                     f'<meta name="twitter:description" content="{dd}">', f'<meta name="twitter:image" content="{img}">']
        head = head.replace(canon.group(0), canon.group(0) + "\n" + "\n".join(tags), 1)
    # Ensure pages that already had og:image also declare dimensions & site metadata for first-share previews.
    og_img = re.search(r'<meta property="og:image" content="([^"]+)"[^>]*>', head)
    if og_img:
        og_url = og_img.group(1)
        w, h = ("1000", "667") if "/assets/book/" in og_url else ("1200", "630")
        extra = []
        if 'property="og:image:width"' not in head:
            extra += [f'<meta property="og:image:width" content="{w}">',
                      f'<meta property="og:image:height" content="{h}">']
        if 'property="og:image:alt"' not in head and tt:
            extra.append(f'<meta property="og:image:alt" content="{tt}">')
        if 'property="og:site_name"' not in head:
            extra.append(f'<meta property="og:site_name" content="{site_name}">')
        if 'property="og:locale"' not in head:
            extra.append(f'<meta property="og:locale" content="{locale}">')
        if extra:
            head = head.replace(og_img.group(0), og_img.group(0) + "\n" + "\n".join(extra), 1)
    return head + "</head>" + rest


GFONT_RE = re.compile(r'<link\b(?=[^>]*href="https://fonts\.googleapis\.com/css2[^"]*")[^>]*>\n?')
FONT_TAGS_RE = re.compile(r'(?:<link rel="preload" href="/assets/fonts/[^"]+" as="font"[^>]*>)*<link rel="stylesheet" href="/assets/fonts\.css[^"]*">\n?')
GPRECONNECT_RE = re.compile(r'<link rel="preconnect" href="https://fonts\.(?:googleapis|gstatic)\.com"[^>]*>\n?')
FONT_PRELOAD = {
    "ar": ("ibm-plex-sans-arabic-arabic-400-normal.woff2", "noto-naskh-arabic-arabic-700-normal.woff2"),
    "en": ("ibm-plex-sans-latin-400-normal.woff2", "newsreader-latin-opsz-normal.woff2"),
    "home": ("amiri-arabic-700-normal.woff2", "ibm-plex-sans-arabic-arabic-400-normal.woff2"),
}


def self_host_fonts(t):
    """2026-11-11: serve the web fonts from our own domain (assets/fonts.css + assets/fonts/*.woff2)
    instead of Google Fonts, and preload the two the first screen needs. Fonts that arrive late make
    the text change size and the page jump (CLS); same-origin + preload makes them arrive with the CSS."""
    had = bool(GFONT_RE.search(t))
    if not had and "/assets/site.css" not in t:
        return t
    t = GPRECONNECT_RE.sub("", GFONT_RE.sub("", t))
    t = FONT_TAGS_RE.sub("", t)  # rebuilt below, so the preload list can change
    lang = "en" if 'lang="en"' in t[:400] else "ar"
    if lang == "ar" and "/assets/home-clarity.css" in t:
        lang = "home"  # the homepage title is set in Amiri
    tags = "".join(f'<link rel="preload" href="/assets/fonts/{f}" as="font" type="font/woff2" crossorigin>'
                   for f in FONT_PRELOAD[lang]) + '<link rel="stylesheet" href="/assets/fonts.css">'
    m = re.search(r'<link rel="stylesheet" href="/assets/site\.css[^"]*">', t)
    if m:
        return t[:m.start()] + tags + "\n" + t[m.start():]
    return t.replace("</head>", tags + "\n</head>", 1)


SYNC_D3_RE = re.compile(r'class="[^"]*\b(?:s3d|price-card|ses-pills|bf-cover|book-cover)\b')
D3_LINK_RE = re.compile(r'<link rel="stylesheet" href="/assets/depth3d\.css(?:\?v=[0-9a-f]+)?">')
D3_SCRIPT_RE = re.compile(r'<script src="/assets/depth3d\.js(?:\?v=[0-9a-f]+)?"(?: data-css="/assets/depth3d\.css(?:\?v=[0-9a-f]+)?")? defer></script>')
NAV_CSS_RE = re.compile(r'<link rel="stylesheet" id="nav-layout-fix" href="/assets/nav-layout\.css(?:\?v=[0-9a-f]+)?">\n?')


def inject_depth3d(t):
    """Add the light 3D layer (assets/depth3d.css + depth3d.js) to pages that use site.css.
    Pages without above-the-fold 3D blocks load depth3d.css non-blockingly via depth3d.js
    so mobile FCP/LCP are never blocked by decorative CSS."""
    if "/assets/site.css" not in t or "</body>" not in t:
        return t
    # Keep synchronous depth3d.css only on pages with visible 3D session/book widgets (not homepage, where they sit far below the fold).
    needs_sync = bool(SYNC_D3_RE.search(t)) and "clarity-hero" not in t
    if needs_sync:
        if not D3_LINK_RE.search(t):
            t = re.sub(r'(<link rel="stylesheet" href="/assets/site\.css[^"]*">)',
                       lambda m: m.group(1) + '<link rel="stylesheet" href="/assets/depth3d.css">', t, count=1)
        if not D3_SCRIPT_RE.search(t):
            i = t.rfind("</body>")
            t = t[:i] + '<script src="/assets/depth3d.js" defer></script>\n' + t[i:]
        else:
            t = D3_SCRIPT_RE.sub(lambda m: re.sub(r' data-css="[^"]*"', '', m.group(0)), t, count=1)
    else:
        t = D3_LINK_RE.sub("", t)
        if not D3_SCRIPT_RE.search(t):
            i = t.rfind("</body>")
            t = t[:i] + '<script src="/assets/depth3d.js" data-css="/assets/depth3d.css" defer></script>\n' + t[i:]
        else:
            def _ensure_data_css(m):
                s = m.group(0)
                return s if 'data-css=' in s else s.replace(' defer></script>', ' data-css="/assets/depth3d.css" defer></script>')
            t = D3_SCRIPT_RE.sub(_ensure_data_css, t, count=1)
    if 'lang="ar"' in t[:400] and "</head>" in t:
        # Arabic header layout as a real stylesheet placed early in <head> (ahead of JSON-LD) so it loads on first packet with no CLS.
        existing_nav = NAV_CSS_RE.search(t)
        nav_tag = existing_nav.group(0).strip() if existing_nav else '<link rel="stylesheet" id="nav-layout-fix" href="/assets/nav-layout.css">'
        anchor = (re.search(r'<link rel="stylesheet" href="/assets/home-clarity\.css(?:\?v=[0-9a-f]+)?">', t)
                  or re.search(r'<link rel="stylesheet" href="/assets/depth3d\.css(?:\?v=[0-9a-f]+)?">', t)
                  or re.search(r'<link rel="stylesheet" href="/assets/site\.css(?:\?v=[0-9a-f]+)?">', t))
        if anchor:
            if existing_nav and existing_nav.start() != anchor.end() + 1:
                t = t[:existing_nav.start()] + t[existing_nav.end():]
                anchor = (re.search(r'<link rel="stylesheet" href="/assets/home-clarity\.css(?:\?v=[0-9a-f]+)?">', t)
                          or re.search(r'<link rel="stylesheet" href="/assets/depth3d\.css(?:\?v=[0-9a-f]+)?">', t)
                          or re.search(r'<link rel="stylesheet" href="/assets/site\.css(?:\?v=[0-9a-f]+)?">', t))
                t = t[:anchor.end()] + "\n" + nav_tag + t[anchor.end():]
            elif not existing_nav:
                t = t[:anchor.end()] + "\n" + nav_tag + t[anchor.end():]
        elif not existing_nav:
            t = t.replace("</head>", nav_tag + "\n</head>", 1)
    return t


def version_therapists(root):
    """Therapist pages load their own scripts from /therapists/; version them too,
    so a fix reaches phones right away instead of after the browser cache expires."""
    import hashlib
    names = ("sb.js", "profile.js", "dashboard.js", "list.js", "profile.css", "list.css")
    vers = {}
    for name in names:
        path = os.path.join(root, "therapists", name)
        if os.path.isfile(path):
            with open(path, "rb") as f:
                vers[name] = hashlib.md5(f.read()).hexdigest()[:8]
    pat = re.compile(r'(/therapists/)(' + "|".join(re.escape(n) for n in vers) + r')(\?v=[0-9a-f]+)?(")')
    n = 0
    walk = [w for base in ("therapists", "sessions") for w in os.walk(os.path.join(root, base))]
    for dirpath, _dirs, files in walk:
        for fn in files:
            if not fn.endswith(".html"):
                continue
            path = os.path.join(dirpath, fn)
            with open(path, encoding="utf-8") as f:
                t = f.read()
            new_t = pat.sub(lambda m: f"{m.group(1)}{m.group(2)}?v={vers[m.group(2)]}{m.group(4)}", t)
            if new_t != t:
                with open(path, "w", encoding="utf-8") as f:
                    f.write(new_t)
                n += 1
    print(f"therapist asset versions: updated {n} page(s)")


def version_assets(root):
    """Version shared styles and interactive scripts so fixes bypass stale caches."""
    import hashlib
    vers = {}
    names = ("site.css", "nav.js", "home-clarity.css", "home-redesign.css",
             "extras.js", "challenges.js", "my-space.js", "helper.js", "partner-check.js", "relcheck.js", "rmap.js", "rmap.css", "rmap-admin.js",
             "share.js", "quiz.js", "library-search.js", "ga4.js", "depth3d.css", "depth3d.js", "nav-layout.css", "fonts.css",
             "battery-check.css", "battery-check.js", "worksheets-interactive.css", "worksheets-interactive.js",
             "difference-between.css", "difference-between.js", "podcast.css", "podcast.js")
    for name in names:
        path = os.path.join(root, "assets", name)
        if os.path.isfile(path):
            with open(path, "rb") as f:
                vers[name] = hashlib.md5(f.read()).hexdigest()[:8]
    pat = re.compile(r'(/assets/)(' + "|".join(re.escape(name) for name in names) + r')(\?v=[0-9a-f]+)?(")')
    n = 0
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS and not d.startswith(".")]
        for fn in filenames:
            if not fn.endswith(".html"):
                continue
            path = os.path.join(dirpath, fn)
            with open(path, encoding="utf-8") as f:
                t = f.read()
            new = pat.sub(lambda m: f"{m.group(1)}{m.group(2)}?v={vers[m.group(2)]}{m.group(4)}" if m.group(2) in vers else m.group(0), t)
            if new != t:
                with open(path, "w", encoding="utf-8") as f:
                    f.write(new)
                n += 1
    print(f"asset versions: updated {n} page(s)")


def main():
    import sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import site_header
    site_header.sync()
    changed = []
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for fn in filenames:
            if not fn.endswith(".html"):
                continue
            path = os.path.join(dirpath, fn)
            with open(path, encoding="utf-8") as f:
                t = f.read()
            if "</body>" not in t:
                continue
            old = t
            t = re.sub(r'<meta http-equiv="Content-Security-Policy"[^>]*>\n?<meta name="referrer"[^>]*>\n?', "", t)
            t = re.sub(r'(<meta charset="utf-8">\n?)', lambda m: m.group(1) + page_security(t), t, count=1, flags=re.I)
            t = identity_ld.apply_page(self_host_fonts(inject_depth3d(t)))
            t = identity_ld.apply_hub(t, os.path.relpath(dirpath, ROOT).replace(os.sep, '/'))
            t = FOOTER_DUP_RE.sub("", t)
            rel_dir = os.path.relpath(dirpath, ROOT)
            t = ensure_social(t)
            t = ensure_rss_link(t)
            t = ensure_llms_link(t, rel_dir)
            t = ensure_robots_meta(t, rel_dir)
            # The guide for teens has no analytics; existing pages keep their current policy.
            guide_without_tracking = os.path.relpath(path, ROOT) == os.path.join("paths", "thanaweya-guide", "index.html")
            if guide_without_tracking:
                t = t.replace(SNIPPET + "\n", "").replace(SNIPPET, "")
            if not guide_without_tracking and TOKEN not in t:
                i = t.rfind("</body>")
                t = t[:i] + SNIPPET + "\n" + t[i:]
            t = GA4_RE.sub("", t)
            if GA4_TAG and not guide_without_tracking and "</body>" in t:
                i = t.rfind("</body>")
                t = t[:i] + GA4_TAG + "\n" + t[i:]
            if t == old:
                continue
            with open(path, "w", encoding="utf-8") as f:
                f.write(t)
            changed.append(os.path.relpath(path, ROOT))
    print(f"analytics/security: updated {len(changed)} page(s)")
    import sitemap_policy
    print(f"sitemap policy: changed={sitemap_policy.apply(ROOT)}")
    import growth_package
    growth_package.apply_pages(ROOT)
    import home_clarity
    home_clarity.apply(ROOT)
    import breadcrumbs
    breadcrumbs.apply(ROOT)
    import build_news
    build_news.apply(ROOT)
    version_assets(ROOT)
    version_therapists(ROOT)


if __name__ == "__main__":
    main()
