# Content priorities (from visitor statistics)

Written every 15 days by the scheduled task «تقرير زوار الموقع» from Cloudflare
Web Analytics. The article, test, glossary, worksheet and translation tasks read
this file before choosing a topic and prefer what ranks higher here — but only
inside their own rules (articles still come from the book, tests only from
validated scales in tests/ROADMAP.md, etc.).

**Updated:** 2026-12-16
**Data basis:** Cloudflare Web Analytics 2026-12-01 → 2026-12-16, compared with 2026-11-16 → 2026-12-01, + the Google Search Console emails of the last 16 days.
**Caution:** traffic is small and sampled (Cloudflare rounds to tens). A page seen "a few times" is a hint, not proof.

## What visitors do (rankings only)

- Visits are **lower than the previous period**, but people who come now open **more pages per visit**.
- The **researchers' library (/research/library/) is now the #1 page**, ahead of the home page. The whole site peaked on 3–4 December, right when the two Arabic PDF references (DSM-5-TR guide, depression treatment guide) went live there, so they are the probable reason (the statistics do not prove it). The likely audience is students and practitioners; downloads themselves are not measured.
- After the library: home page, **worksheets hub**, **tests hub**, brain explorer, /partner/, /questions/, relationship map (new), articles hub.
- **The audience is wider in the Arab world**: Algeria, Lebanon, Morocco, Iraq, Libya and Saudi Arabia now appear clearly next to Egypt and the US. Keep the Egyptian voice, but explain very local words and give non-Egyptian help lines through /help-now/.
- Facebook (mobile app) and direct/WhatsApp-style visits are close to each other as sources; Google is small in Cloudflare, but Search Console reported a new 28-day click record on 2 December.
- **Mobile is about three quarters of visits.** Check every new page on a phone first.
- Single articles are read a little each: narcissistic partner, four attachment styles, life satisfaction. No article stands out this period.
- Topic groups by interest: (1) professional / study references, (2) practical tools (worksheets, tests, maps), (3) relationships & attachment, (4) depression, (5) wellbeing.

## Next article topics (from the book «ليه بنحب اللي بيوجعنا؟»)

Ch. 1, 2, 4, 5 and 6 already have articles. Next:
1. **Ch. 3 — جذورك**: how the family home and first heartbreak shape who we choose (links to /partner/, the attachment test and the four attachment styles article).
2. **Ch. 7 — اختيار صح**: green flags, and how to choose a secure partner (links to /relationship-map/).
3. **Conclusion — عهد مع نفسي**: self-worth and a personal promise in love.
4. **Ch. 6 follow-up — الفقد في الحب**: grieving a relationship that ended.
5. **Ch. 2 follow-up** on attachment in daily life.
In the general editorial calendar, prefer rows that fit the study/reference interest first: «الاختبارات النفسية على النت: نصدقها لحد فين؟», then «أول جلسة علاج نفسي: بيحصل فيها إيه؟» and «دراسة أثبتت: إزاي تقرا خبر علمي».
Every new article should end with one practical next step (a worksheet or a test), because those hubs are what visitors open.

## Next self-tests

The ROADMAP "Next" list is empty: RAS, Mini-SPIN and ASRS were skipped for licence reasons, so do not build them.
1. First propose new public-domain / free-use candidates and verify the permission and exact items from the official source.
2. Prefer, if a free-use scale can be verified: social support, then resilience, then relationship topics.
3. Feature existing tests meanwhile: attachment-style, TIPI, WHO-5, life satisfaction, burnout.

## Glossary terms (add only if not already in /glossary/)

1. التعلّق الخايف المتجنّب (fearful-avoidant attachment) — already prepared, waiting to be published
2. الارتباط الصادم (trauma bonding)
3. القصف بالحب (love bombing)
4. فقدان الاستمتاع (anhedonia) — supports the depression page, the most-opened term this period
5. التشخيص التفريقي (differential diagnosis) — supports the DSM-5-TR guide readers
6. التنشيط السلوكي (behavioral activation) — supports the depression guide readers
7. التعزيز المتقطع (intermittent reinforcement)

## Worksheet topics

Worksheets moved up to the top three pages, so this is worth keeping monthly.
1. خريطة علاقاتي اللي فاتت (map of past relationships, book ch. 1) — already prepared, waiting to be published
2. متابعة خطة الشفاء ٢١ يوم (21-day healing tracker, ch. 6)
3. رسايل البيت عن الحب (family messages about love, ch. 3)
4. رسالة لحد فقدته (a gentle grief-writing sheet)

## English translations — order

1. sadness-vs-depression
2. grief-after-losing-loved-one
3. why-is-it-hard-to-leave
4. emotionally-abusive-partner
(Several adaptations are already prepared and waiting to be published; publish those before translating more.)

## Videos on the home page

No change: /videos/ gets very few direct visits, so the data does not support re-ordering `featured` in assets/videos.json.

## Small site changes made from this report

- The researchers' library now points visitors to the tests, the glossary and the worksheets under the two PDF guides.
- /relationship-map/ was missing from sitemap.xml; added through tools/sitemap_policy.py so Google can find it.
