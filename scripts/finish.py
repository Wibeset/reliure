#!/usr/bin/env python3
"""Bring every page of reliure.me in step, hand-written and generated alike:

- the bar at the top and the footer in columns, the same on every page (404.html included)
- the hreflang links and og:locale:alternate of the pages in site.PAGES (en, fr, es)
- the share image (og:image) of every page, its own (scripts/make-og.mjs)
- sitemap.xml, from each page's canonical URL, hreflang links and dateModified
- a check: titles of 60 characters or less, descriptions of 160 or less, one canonical each, a share image that exists
  and that no other page uses

Run after make-pages.py and make-og.mjs, or after editing a hand-written page (with make-og.mjs first if its
heading changed):

    python3 scripts/finish.py
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as s  # noqa: E402

SKIP = {"404.html"}


def pages():
    for f in sorted(ROOT.rglob("index.html")):
        rel = f.relative_to(ROOT)
        if rel.parts[0] in ("scripts", "assets", "node_modules") or rel.parts[0].startswith("."):
            continue
        here = "" if len(rel.parts) == 1 else "/".join(rel.parts[:-1]) + "/"
        yield f, here


def alternates_of(text, here):
    found = dict(re.findall(r'<link rel="alternate" hreflang="(en|fr|es)" href="https://reliure\.me/([^"]*)">', text))
    for group in s.PAGES:
        if here in group.values():
            return dict(group)
    return found or {s.lang_of(here): here}


def set_hreflang(text, alternates, lang):
    block = "".join(f'  <link rel="alternate" hreflang="{l}" href="{s.SITE}/{alternates[l]}">\n' for l in s.LANGS if l in alternates)
    block += f'  <link rel="alternate" hreflang="x-default" href="{s.SITE}/{alternates.get("en", next(iter(alternates.values())))}">\n'
    text = re.sub(r'  <link rel="alternate" hreflang="[^"]+" href="[^"]+">\n', "", text)
    text = re.sub(r'(  <link rel="canonical" href="[^"]+">\n)', lambda m: m.group(1) + block, text, count=1)
    og = "".join(f'  <meta property="og:locale:alternate" content="{s.LOCALE[l]}">\n' for l in s.LANGS if l != lang and l in alternates)
    text = re.sub(r'  <meta property="og:locale:alternate" content="[^"]+">\n', "", text)
    text = re.sub(r'(  <meta property="og:locale" content="[^"]+">\n)', lambda m: m.group(1) + og, text, count=1)
    return text


def modernize(text, lang):
    """The hand-written pages in the home page's layout (December 2026), as common.page() writes the generated ones:
    the words and the phone on the centred grid, the phone on the app's halo; the text pages on the same grid."""
    text = text.replace('<div class="split">', '<div class="wrap page-split">')
    text = text.replace('<main id="main" class="content">', '<main id="main" class="page-words">')
    text = text.replace('<main id="main">', '<main id="main" class="wrap">')
    text = text.replace('<main id="main" class="legal not-found">', '<main id="main" class="wrap legal not-found">')
    m = re.search(r'\n  <aside class="preview" aria-label="([^"]*)">\s*<div class="device">\n(.*?)\n\s*</div>\s*</aside>', text, re.S)
    if m:
        imgs = [line for line in m.group(2).split("\n") if line.strip()]
        text = text[:m.start()] + "\n" + s.phone(lang, m.group(1), imgs) + text[m.end():]
    return text


def set_topbar(text, lang, here, alternates, root=None):
    """The bar at the top, right after the skip link (replacing the one already there)."""
    text = re.sub(r'\n *<header class="top[^"]*">.*?</header>', "", text, flags=re.S)
    m = re.search(r'\n *<a class="skip" href="#main">[^<]*</a>', text)
    if not m:
        return text
    return text[:m.end()] + "\n" + s.topbar(lang, here, alternates, root) + text[m.end():]


