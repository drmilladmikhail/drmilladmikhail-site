#!/usr/bin/env python3
"""Build the dual-audience research page and the bilingual research library."""
from pathlib import Path
import json
import hashlib
import xml.etree.ElementTree as ET
from site_header import header_for, NAV_JS
from add_analytics import SECURITY, SNIPPET, GA4_TAG, inject_depth3d, ensure_social, ensure_llms_link, ensure_robots_meta, self_host_fonts
import build_news
import identity_ld
from breadcrumbs import process as add_breadcrumbs, auto_ld
ROOT = Path(__file__).resolve().parents[1]


def version_shared_assets(page, root):
    """Match the shared asset versioner so rebuilding creates no stale diffs."""
    page = identity_ld.apply_page(ensure_robots_meta(ensure_llms_link(ensure_social(build_news.inject(self_host_fonts(inject_depth3d(page)))), "research"), "research"))
    for name in ('site.css', 'nav.js', 'depth3d.css', 'depth3d.js', 'nav-layout.css', 'fonts.css'):
        path = Path(root) / 'assets' / name
        if path.is_file():
            digest = hashlib.md5(path.read_bytes()).hexdigest()[:8]
            page = page.replace('/assets/' + name + '"',
                                '/assets/' + name + '?v=' + digest + '"')
    return page

CSS = '.research-page{max-width:1000px;margin:auto;padding:40px 20px;line-height:1.95;overflow-wrap:anywhere}.research-page h1{font-size:clamp(30px,5vw,46px)}.research-page article{background:#fff;border:1px solid #dbe3dc;border-radius:18px;padding:clamp(18px,4vw,34px);margin-top:28px}.research-page details{border:1px solid #dbe3dc;border-radius:12px;padding:16px;margin-block:20px}.research-page summary{cursor:pointer;font-weight:700;min-height:44px}.research-page .notice{background:#eef3ee;padding:16px;border-radius:10px;color:#304b3e}.research-page dt{font-weight:700}.research-page dd{margin-inline-start:0;margin-bottom:10px}.research-page a{color:#245b49}.research-page .tag{color:#416353}.research-page :focus-visible{outline:3px solid #326356;outline-offset:4px}'
LIB_CSS = '.library-page{max-width:1000px;margin:auto;padding:40px 20px 110px;line-height:1.95;overflow-wrap:anywhere}.library-page h1{font-size:clamp(28px,4.5vw,42px)}.lib-controls{display:flex;flex-wrap:wrap;gap:10px;align-items:center;margin-block:22px;padding:14px;background:#eef3ee;border-radius:14px}.lib-controls input[type=search]{flex:1 1 240px;min-width:200px;padding:10px 12px;border:1px solid #c9d6cd;border-radius:10px;font:inherit}.lib-controls select,.lib-controls button{padding:10px 12px;border:1px solid #c9d6cd;border-radius:10px;background:#fff;font:inherit;cursor:pointer;min-height:44px}.lib-controls select{max-width:min(44vw,230px);text-overflow:ellipsis}.lib-controls .lang-btn{background:#2f6f62;color:#fff;border-color:#2f6f62;font-weight:700}#lib-count{font-weight:700;color:#416353}.lib-card{background:#fff;border:1px solid #dbe3dc;border-radius:18px;padding:clamp(16px,3vw,28px);margin-top:22px}.lib-card>h2{font-size:clamp(18px,2.6vw,24px);margin:6px 0 4px}.lib-card .alt-title{color:#5c6f66;font-size:95%}.lib-card .tag{color:#416353}.lib-card .authors{font-size:95%}.lib-card details{border:1px solid #dbe3dc;border-radius:12px;padding:12px 16px;margin-block:14px}.lib-card summary{cursor:pointer;font-weight:700;min-height:44px;display:flex;align-items:center}.abs-block{margin-top:12px;padding-top:10px;border-top:1px dashed #c9d6cd}.abs-block h3{margin:0 0 6px;font-size:100%}.abs-block p{margin:0}.lib-card .src{font-size:95%}.lib-pager{display:flex;flex-wrap:wrap;gap:8px;align-items:center;justify-content:center;margin-block:26px}.lib-pager button{padding:8px 14px;border:1px solid #c9d6cd;border-radius:10px;background:#fff;cursor:pointer;min-height:44px;min-width:44px}.lib-pager [aria-current]{background:#2f6f62;color:#fff;border-radius:10px;padding:8px 14px}.library-page .notice{background:#eef3ee;padding:16px;border-radius:10px;color:#304b3e}.library-page a{color:#245b49}.library-page :focus-visible{outline:3px solid #326356;outline-offset:4px}main.library-page + .footer{padding-bottom:100px}.lib-today{display:flex;flex-wrap:wrap;gap:10px;align-items:center;justify-content:space-between;margin-block:18px 0;padding:14px 16px;background:#2f6f62;color:#fff;border-radius:14px;font-weight:700}.lib-today[hidden]{display:none}.lib-today .today-text{display:inline-flex;align-items:center;gap:8px}.lib-today .today-dot{width:9px;height:9px;border-radius:50%;background:#ffd66b;display:inline-block}.lib-today button{font:inherit;font-weight:700;min-height:44px;padding:8px 16px;border-radius:10px;border:1px solid rgba(255,255,255,.45);background:rgba(255,255,255,.12);color:#fff;cursor:pointer}.lib-today button:hover{background:rgba(255,255,255,.22)}.lib-card .new-badge{display:inline-block;background:#b9862a;color:#fff;border-radius:8px;padding:1px 9px;font-size:85%;font-weight:700;margin-inline-start:8px}#lib-intro-count{font-weight:700;color:#2f6f62;margin:0}'


