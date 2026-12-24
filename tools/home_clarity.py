#!/usr/bin/env python3
"""Apply the reviewed DMMA homepage design; preserve header, SEO, and all other pages."""
from pathlib import Path
import re

HERO = """<section class="hero hero-dark clarity-hero">
  <div class="hero-ambient" aria-hidden="true">
    <span class="hero-arc arc-1"></span>
    <span class="hero-arc arc-2"></span>
  </div>
  <div class="wrap hero-center-wrap">
    <div class="hero-intro">
      <p class="hero-kicker">د. ميلاد ميخائيل <span>· استشاري العلاج النفسي والأسري</span></p>
      <h1 class="hero-name">افهم نفسك… وخد خطوة لحياة أهدى</h1>
      <p class="statement">مقالات مبسطة وأدوات توعوية وتمارين عملية لفهم مشاعرك وعلاقاتك، بالعربي البسيط.</p>
      <div class="actions">
        <a class="btn btn-gold" href="/discover-feelings/">اكتشف مشاعرك</a>
        <a class="btn btn-ghost" href="#concern-title">اختار اللي شاغل بالك</a>
      </div>
      <p class="hero-sub">مش عارف إحساسك؟ اكتبه بكلماتك، وسمّيه، وجرّب خطوة صغيرة. اللي بتكتبه ما بيتبعتش ولا بيتحفظ.</p>
      <p class="hero-sessions">ولو محتاج حد يسمعك بجد، فيه <a href="/sessions/">جلسات نفسية أونلاين لأهلنا في مصر والوطن العربي</a>.</p>
      <ul class="hero-creds" aria-label="عن د. ميلاد باختصار">
        <li>دكتوراه في الصحة النفسية، جامعة قناة السويس</li>
        <li>عضو الجمعية الأمريكية لعلم النفس (APA)</li>
        <li>مؤلف «ليه بنحب اللي بيوجعنا؟»</li>
      </ul>
    </div>

    <div class="hero-cinema" aria-labelledby="reel-h">
      <figure class="hero-video-frame">
        <video controls playsinline preload="none" width="720" height="1280" poster="/assets/home/site-reel-poster.jpg" aria-label="فيديو تعريفي: جولة سريعة في موقع د. ميلاد ميخائيل">
          <source src="/assets/home/site-reel.mp4" type="video/mp4">
          متصفحك مش بيدعم تشغيل الفيديو. <a href="/assets/home/site-reel.mp4">حمّل الفيديو</a>
        </video>
      </figure>
      <div class="hero-cinema-side">
        <div class="hero-reel-copy">
          <p class="hero-reel-kicker">جولة تعريفية · دقيقة واحدة</p>
          <h2 id="reel-h">جولة سريعة في الموقع</h2>
          <p>دقيقة واحدة تعرّفك إيه اللي تلاقيه هنا، وتبدأ منين.</p>
        </div>
        <ul class="h3d-cards" aria-label="أدوات مجانية في الموقع">
          <li><a class="h3d-card" href="/tests/"><span class="h3d-ico" aria-hidden="true"><svg viewBox="0 0 24 24"><path d="M9 11l2 2 4-4"/><rect x="4" y="3" width="16" height="18" rx="3"/></svg></span><span><b>اختبارات نفسية</b><small>مقاييس علمية، والنتيجة فورًا</small></span></a></li>
          <li><a class="h3d-card" href="/exercise/"><span class="h3d-ico" aria-hidden="true"><svg viewBox="0 0 24 24"><path d="m4 16 11-11 4 4L8 20H4zM13 7l4 4"/></svg></span><span><b>تمرين الأسبوع</b><small>خطوة عملية صغيرة كل أسبوع</small></span></a></li>
          <li><a class="h3d-card" href="/articles/"><span class="h3d-ico" aria-hidden="true"><svg viewBox="0 0 24 24"><path d="M4 5a2 2 0 0 1 2-2h13v16H6a2 2 0 0 0-2 2z"/><path d="M4 21V5M9 8h6M9 12h6"/></svg></span><span><b>مقالات مبسّطة</b><small>بالعامية، ومن مراجع علمية</small></span></a></li>
        </ul>
      </div>
    </div>
  </div>
</section>"""