def set_footer(text, lang, here, alternates, root=None):
    """The footer in columns at the bottom of the page, before the script: wherever the old one stood (inside the
    column of words on the pages with a phone), it now spans the page."""
    text = re.sub(r'\n *<div class="(?:wrap|foot-wrap)">\s*<footer class="site-footer">.*?</footer>\s*</div>', "", text, flags=re.S)
    text = re.sub(r"\n *<footer>.*?</footer>", "", text, flags=re.S)
    m = re.search(r'\n *<script src="[^"]*assets/main\.js"', text) or re.search(r"\n</body>", text)
    return text[:m.start()] + "\n\n" + s.footer(lang, here, alternates, root) + "\n" + text[m.start():]


def main():
    problems, entries, images = [], [], {}
    for f, here in pages():
        text = f.read_text()
        lang = s.lang_of(here)
        alternates = alternates_of(text, here)
        new = modernize(text, lang)
        new = set_hreflang(new, alternates, lang)
        new = set_topbar(new, lang, here, alternates)
        new = set_footer(new, lang, here, alternates)
        image = s.og_image(here)
        new = re.sub(r'(<meta property="og:image" content=")[^"]*"', lambda m: f'{m.group(1)}{s.SITE}/{image}"', new)
        new = re.sub(r"\n{3,}", "\n\n", new)
        if new != text:
            f.write_text(new)
        if f'<meta property="og:image" content="{s.SITE}/{image}">' not in new:
            problems.append(f"no og:image: {here}")
        if not (ROOT / image).exists():
            problems.append(f"missing {image}: run node scripts/make-og.mjs {here}")
        elif here != s.home_of(lang):
            same = images.setdefault((ROOT / image).read_bytes(), here)
            if same != here:
                problems.append(f"same share image: {here} and {same}")
        title = re.search(r"<title>(.*?)</title>", new, re.S).group(1)
        desc = re.search(r'<meta name="description" content="([^"]*)"', new).group(1)
        import html
        if len(html.unescape(title)) > 60:
            problems.append(f"title {len(html.unescape(title))}: {here} {html.unescape(title)}")
        if len(html.unescape(desc)) > 160:
            problems.append(f"description {len(html.unescape(desc))}: {here}")
        canon = re.findall(r'<link rel="canonical" href="([^"]+)"', new)
        if canon != [f"{s.SITE}/{here}"]:
            problems.append(f"canonical: {here} {canon}")
        if re.search(r'<meta name="robots" content="[^"]*noindex', new):
            continue
        dates = re.findall(r'"dateModified": "(\d{4}-\d\d-\d\d)"', new)
        entries.append((here, max(dates) if dates else None, alternates))

    page404 = ROOT / "404.html"
    text = page404.read_text()
    new = set_footer(set_topbar(modernize(text, "en"), "en", "", {"en": "", "fr": "fr/", "es": "es/"}, "/"), "en", "", {"en": "", "fr": "fr/", "es": "es/"}, "/")
    new = re.sub(r"\n{3,}", "\n\n", new)
    if new != text:
        page404.write_text(new)

    order = {p: i for i, p in enumerate(v for g in s.PAGES for v in g.values())}
    entries.sort(key=lambda e: (order.get(e[0], len(order)), e[0]))
    out = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
    for here, date, alternates in entries:
        out.append("  <url>")
        out.append(f"    <loc>{s.SITE}/{here}</loc>")
        if date:
            out.append(f"    <lastmod>{date}</lastmod>")
        if len(alternates) > 1:
            for l in s.LANGS:
                if l in alternates:
                    out.append(f'    <xhtml:link rel="alternate" hreflang="{l}" href="{s.SITE}/{alternates[l]}"/>')
            out.append(f'    <xhtml:link rel="alternate" hreflang="x-default" href="{s.SITE}/{alternates.get("en")}"/>')
        out.append("  </url>")
    out.append("</urlset>")
    (ROOT / "sitemap.xml").write_text("\n".join(out) + "\n")
    print(f"{len(entries)} pages in sitemap.xml")
    for p in problems:
        print("!", p)


if __name__ == "__main__":
    main()