CSS += '''
.research-page article,.research-page details{background:var(--surface);border-color:var(--line);color:var(--ink)}
.research-page .notice{background:var(--mist);color:var(--ink)}
.research-page a,.research-page .tag{color:var(--eucalyptus)}
'''
LIB_CSS += '''
.library-page .lib-card{background:var(--surface);border-color:var(--line);color:var(--ink)}
.library-page a,#lib-count,#lib-intro-count{color:var(--eucalyptus)}
.lib-card .alt-title,.lib-card .tag{color:var(--muted)}
.lib-card details,.abs-block{border-color:var(--line)}
.lib-controls,.library-page .notice{background:var(--mist);color:var(--ink)}
.lib-controls input[type=search],.lib-controls select,.lib-controls button,.lib-pager button{
  background:var(--surface);color:var(--ink);border-color:var(--line)}
.lib-controls .lang-btn{background:#2f6f62;color:#fff;border-color:#2f6f62}
.lib-card .new-badge{background:var(--amber);color:#18233a}
'''

# «المرجع الإكلينيكي» series: guides Dr. Millad publishes as PDFs, shown above the papers.
CLINICAL_REFERENCE = '<section class="clin-ref" aria-labelledby="clin-ref-h"><style>.clin-ref{margin-block:26px 8px}.clin-ref>h2{font-size:clamp(20px,3vw,26px);margin:0 0 10px}.clin-book+.clin-book{margin-top:16px}.clin-book{background:var(--surface,#fff);border:1px solid var(--line,#dbe3dc);border-radius:18px;padding:clamp(16px,3vw,28px);color:var(--ink,inherit)}.clin-book .series{color:var(--eucalyptus,#2f6f62);font-weight:700;margin:0}.clin-book h3{font-size:clamp(18px,2.6vw,23px);margin:4px 0 8px}.clin-book p{margin:0 0 8px}.clin-chips{display:flex;flex-wrap:wrap;gap:6px;list-style:none;padding:0;margin:8px 0}.clin-chips li{background:var(--mist,#eef3ee);border-radius:999px;padding:2px 12px;font-size:92%}.clin-meta{color:var(--muted,#5c6f66);font-size:95%}.clin-actions{display:flex;flex-wrap:wrap;gap:10px;margin-top:10px}.clin-actions a{display:inline-flex;align-items:center;min-height:44px;padding:8px 18px;border-radius:10px;font-weight:700;text-decoration:none}.clin-actions .primary{background:#2f6f62;color:#fff!important}.clin-actions .ghost{border:1px solid #2f6f62}.clin-next{margin:14px 0 0}.clin-next a{display:inline-block;padding:10px 4px}</style><h2 id="clin-ref-h">كتب ومراجع للتحميل</h2><article class="clin-book"><p class="series">المرجع الإكلينيكي · الحلقة الأولى</p><h3>دليل علاج الاكتئاب الجسيم للممارسين</h3><p>التقييم والأمان واختيار العلاج والمتابعة ومنع الانتكاس، مع رسومات توضيحية وجداول تطبيقية وأربع قصص حالات مركّبة. موجّه للأطباء النفسيين والأخصائيين النفسيين والمعالجين والأخصائيين الاجتماعيين والباحثين.</p><ul class="clin-chips"><li>التقييم والتشخيص</li><li>تقييم الأمان</li><li>CBT والتنشيط السلوكي وIPT وMBCT</li><li>العلاج الدوائي</li><li>منع الانتكاس</li></ul><p class="clin-meta">٥١ صفحة · بالعربي · PDF</p><div class="clin-actions"><a class="primary" href="/research/library/clinical-reference/depression-guide.pdf" download="depression-guide-dr-millad-mikhail.pdf">تحميل النسخة الكاملة (PDF)</a><a class="ghost" href="/research/library/clinical-reference/depression-guide.pdf" target="_blank" rel="noopener">قراءة أونلاين</a></div></article><article class="clin-book"><p class="series">كتاب · مرجع تعليمي للممارسين والطلاب</p><h3>دليل شامل للـ<bdi dir="ltr">DSM-5-TR</bdi></h3><p>شرح تفصيلي لإصدارات الدليل التشخيصي ومعاييره وفئاته التشخيصية: تاريخ الإصدارات والجديد في DSM-5-TR، والتفكير التشخيصي والتشخيص التفريقي، والمقابلة الإكلينيكية والتوثيق، مع حالات تطبيقية وتمارين وامتحانات بحلولها.</p><ul class="clin-chips"><li>الإصدارات والجديد</li><li>الفئات التشخيصية</li><li>التشخيص التفريقي</li><li>التقييم والتوثيق</li><li>حالات وتمارين</li></ul><p class="clin-meta">١٥٤ صفحة · بالعربي · PDF</p><div class="clin-actions"><a class="primary" href="/research/library/books/dsm-5-tr-guide.pdf" download="dsm-5-tr-guide-dr-millad-mikhail.pdf">تحميل الكتاب (PDF)</a><a class="ghost" href="/research/library/books/dsm-5-tr-guide.pdf" target="_blank" rel="noopener">قراءة أونلاين</a></div></article><p class="clin-meta clin-next">قد يفيدك أيضًا على الموقع: <a href="/tests/">اختبارات نفسية</a> · <a href="/glossary/">القاموس النفسي</a> · <a href="/worksheets/">أوراق تمرين للطباعة</a></p></section>'