REMOVED = ('discovery-hub', 'guide', 'quick-quiz', 'myth-promo', 'tests-band', 'quote-band')
GLOSSARY = """<section class="section glossary-home" aria-labelledby="glossary-home-title">
  <div class="wrap">
    <h2 id="glossary-home-title">القاموس النفسي</h2>
    <p>إيه الفرق بين الحزن والاكتئاب؟ وهل الحنية على نفسك أنانية؟ افهم المصطلحات بمثال بسيط ومرجع تقدر ترجع له.</p>
    <a class="btn" href="/glossary/">افتح القاموس النفسي</a>
  </div>
</section>"""


def section_pattern(name):
    return (r'<section\b(?=[^>]*\bclass="(?:[^"]*\s)?'
            + re.escape(name) + r'(?=\s|")[^"]*")[^>]*>.*?</section>')


def transform(text):
    if (text.count('<main id="main">') != 1 or '</head>' not in text
            or 'id="concern-title"' not in text):
        raise ValueError('Homepage structure changed; review before applying')
    before, tail = text.split('<main id="main">', 1)
    if tail.count('</main>') != 1:
        raise ValueError('Expected one closing main tag')
    main, after = tail.split('</main>', 1)
    main = re.sub(r'<!-- GROWTH-GUIDE:BEGIN -->.*?<!-- GROWTH-GUIDE:END -->', '', main, flags=re.S)
    for name in REMOVED:
        for match in re.finditer(section_pattern(name), main, flags=re.S):
            if len(re.findall(r'<section\b', match.group(0))) != 1:
                raise ValueError('Nested section requires manual review: ' + name)
        main = re.sub(section_pattern(name), '', main, flags=re.S)
    heroes = list(re.finditer(section_pattern('hero'), main, flags=re.S))
    if len(heroes) != 1 or len(re.findall(r'<section\b', heroes[0].group(0))) != 1:
        raise ValueError('Expected one non-nested homepage hero')
    # Remove separate reel section so the introductory video lives once inside the cinematic hero
    main = re.sub(r'\s*' + section_pattern('home-reel'), '', main, flags=re.S)
    main = re.sub(section_pattern('hero'), lambda _: HERO, main, count=1, flags=re.S)
    import build_your_path
    concerns = list(re.finditer(section_pattern('concern-finder'), main, flags=re.S))
    if len(concerns) != 1 or len(re.findall(r'<section\b', concerns[0].group(0))) != 1:
        raise ValueError('Expected one non-nested concern finder')
    main = re.sub(section_pattern('concern-finder'), lambda _: build_your_path.home_section(),
                  main, count=1, flags=re.S)
    main = re.sub(r'\s*' + section_pattern('glossary-home'), '', main, flags=re.S)
    main = re.sub(r'(<!-- RESEARCH-LINK -->)<div class="wrap"><p><a href="/research/">[^<]*</a></p></div>', r'\1', main)
    text = before + '<main id="main">' + main + '</main>' + after
    stylesheet = '<link rel="stylesheet" href="/assets/home-clarity.css">'
    existing = re.search(r'<link rel="stylesheet" href="/assets/home-clarity\.css(?:\?v=[0-9a-f]+)?">\n?', text)
    redesign = re.search(r'<link rel="stylesheet" href="/assets/home-redesign\.css(?:\?v=[0-9a-f]+)?">', text)
    if redesign:
        tag = existing.group(0).strip() if existing else stylesheet
        if existing and existing.start() > redesign.end() + 4:
            text = text[:existing.start()] + text[existing.end():]
            redesign = re.search(r'<link rel="stylesheet" href="/assets/home-redesign\.css(?:\?v=[0-9a-f]+)?">', text)
            text = text[:redesign.end()] + '\n' + tag + text[redesign.end():]
        elif not existing:
            text = text[:redesign.end()] + '\n' + tag + text[redesign.end():]
    elif not existing:
        text = text.replace('</head>', stylesheet + '\n</head>', 1)
    return text


def apply(root):
    path = Path(root) / 'index.html'
    original = path.read_text(encoding='utf-8')
    updated = transform(original)
    if updated == original:
        return False
    path.write_text(updated, encoding='utf-8')
    return True


if __name__ == '__main__':
    apply(Path(__file__).resolve().parents[1])
