#!/usr/bin/env python3
"""Build the generated pages of reliure.me in English, French and Spanish:

- the reading orders: a hub and one page per series (data: scripts/content/series/*.json)
- the tropes: a hub of the app's catalog and one page per trope (scripts/content/tropes/*.json)
- the 2027 reading challenge and the pages by use (scripts/content/guides.py)

Then run scripts/make-og.mjs, which draws each page's share image, and scripts/finish.py, which refreshes the
footer, hreflang, share image and sitemap of every page.

    python3 scripts/make-pages.py && node scripts/make-og.mjs && python3 scripts/finish.py
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent / "content"))
import modified  # noqa: E402
import common as s  # noqa: E402
from guides import GUIDES, UI  # noqa: E402

e = s.e
LANGS = s.LANGS
CONTENT = Path(__file__).resolve().parent / "content"

SERIES = {p.stem: json.loads(p.read_text()) for p in sorted((CONTENT / "series").glob("*.json"))}
TROPES = {p.stem: json.loads(p.read_text()) for p in sorted((CONTENT / "tropes").glob("*.json")) if not p.stem.startswith("_")}
CATALOG = json.loads((CONTENT / "tropes" / "_catalog.json").read_text())

HUB = {
    "order": {"en": "reading-order/", "fr": "fr/ordre-de-lecture/", "es": "es/orden-de-lectura/"},
    "tropes": {"en": "tropes/", "fr": "fr/tropes/", "es": "es/tropos/"},
}
GROUPS = ["romantasy", "fantasy", "young-adult", "romance", "classics"]
GENRES = ["romance", "fantasy", "thriller"]

written = []


def write(path, content):
    f = ROOT / path / "index.html"
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(content)
    written.append(path)


def date_line(lang, iso):
    return f'      <p class="updated">{e(UI[lang]["updated"].format(date=modified.label(lang, iso)))}</p>'


def webpage(lang, here, title, description, iso, **extra):
    node = {"@type": "WebPage", "@id": f"{s.SITE}/{here}", "url": f"{s.SITE}/{here}", "name": title,
            "description": description, "inLanguage": lang, "dateModified": iso,
            "isPartOf": {"@id": f"{s.SITE}/#website"}}
    node.update(extra)
    return node


def faq(lang, items, indent="      "):
    """The questions, as text and as FAQPage."""
    out = [f'{indent}<section>', f'{indent}  <h2>{e(s.T[lang]["questions"])}</h2>']
    for q in items:
        out.append(f'{indent}  <h3>{e(q["q"])}</h3>')
        out.append(f'{indent}  <p>{q["a"]}</p>')
    out.append(f'{indent}</section>')
    ld = {"@type": "FAQPage", "inLanguage": lang, "mainEntity": [
        {"@type": "Question", "name": q["q"], "acceptedAnswer": {"@type": "Answer", "text": strip(q["a"])}} for q in items]}
    return "\n".join(out), ld


def strip(text):
    import re
    return re.sub(r"<[^>]+>", "", text)


def cta(lang, here, screen, h2, text):
    """The section that brings the reader to the app, with the App Store button."""
    return (f'      <section data-screen="{screen}">\n        <h2>{e(h2)}</h2>\n        <p>{text}</p>\n'
            f'        {s.store_button(lang)}\n      </section>')


def book_title(book, lang):
    return book["title"].get(lang) or book["title"]["en"]


def trope_name(tid, lang):
    return CATALOG[tid]["name"][lang]


def trope_path(tid, lang):
    return HUB["tropes"][lang] + tid + "/"


def series_path(slug, lang):
    return HUB["order"][lang] + slug + "/"


# ---------------------------------------------------------------------------------------------
# Reading orders


def series_page(slug, lang):
    d, u = SERIES[slug], UI[lang]
    t = d["text"][lang]
    here = series_path(slug, lang)
    alternates = {l: series_path(slug, l) for l in LANGS}
    name = d["name"][lang]
    books = d["books"]
    iso = modified.date(here, {"d": d, "ui": u["series"]})
    novels = [b for b in books if b["kind"] == "novel"]

    rows = []
    for b in books:
        kind = u["series"]["kinds"][b["kind"]]
        title = e(book_title(b, lang))
        original = ""
        if lang != "en" and b["title"].get(lang) and b["title"][lang] != b["title"]["en"]:
            original = f'<br><span class="note">{e(b["title"]["en"])}</span>'
        note = f'<br><span class="note">{e(b["note"][lang])}</span>' if b.get("note") else ""
        rows.append(f'            <tr><th scope="row">{e(b["number"]) or "—"}</th><td>{title}{original}{note}</td>'
                    f'<td>{b["year"]}</td><td>{e(kind)}</td></tr>')
    table = (f'        <div class="table-scroll">\n          <table class="compare">\n            <thead><tr>'
             + "".join(f'<th scope="col">{e(h)}</th>' for h in u["series"]["columns"])
             + '</tr></thead>\n          <tbody>\n' + "\n".join(rows) + "\n          </tbody>\n          </table>\n        </div>")
    untranslated = any(lang in b.get("untranslated", []) for b in books)
    source = d["source"]
    notes = [u["series"]["source"].format(link=f'<a href="{e(source["url"])}" rel="noopener">{e(source["label"][lang])}</a>')]
    if untranslated:
        notes.append(u["series"]["untranslated"])
    note = f'        <p class="note">{" ".join(notes)}</p>'

    others = ""
    for order in d.get("other_orders", []):
        by_en = {b["title"]["en"]: b for b in books}
        items = "\n".join(f"          <li>{e(book_title(by_en[x], lang))}</li>" for x in order["titles"] if x in by_en)
        others += f'      <section>\n        <h2>{e(order["name"][lang])}</h2>\n        <ol>\n{items}\n        </ol>\n      </section>\n'

    tropes = [tid for tid in d.get("tropes", []) if tid in CATALOG]
    trope_links = ", ".join(
        f'<a href="{s.up(here)}{trope_path(tid, lang)}">{e(trope_name(tid, lang))}</a>' if tid in TROPES
        else e(trope_name(tid, lang)) for tid in tropes)
    tropes_html = (f'\n        <p>{u["series"]["tropes"].format(tropes=trope_links)}</p>' if tropes else "")

    same = [x for x in SERIES if x != slug and SERIES[x]["group"] == d["group"]]
    more = same + [x for x in SERIES if x != slug and x not in same]
    more_links = "\n".join(f'          <li><a href="{s.up(here)}{series_path(x, lang)}">{e(SERIES[x]["text"][lang]["h1"])}</a></li>'
                           for x in more[:6])

    faq_html, faq_ld = faq(lang, t["faq"])
    article = f"""      <section class="intro" data-screen="series">
        <h1>{e(t["h1"])}</h1>
{date_line(lang, iso)}
        <p class="lede">{t["lede"]}</p>
        {s.store_button(lang)}
      </section>
      <section data-screen="series">
        <h2>{e(u["series"]["table"].format(name=name))}</h2>
{table}
{note}
      </section>
{others}      <section>
        <h2>{e(u["series"]["about"].format(name=name))}</h2>
        {t["about"]}{tropes_html}
      </section>
      <section>
        <h2>{e(u["series"]["advice"])}</h2>
        {t["advice"]}
      </section>
{cta(lang, here, "home", u["series"]["cta_h2"].format(name=name), u["series"]["cta"].format(name=name))}
{faq_html}
      <section>
        <h2>{e(u["series"]["more"])}</h2>
        <ul>
{more_links}
          <li><a href="{s.up(here)}{HUB["order"][lang]}">{e(u["series"]["all"])}</a></li>
        </ul>
      </section>"""

    crumbs = [(u["series"]["hub"], HUB["order"][lang]), (name if len(name) < 40 else d.get("short") or name, here)]
    item_list = {"@type": "ItemList", "name": t["h1"], "numberOfItems": len(books), "itemListElement": [
        {"@type": "ListItem", "position": i, "item": {"@type": "Book", "name": book_title(b, lang),
                                                       "author": {"@type": "Person", "name": d["author"]},
                                                       "datePublished": str(b["year"]), "inLanguage": lang}}
        for i, b in enumerate(books, start=1)]}
    graph = [
        webpage(lang, here, t["title"], t["description"], iso,
                about={"@type": "BookSeries", "name": name, "author": {"@type": "Person", "name": d["author"]}},
                isBasedOn=source["url"], mainEntity=item_list),
        s.breadcrumb_ld(lang, crumbs), faq_ld,
    ]
    write(here, s.page(lang, here, alternates, t["title"], t["description"], crumbs, article,
                       ["series", "home"], graph, ad="series"))
    return len(novels)


def series_hub(lang):
    u = UI[lang]["order_hub"]
    here = HUB["order"][lang]
    alternates = HUB["order"]
    iso = modified.date(here, {"u": u, "series": {k: v["text"][lang]["h1"] for k, v in SERIES.items()}})
    sections = []
    for g in GROUPS:
        members = [x for x in SERIES if SERIES[x]["group"] == g]
        if not members:
            continue
        items = []
        for x in sorted(members, key=lambda x: SERIES[x]["name"][lang].lower()):
            d = SERIES[x]
            count = sum(1 for b in d["books"] if b["kind"] == "novel")
            meta = u["meta"].format(author=d["author"], n=count, status=u["status"][d["status"]])
            items.append(f'          <li><a href="{s.up(here)}{series_path(x, lang)}">{e(d["name"][lang])}</a> — {e(meta)}</li>')
        sections.append(f'      <section>\n        <h2>{e(u["groups"][g])}</h2>\n        <ul>\n' + "\n".join(items)
                        + "\n        </ul>\n      </section>")
    article = f"""      <section class="intro" data-screen="series">
        <h1>{e(u["h1"])}</h1>
{date_line(lang, iso)}
        <p class="lede">{u["lede"]}</p>
        {s.store_button(lang)}
      </section>
{chr(10).join(sections)}
{cta(lang, here, "series", u["cta_h2"], u["cta"])}"""
    crumbs = [(UI[lang]["series"]["hub"], here)]
    item_list = {"@type": "ItemList", "name": u["h1"], "itemListElement": [
        {"@type": "ListItem", "position": i, "name": SERIES[x]["text"][lang]["h1"], "url": f"{s.SITE}/{series_path(x, lang)}"}
        for i, x in enumerate(SERIES, start=1)]}
    graph = [webpage(lang, here, u["title"], u["description"], iso, mainEntity=item_list), s.breadcrumb_ld(lang, crumbs)]
    write(here, s.page(lang, here, alternates, u["title"], u["description"], crumbs, article, ["series", "home"], graph, ad="series"))


# ---------------------------------------------------------------------------------------------
# Tropes


def trope_page(tid, lang):
    d, u = TROPES[tid], UI[lang]["trope"]
    t = d["text"][lang]
    here = trope_path(tid, lang)
    alternates = {l: trope_path(tid, l) for l in LANGS}
    name = d["name"][lang]
    # In the middle of a sentence: « The best enemies to lovers books », « The best dragon books ».
    mid = "dragon" if (tid, lang) == ("dragons", "en") else name[0].lower() + name[1:]
    iso = modified.date(here, {"d": d, "ui": u})
    items = []
    for b in d["books"]:
        audience = u["audience"][b["audience"]]
        items.append(f'          <li><strong>{e(book_title(b, lang))}</strong>, {e(b["author"])} ({b["year"]}, {e(audience)}). '
                     f'{e(b["why"][lang])}</li>')
    untranslated = any(lang in b.get("untranslated", []) for b in d["books"])
    note = f'\n        <p class="note">{u["untranslated"]}</p>' if untranslated else ""
    related = [r for r in d.get("related", []) if r in CATALOG]
    related_links = "\n".join(
        f'          <li><a href="{s.up(here)}{trope_path(r, lang)}">{e(trope_name(r, lang))}</a></li>' if r in TROPES
        else f'          <li>{e(trope_name(r, lang))}</li>' for r in related)
    series_links = [x for x in SERIES if tid in SERIES[x].get("tropes", [])]
    series_html = ""
    if series_links:
        links = ", ".join(f'<a href="{s.up(here)}{series_path(x, lang)}">{e(SERIES[x]["name"][lang])}</a>' for x in series_links[:6])
        series_html = f'\n        <p>{u["series"].format(name=e(mid), links=links)}</p>'
    faq_html, faq_ld = faq(lang, t["faq"])
    article = f"""      <section class="intro" data-screen="tropes">
        <h1>{e(t["h1"])}</h1>
{date_line(lang, iso)}
        <p class="lede">{t["lede"]}</p>
        {s.store_button(lang)}
      </section>
      <section data-screen="tropes">
        <h2>{e(u["meaning"].format(name=name[0].lower() + name[1:]))}</h2>
        {t["meaning"]}
      </section>
      <section data-screen="tropes">
        <h2>{e(u["books"].format(name=mid))}</h2>
        <ol>
{chr(10).join(items)}
        </ol>{note}
      </section>
      <section>
        <h2>{e(u["more"].format(name=mid))}</h2>
        {t["tips"]}{series_html}
      </section>
{cta(lang, here, "spice", u["cta_h2"].format(name=mid), u["cta"].format(name=e(mid)))}
{faq_html}
      <section>
        <h2>{e(u["related"])}</h2>
        <ul>
{related_links}
          <li><a href="{s.up(here)}{HUB["tropes"][lang]}">{e(u["all"])}</a></li>
        </ul>
      </section>"""
    crumbs = [(UI[lang]["trope_hub"]["crumb"], HUB["tropes"][lang]), (name, here)]
    item_list = {"@type": "ItemList", "name": u["books"].format(name=mid), "itemListElement": [
        {"@type": "ListItem", "position": i, "item": {"@type": "Book", "name": book_title(b, lang),
                                                       "author": {"@type": "Person", "name": b["author"]},
                                                       "datePublished": str(b["year"])}}
        for i, b in enumerate(d["books"], start=1)]}
    graph = [webpage(lang, here, t["title"], t["description"], iso, about={"@type": "Thing", "name": name},
                     mainEntity=item_list), s.breadcrumb_ld(lang, crumbs), faq_ld]
    write(here, s.page(lang, here, alternates, t["title"], t["description"], crumbs, article,
                       ["tropes", "spice"], graph, ad="tropes"))


def trope_hub(lang):
    u = UI[lang]["trope_hub"]
    here = HUB["tropes"][lang]
    iso = modified.date(here, {"u": u, "c": CATALOG, "pages": sorted(TROPES)})
    sections = []
    for g in GENRES:
        items = []
        for tid, c in CATALOG.items():
            if c["genre"] != g:
                continue
            label = (f'<a href="{s.up(here)}{trope_path(tid, lang)}">{e(c["name"][lang])}</a>' if tid in TROPES
                     else f'<strong>{e(c["name"][lang])}</strong>')
            items.append(f'          <li>{label}: {e(c["definition"][lang])}</li>' if lang == "en"
                         else f'          <li>{label}{u["colon"]}{e(c["definition"][lang])}</li>')
        sections.append(f'      <section>\n        <h2>{e(u["genres"][g])}</h2>\n        <ul>\n' + "\n".join(items)
                        + "\n        </ul>\n      </section>")
    article = f"""      <section class="intro" data-screen="tropes">
        <h1>{e(u["h1"])}</h1>
{date_line(lang, iso)}
        <p class="lede">{u["lede"]}</p>
        {s.store_button(lang)}
      </section>
{chr(10).join(sections)}
{cta(lang, here, "spice", u["cta_h2"], u["cta"])}"""
    crumbs = [(u["crumb"], here)]
    item_list = {"@type": "ItemList", "name": u["h1"], "itemListElement": [
        {"@type": "ListItem", "position": i, "name": TROPES[x]["name"][lang], "url": f"{s.SITE}/{trope_path(x, lang)}"}
        for i, x in enumerate(TROPES, start=1)]}
    graph = [webpage(lang, here, u["title"], u["description"], iso, mainEntity=item_list), s.breadcrumb_ld(lang, crumbs)]
    write(here, s.page(lang, here, HUB["tropes"], u["title"], u["description"], crumbs, article, ["tropes", "spice"], graph, ad="tropes"))


# ---------------------------------------------------------------------------------------------
# Guides: the reading challenge and the pages by use


def guide_page(key, lang):
    g = GUIDES[key]
    t = g[lang]
    here = g["paths"][lang]
    iso = modified.date(here, t)
    sections = []
    for i, sec in enumerate(t["sections"]):
        screen = sec.get("screen")
        attr = f' data-screen="{screen}"' if screen else ""
        pic = f'\n        {s.shot(lang, here, screen)}' if screen and sec.get("shot", True) and not g.get("ad") else ""
        sections.append(f'      <section{attr}>\n        <h2>{e(sec["h2"])}</h2>\n        {sec["html"]}{pic}\n      </section>')
    links = "\n".join(f'          <li><a href="{s.up(here)}{GUIDES[k]["paths"][lang]}">{e(GUIDES[k][lang]["h1"])}</a></li>'
                      for k in GUIDES if k != key)
    faq_html, faq_ld = faq(lang, t["faq"])
    first = g["screens"][0]
    article = f"""      <section class="intro" data-screen="{first}">
        <h1>{e(t["h1"])}</h1>
{date_line(lang, iso)}
        <p class="lede">{t["lede"]}</p>
        {s.store_button(lang)}
      </section>
{chr(10).join(sections)}
{faq_html}
      <section>
        <h2>{e(UI[lang]["guides_more"])}</h2>
        <ul>
{links}
        </ul>
      </section>"""
    crumbs = [(t["crumb"], here)]
    graph = [webpage(lang, here, t["title"], t["description"], iso, about={"@id": s.app_id(lang)}),
             s.breadcrumb_ld(lang, crumbs), faq_ld]
    if g.get("howto"):
        graph.append({"@type": "HowTo", "name": t["h1"], "inLanguage": lang, "step": [
            {"@type": "HowToStep", "position": i, "text": strip(step)} for i, step in enumerate(t["steps"], start=1)]})
    write(here, s.page(lang, here, g["paths"], t["title"], t["description"], crumbs, article, g["screens"], graph, g.get("ad")))


def main():
    for lang in LANGS:
        for slug in SERIES:
            series_page(slug, lang)
        series_hub(lang)
        for tid in TROPES:
            trope_page(tid, lang)
        trope_hub(lang)
        for key in GUIDES:
            guide_page(key, lang)
    modified.save()
    print(f"{len(written)} pages written")


if __name__ == "__main__":
    main()