def build_library(root=ROOT):
    """Build /research/library/ : APA-journal papers, bilingual abstracts, search UI."""
    root = Path(root)
    data = json.loads((root / 'content/research-library.json').read_text(encoding='utf-8'))
    assert len(data) >= 50, 'library must hold at least the 50 seed papers'
    for r in data:
        for k in ('doi', 'title', 'title_ar', 'abstract', 'abstract_ar', 'authors', 'journal', 'journal_ar', 'volume'):
            assert r.get(k), 'missing field ' + k + ' in ' + str(r.get('doi'))
        # Volume-only journals have no issue number; keep the field explicit.
        assert isinstance(r.get('issue'), str), 'missing or invalid issue field in ' + r['doi']
    (root / 'assets/research-library-data.js').write_text(
        'window.RESEARCH_LIBRARY_DATA = ' + json.dumps(data, ensure_ascii=False, separators=(',', ':')) + ';\n',
        encoding='utf-8')
    lib_ld = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "CollectionPage",
                "@id": "https://drmilladmikhail.com/research/library/#page",
                "url": "https://drmilladmikhail.com/research/library/",
                "name": "مكتبة الأكاديميين والباحثين",
                "alternateName": "The Researchers Library",
                "description": "مكتبة أبحاث نفسية محكّمة من دوريات الجمعية الأمريكية لعلم النفس APA وغيرها، مع الملخص الأصلي بالإنجليزية وترجمته العربية الكاملة وروابط المصادر، وبحث يدعم اللغتين، وإضافات يومية.",
                "inLanguage": ["ar", "en"],
                "isPartOf": {"@id": "https://drmilladmikhail.com/#website"},
                "author": {"@id": "https://drmilladmikhail.com/#person"},
                "publisher": {"@id": "https://drmilladmikhail.com/#person"}
            },
            {
                "@type": "Book",
                "@id": "https://drmilladmikhail.com/research/library/#depression-guide",
                "name": "دليل علاج الاكتئاب الجسيم للممارسين",
                "inLanguage": "ar",
                "numberOfPages": 51,
                "bookFormat": "https://schema.org/EBook",
                "url": "https://drmilladmikhail.com/research/library/clinical-reference/depression-guide.pdf",
                "author": {"@id": "https://drmilladmikhail.com/#person"}
            },
            {
                "@type": "Book",
                "@id": "https://drmilladmikhail.com/research/library/#dsm-5-tr-guide",
                "name": "دليل شامل للـDSM-5-TR",
                "inLanguage": "ar",
                "numberOfPages": 154,
                "bookFormat": "https://schema.org/EBook",
                "url": "https://drmilladmikhail.com/research/library/books/dsm-5-tr-guide.pdf",
                "author": {"@id": "https://drmilladmikhail.com/#person"}
            }
        ]
    }
    head = ('<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8">' + SECURITY +
            '<meta name="viewport" content="width=device-width,initial-scale=1">' +
            '<title>مكتبة الأكاديميين والباحثين | د. ميلاد ميخائيل</title>' +
            '<meta name="description" content="مكتبة أبحاث نفسية محكّمة من دوريات الجمعية الأمريكية لعلم النفس APA وغيرها، مع الملخص الأصلي بالإنجليزية وترجمته العربية الكاملة وروابط المصادر، وبحث يدعم اللغتين، وإضافات يومية.">' +
            '<link rel="canonical" href="https://drmilladmikhail.com/research/library/">' +
            '<link rel="stylesheet" href="/assets/site.css"><style>' + LIB_CSS + '</style>' +
            '<script type="application/ld+json">' + json.dumps(lib_ld, ensure_ascii=False) + '</script></head><body>')
    body = ('<main id="main" class="library-page">' +
            '<p><a href="/">الرئيسية</a> / <a href="/research/">مرصد الأبحاث النفسية</a> / <span data-ar="مكتبة الأكاديميين والباحثين" data-en="Researchers Library">مكتبة الأكاديميين والباحثين</span></p>' +
            '<h1 data-ar="مكتبة الأكاديميين والباحثين" data-en="The Researchers Library">مكتبة الأكاديميين والباحثين</h1>' +
            '<p id="lib-intro-count" aria-live="polite"></p>' +
            '<p data-ar="مجموعة مختارة من الأبحاث المحكّمة في علم النفس والصحة النفسية من دوريات الجمعية الأمريكية لعلم النفس (APA) وغيرها من الدوريات المحكّمة، مع الملخص الأصلي بالإنجليزية وترجمته العربية الكاملة، وروابط المصدر للتحقق من كل بيانات، ويُضاف إليها بحثان جديدان يوميًا." data-en="A curated set of peer-reviewed papers in psychology and mental health from journals of the American Psychological Association (APA) and other refereed journals, each with the original English abstract and its full Arabic translation, plus source links for verification. Two new papers are added daily.">مجموعة مختارة من الأبحاث المحكّمة في علم النفس والصحة النفسية من دوريات الجمعية الأمريكية لعلم النفس (APA) وغيرها من الدوريات المحكّمة، مع الملخص الأصلي بالإنجليزية وترجمته العربية الكاملة، وروابط المصدر للتحقق من كل بيانات، ويُضاف إليها بحثان جديدان يوميًا.</p>' +
            '<p class="notice" data-ar="الترجمات العربية تحريرية كاملة للملخصات الأصلية المتاحة على PubMed أو موقع الناشر، وليست ترجمات معتمدة من الناشر؛ راجع المقال الأصلي قبل أي اقتباس. الترجمة للملخص (abstract) فقط وليست للبحث كاملًا، والملخص وحده لا يكفي للحكم على نتائج الدراسة أو لتغيير قرار صحي أو علاجي. ظهرت بعض الأبحاث إلكترونيًا قبل تاريخ العدد الورقي، والقائمة مختارة تحريريًا وليست حصرًا لأحدث ما نُشر." data-en="The Arabic translations are complete editorial renderings of original abstracts from PubMed or the publisher, not publisher-approved translations; consult the original article before citing. The translation covers the abstract only, not the full paper, and an abstract alone is not enough to judge a study or to change a health or treatment decision. Some papers appeared online before the print issue date, and this list is a curated selection, not an exhaustive index.">الترجمات العربية تحريرية كاملة للملخصات الأصلية المتاحة على PubMed أو موقع الناشر، وليست ترجمات معتمدة من الناشر؛ راجع المقال الأصلي قبل أي اقتباس. الترجمة للملخص (abstract) فقط وليست للبحث كاملًا، والملخص وحده لا يكفي للحكم على نتائج الدراسة أو لتغيير قرار صحي أو علاجي. ظهرت بعض الأبحاث إلكترونيًا قبل تاريخ العدد الورقي، والقائمة مختارة تحريريًا وليست حصرًا لأحدث ما نُشر.</p>' +
            CLINICAL_REFERENCE +
            '<div id="lib-today" class="lib-today" hidden></div>' +
            '<section class="lib-controls" aria-label="أدوات البحث والتصفح">' +
            '<input type="search" id="lib-search" placeholder="ابحث بالعربية أو الإنجليزية" aria-label="بحث في المكتبة">' +
            '<select id="lib-journal" aria-label="تصفية حسب الدورية"><option value="all">كل الدوريات</option></select>' +
            '<select id="lib-sort" aria-label="ترتيب النتائج"><option value="journal">حسب الدورية</option><option value="title">حسب العنوان</option></select>' +
            '<button type="button" id="lib-search-btn">مسح البحث والفلاتر</button>' +
            '<button type="button" id="lib-lang" class="lang-btn" lang="en">English</button>' +
            '</section>' +
            '<p id="lib-count" aria-live="polite"></p>' +
            '<div id="lib-results"></div>' +
            '<nav id="lib-pager" aria-label="التنقل بين صفحات النتائج"></nav>' +
            '<noscript><p class="notice">عرض المكتبة والبحث فيها يحتاج تشغيل الجافاسكريبت في المتصفح. يمكنك أيضًا مراجعة ملف البيانات الكامل على /assets/research-library-data.js أو صفحة المصدر لكل بحث عبر PubMed أو موقع الناشر.</p></noscript>' +
            '<p class="notice" data-ar="المحتوى للتثقيف والبحث، وليس تشخيصًا أو توصية علاجية فردية." data-en="Content is for education and research, not diagnosis or individual treatment advice.">المحتوى للتثقيف والبحث، وليس تشخيصًا أو توصية علاجية فردية.</p>' +
            '</main>')
    page = (head + header_for('research/library/index.html') + body +
            '<footer class="footer"><div class="wrap"><a href="/research/">مرصد الأبحاث النفسية</a> · <a href="/articles/">المقالات</a> · <a href="/contact/">تواصل</a></div></footer>' +
            ''.join('<script src="/assets/' + name + '?v=' +
                    hashlib.sha256((root / 'assets' / name).read_bytes()).hexdigest()[:12] +
                    '" defer></script>' for name in ('research-library-data.js', 'research-library.js')) +
            NAV_JS + SNIPPET + GA4_TAG + '</body></html>')
    out = root / 'research/library/index.html'
    out.parent.mkdir(parents=True, exist_ok=True)
    page = version_shared_assets(page, root)
    out.write_text(page, encoding='utf-8')
    add_breadcrumbs(str(out), 'library', str(root))
    page = out.read_text(encoding='utf-8')
    ns = 'http://www.sitemaps.org/schemas/sitemap/0.9'
    ET.register_namespace('', ns)
    path = root / 'sitemap.xml'
    tree = ET.parse(path)
    url = 'https://drmilladmikhail.com/research/library/'
    if not any(e.text == url for e in tree.findall('.//{' + ns + '}loc')):
        entry = ET.SubElement(tree.getroot(), '{' + ns + '}url')
        ET.SubElement(entry, '{' + ns + '}loc').text = url
        tree.write(path, encoding='utf-8', xml_declaration=True)
    return page

