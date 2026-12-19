"""Write sitemap-images.xml: tells Google which file is his official photo.

Lists the pages that show the official photo (identity_ld.PHOTO) with an
image:image entry, so Google Images ties that photo to his name pages.
Run any time; the output only changes when PHOTO or PAGES change.
"""
from pathlib import Path

import identity_ld

SITE = "https://drmilladmikhail.com"
PAGES = ["/", "/en/", "/about/", "/en/about/"]
OUT = "sitemap-images.xml"


def render(pages=PAGES, photo=identity_ld.PHOTO["contentUrl"]):
    rows = ['<?xml version="1.0" encoding="UTF-8"?>',
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
            'xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">']
    for slug in pages:
        rows.append("  <url><loc>%s%s</loc><image:image><image:loc>%s</image:loc></image:image></url>"
                    % (SITE, slug, photo))
    rows.append("</urlset>")
    return "\n".join(rows) + "\n"


def build(root=Path(".")):
    root = Path(root)
    for slug in PAGES:
        page = root / slug.strip("/") / "index.html" if slug != "/" else root / "index.html"
        if identity_ld.PHOTO["contentUrl"].replace(SITE, "") not in page.read_text(encoding="utf-8"):
            raise SystemExit("%s does not show the official photo" % slug)
    (root / OUT).write_text(render(), encoding="utf-8")


if __name__ == "__main__":
    build()
