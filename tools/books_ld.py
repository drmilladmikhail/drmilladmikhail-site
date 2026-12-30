#!/usr/bin/env python3
"""All of Dr. Millad Mikhail's books as schema.org Book entities (2026-12-14).

One list, used by the books page (/book/) and the profile pages (/about/, /en/about/),
so search engines and AI assistants see the same ten books, each with its own Amazon
link and the author pointing to https://drmilladmikhail.com/#person.
Titles and links match the visible books page.
"""
SITE = "https://drmilladmikhail.com"
BOOK = SITE + "/book/"
AMZ = "https://www.amazon.com/dp/"


def books(author):
    """author: the Person reference to put in each Book."""
    return [
        {"@type": "Book", "@id": BOOK + "#love-ar", "name": "ليه بنحب اللي بيوجعنا؟", "inLanguage": "ar",
         "bookFormat": "https://schema.org/EBook", "author": author, "image": SITE + "/assets/love-cover-ar.jpg",
         "url": BOOK, "sameAs": [AMZ + "B0HPNCYWWS"], "datePublished": "2026"},
        {"@type": "Book", "@id": BOOK + "#love-en", "name": "Why Do We Love What Hurts Us?", "inLanguage": "en",
         "author": author, "translationOfWork": {"@id": BOOK + "#love-ar"}, "image": SITE + "/assets/love-cover-en.jpg",
         "url": BOOK, "sameAs": [AMZ + "B0HPRPSPWF", AMZ + "B0HPSQM1CV"], "datePublished": "2026"},
        {"@type": "Book", "@id": BOOK + "#battery", "name": "بطاريتي 1%", "inLanguage": "ar",
         "bookFormat": "https://schema.org/EBook", "author": author, "image": SITE + "/assets/battery-cover.jpg",
         "url": BOOK + "#battery", "sameAs": [AMZ + "B0HS9KPSRT"], "datePublished": "2026-11-20"},
        {"@type": "Book", "@id": BOOK + "#science-of-calm", "name": "علم الهدوء", "alternateName": "The Science of Calm",
         "inLanguage": "ar", "bookFormat": "https://schema.org/EBook", "author": author,
         "image": SITE + "/assets/science-of-calm-cover.jpg", "url": SITE + "/science-of-calm/", "sameAs": [AMZ + "B0HXLGDNZ4"],
         "workTranslation": {"@id": BOOK + "#science-of-calm-en"}, "datePublished": "2026-12-24"},
        {"@type": "Book", "@id": BOOK + "#science-of-calm-en", "name": "The Science of Calm",
         "alternateName": "The Science of Calm: How to Understand Your Mind, Manage Your Emotions, and Find Your Inner Peace",
         "inLanguage": "en", "bookFormat": "https://schema.org/EBook", "author": author,
         "translationOfWork": {"@id": BOOK + "#science-of-calm"}, "image": SITE + "/assets/science-of-calm-cover-en.jpg",
         "url": BOOK + "#science-of-calm", "sameAs": [AMZ + "B0HXMTLXDY", "https://books.apple.com/us/book/the-science-of-calm/id6851871465"], "datePublished": "2026-12-24"},
        {"@type": "Book", "@id": BOOK + "#psychology-of-a-champion", "name": "The Psychology of a Champion",
         "alternateName": "The Psychology of a Champion: 7 Everyday Skills for Mental Toughness, Focus and Resilience",
         "inLanguage": "en", "author": author, "image": SITE + "/assets/psychology-of-a-champion-cover.jpg",
         "url": BOOK + "#psychology-of-a-champion", "sameAs": [AMZ + "B0HXXXDQZW", AMZ + "B0HXV3LM1D", "https://books.apple.com/us/book/the-psychology-of-a-champion/id6853363928"],
         "translationOfWork": {"@id": BOOK + "#psychology-of-a-champion-ar"},
         "datePublished": "2026-12-26"},
        {"@type": "Book", "@id": BOOK + "#psychology-of-a-champion-ar", "name": "سيكولوجية البطل",
         "alternateName": "The Psychology of a Champion (Arabic Edition)",
         "inLanguage": "ar", "bookFormat": "https://schema.org/EBook", "author": author,
         "image": SITE + "/assets/psychology-of-a-champion-ar-cover.jpg",
         "url": SITE + "/year-2026/#psychology-of-a-champion-ar", "sameAs": [AMZ + "B0HTKDF3H4"],
         "workTranslation": {"@id": BOOK + "#psychology-of-a-champion"},
         "datePublished": "2026-12-27"},
        {"@type": "Book", "@id": BOOK + "#calm-mind", "name": "Calm Mind: Coloring Book for Adults", "inLanguage": "en",
         "bookFormat": "https://schema.org/Paperback", "author": author, "image": SITE + "/assets/calm-mind-cover.jpg",
         "url": BOOK + "#calm-mind", "sameAs": [AMZ + "B0HVXD2SD6"], "datePublished": "2026-12-10"},
        {"@type": "Book", "@id": BOOK + "#calm-mind-2", "name": "Calm Mind 2: A Peaceful Day: Coloring Book for Adults",
         "inLanguage": "en", "bookFormat": "https://schema.org/Paperback", "author": author,
         "image": SITE + "/assets/calm-mind-2-cover.jpg", "url": BOOK + "#calm-mind-2", "sameAs": [AMZ + "B0HW1MLRRJ"],
         "datePublished": "2026-12-14"},
        {"@type": "Book", "@id": BOOK + "#planner-2027", "name": "The Balanced Mind Planner 2027", "inLanguage": "en",
         "isbn": "9798152065466", "bookFormat": "https://schema.org/Paperback", "author": author,
         "image": SITE + "/assets/planner-2027-cover.jpg", "url": BOOK + "#planner-2027", "sameAs": [AMZ + "B0HVZVMG1M"],
         "datePublished": "2026-12-14"},
    ]