def build(root=ROOT):
    root = Path(root)
    body = (root / 'content/research-body.html').read_text(encoding='utf-8')
    assert body.count('<h1>') == 1 and 'id="main"' in body
    res_ld = {
        "@context": "https://schema.org",
        "@type": "CollectionPage",
        "@id": "https://drmilladmikhail.com/research/#page",
        "url": "https://drmilladmikhail.com/research/",
        "name": "مرصد الأبحاث النفسية",
        "description": "أبحاث علم النفس بعرض أكاديمي نقدي وشرح مبسط، مع المصدر الإنجليزي والترجمة العربية وحدود الاستنتاج.",
        "inLanguage": "ar",
        "isPartOf": {"@id": "https://drmilladmikhail.com/#website"},
        "author": {"@id": "https://drmilladmikhail.com/#person"},
        "publisher": {"@id": "https://drmilladmikhail.com/#person"}
    }
    head = ('<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8">' + SECURITY +
            '<meta name="viewport" content="width=device-width,initial-scale=1">' +
            '<title>مرصد الأبحاث النفسية | د. ميلاد ميخائيل</title>' +
            '<meta name="description" content="أبحاث علم النفس بعرض أكاديمي نقدي وشرح مبسط، مع المصدر الإنجليزي والترجمة العربية وحدود الاستنتاج.">' +
            '<link rel="canonical" href="https://drmilladmikhail.com/research/">' +
            '<link rel="stylesheet" href="/assets/site.css"><style>' + CSS + '</style>' +
            '<script type="application/ld+json">' + json.dumps(res_ld, ensure_ascii=False) + '</script></head><body>')
    page = head + header_for('research/index.html') + body + '<footer class="footer"><div class="wrap"><a href="/articles/">المقالات</a> · <a href="/contact/">تواصل</a></div></footer>' + NAV_JS + SNIPPET + GA4_TAG + '</body></html>'
    output = root / 'research/index.html'
    output.parent.mkdir(parents=True, exist_ok=True)
    page = version_shared_assets(page, root)
    output.write_text(page, encoding='utf-8')
    auto_ld(root)  # same BreadcrumbList data add_analytics gives other pages
    ns = 'http://www.sitemaps.org/schemas/sitemap/0.9'
    ET.register_namespace('', ns)
    path = root / 'sitemap.xml'
    tree = ET.parse(path)
    url = 'https://drmilladmikhail.com/research/'
    if not any(e.text == url for e in tree.findall('.//{' + ns + '}loc')):
        entry = ET.SubElement(tree.getroot(), '{' + ns + '}url')
        ET.SubElement(entry, '{' + ns + '}loc').text = url
        tree.write(path, encoding='utf-8', xml_declaration=True)
    home = root / 'index.html'
    text = home.read_text(encoding='utf-8')
    marker = '<!-- RESEARCH-LINK -->'
    if marker not in text:
        assert '</main>' in text
        # The observatory is linked from the menu (site_header.py), not the homepage.
        home.write_text(text.replace('</main>', marker + '</main>', 1), encoding='utf-8')
    return page

if __name__ == '__main__':
    build()
    build_library()
