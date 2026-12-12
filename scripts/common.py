"""What every page of reliure.me shares: the URL map between languages, the head, the footer,
the phone preview beside the text, and the JSON-LD helpers.

Used by make-pages.py (the generated pages) and finish.py (footers, hreflang and sitemap of
every page, hand-written ones included).
"""
import html
import json

SITE = "https://reliure.me"
STORE = "https://apps.apple.com/app/id6818318860"
LANGS = ["en", "fr", "es"]
LOCALE = {"en": "en_CA", "fr": "fr_CA", "es": "es_MX"}
LANG_NAME = {"en": "English", "fr": "Français", "es": "Español"}
OG_IMAGE = {"en": "og-en.png", "fr": "og-fr.png", "es": "og-en.png"}

e = html.escape

# The same page in each language, as paths from the site root. Hand-written and generated pages alike.
PAGES = [
    {"en": "", "fr": "fr/", "es": "es/"},
    {"en": "whats-new/", "fr": "fr/nouveautes/", "es": "es/novedades/"},
    {"en": "support/", "fr": "fr/assistance/", "es": "es/soporte/"},
    {"en": "privacy/", "fr": "fr/confidentialite/", "es": "es/privacidad/"},
    {"en": "booktok-tracker/", "fr": "fr/suivi-booktok/", "es": "es/seguimiento-booktok/"},
    {"en": "goodreads-alternative/", "fr": "fr/alternative-goodreads/", "es": "es/alternativa-goodreads/"},
    {"en": "storygraph-alternative/", "fr": "fr/alternative-storygraph/", "es": "es/alternativa-storygraph/"},
    {"en": "alternatives/", "fr": "fr/alternatives/", "es": "es/alternativas/"},
] + [
    {"en": f"{x}-alternative/", "fr": f"fr/alternative-{x}/", "es": f"es/alternativa-{x}/"}
    for x in ["hardcover", "fable", "bookly", "basmo", "bookmory", "bookbuddy", "book-tracker", "bookshelf"]
]

# The phone screens captured from the app (scripts/capture-screens.sh), with their description.
SCREEN_ALT = {
    "en": {
        "home": "The home screen: your current book and your progress",
        "update": "Updating your page",
        "statistics": "Statistics: pages read, sessions and streak",
        "bookcase": "Your bookcase: the books of the moment, ready to share",
        "year": "Your year in reading, in covers",
        "milestones": "Levels, milestones and monthly challenges",
        "tropes": "Tagging a book with its tropes",
        "spice": "Rating a book’s spice, from Mild to Scorching",
        "series": "A series in reading order, with the next volume to read",
        "nextread": "The wheel picking your next read",
    },
    "fr": {
        "home": "L’accueil : votre livre en cours et votre progression",
        "update": "Mettre à jour sa page",
        "statistics": "Statistiques : pages lues, sessions et série",
        "bookcase": "Ma bibliothèque : vos lectures du moment, prêtes à partager",
        "year": "Votre année en lecture, en couvertures",
        "milestones": "Niveaux, jalons et défis du mois",
        "tropes": "Associer ses tropes à un livre",
        "spice": "Noter le piquant d’un livre, de Doux à Brûlant",
        "series": "Une série dans l’ordre de lecture, avec le prochain tome à lire",
        "nextread": "La roue qui choisit votre prochaine lecture",
    },
    "es": {
        "home": "La pantalla de inicio: tu libro actual y tu progreso",
        "update": "Anotar tu página",
        "statistics": "Estadísticas: páginas leídas, sesiones y racha",
        "bookcase": "Tu estantería: los libros del momento, listos para compartir",
        "year": "Tu año de lectura, en portadas",
        "milestones": "Niveles, hitos y retos del mes",
        "tropes": "Añadir tropos a un libro",
        "spice": "Valorar el picante de un libro, de Suave a Ardiente",
        "series": "Una saga en orden de lectura, con el siguiente tomo por leer",
        "nextread": "La ruleta que elige tu próxima lectura",
    },
}

T = {
    "en": {
        "skip": "Skip to content", "crumbs": "Breadcrumb", "footer": "Footer", "preview": "Reliure on iPhone",
        "store": "Download on the App Store", "updated": "Last updated: {date}", "questions": "Questions",
        "made": 'Made with {heart} by <a href="https://wibeset.ca">Wibeset</a>. Developed in Canada.', "love": "love",
        "links": [("support/", "Support"), ("privacy/", "Privacy"), ("whats-new/", "What’s new"),
                  ("alternatives/", "Alternatives"), ("goodreads-alternative/", "Goodreads alternative"),
                  ("booktok-tracker/", "BookTok tracker"),
                  ("reading-order/", "Reading order"), ("tropes/", "Tropes"),
                  ("reading-challenge-2027/", "Reading challenge 2027")],
    },
    "fr": {
        "skip": "Aller au contenu", "crumbs": "Fil d’Ariane", "footer": "Pied de page", "preview": "Reliure sur iPhone",
        "store": "Télécharger dans l’App Store", "updated": "Dernière mise à jour : {date}", "questions": "Questions",
        "made": 'Fait avec {heart} par <a href="https://wibeset.ca">Wibeset</a>. Développé au Canada.', "love": "amour",
        "links": [("fr/assistance/", "Assistance"), ("fr/confidentialite/", "Confidentialité"),
                  ("fr/nouveautes/", "Nouveautés"), ("fr/alternatives/", "Alternatives"),
                  ("fr/alternative-goodreads/", "Alternative à Goodreads"),
                  ("fr/suivi-booktok/", "Suivi BookTok"), ("fr/ordre-de-lecture/", "Ordre de lecture"),
                  ("fr/tropes/", "Tropes"), ("fr/defi-lecture-2027/", "Défi lecture 2027")],
    },
    "es": {
        "skip": "Saltar al contenido", "crumbs": "Ruta de navegación", "footer": "Pie de página", "preview": "Reliure en iPhone",
        "store": "Descargar en el App Store", "updated": "Última actualización: {date}", "questions": "Preguntas",
        "made": 'Hecho con {heart} por <a href="https://wibeset.ca">Wibeset</a>. Desarrollado en Canadá.', "love": "amor",
        "links": [("es/soporte/", "Soporte"), ("es/privacidad/", "Privacidad"), ("es/novedades/", "Novedades"),
                  ("es/alternativas/", "Alternativas"), ("es/alternativa-goodreads/", "Alternativa a Goodreads"),
                  ("es/seguimiento-booktok/", "Seguimiento BookTok"),
                  ("es/orden-de-lectura/", "Orden de lectura"), ("es/tropos/", "Tropos"),
                  ("es/reto-de-lectura-2027/", "Reto de lectura 2027")],
    },
}

APPLE = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M16.4 12.6c0-2.6 2.1-3.8 2.2-3.9-1.2-1.8-3.1-2-3.7-2-1.6-.2-3.1.9-3.9.9-.8 0-2-.9-3.4-.9-1.7 0-3.3 1-4.2 2.6-1.8 3.1-.5 7.7 1.3 10.2.9 1.2 1.9 2.6 3.2 2.6 1.3-.1 1.8-.8 3.3-.8 1.6 0 2 .8 3.4.8 1.4 0 2.3-1.3 3.1-2.5 1-1.4 1.4-2.8 1.4-2.9-.1 0-2.7-1-2.7-4.1ZM13.9 4.9c.7-.9 1.2-2.1 1.1-3.3-1 0-2.3.7-3 1.6-.7.8-1.3 2-1.1 3.2 1.1.1 2.3-.6 3-1.5Z"/></svg>')
HEART = ('<svg class="heart" viewBox="0 0 24 22" role="img" aria-label="{love}"><path d="M12 21.6 10.3 20C4.2 14.5 0 10.8 0 6.3 0 2.7 2.8 0 6.3 0c2 0 4 .9 5.7 2.5C13.7.9 15.7 0 17.7 0 21.2 0 24 2.7 24 6.3c0 4.5-4.2 8.2-10.3 13.7Z"/></svg>')


def lang_of(path):
    """The language of a page from its path from the root."""
    first = path.split("/")[0]
    return first if first in ("fr", "es") else "en"


def up(path):
    """The relative way back to the root from a page at `path` ("fr/x/" → "../../")."""
    return "../" * path.count("/")


def app_id(lang):
    """The JSON-LD @id of the app in a language, defined in full on that language's home page."""
    return f"{SITE}/{'' if lang == 'en' else lang + '/'}#app"


def footer(lang, here, alternates, indent="    "):
    """The footer of the page at `here`: the main links, then the same page in the other languages."""
    t, u = T[lang], up(here)
    links = [f'<a href="{STORE}">App Store ↗</a>']
    for p, label in t["links"]:
        current = ' aria-current="page"' if p == here else ""
        links.append(f'<a href="{u}{p}"{current}>{e(label)}</a>')
    for l in LANGS:
        if l != lang and l in alternates:
            links.append(f'<a href="{u}{alternates[l]}" hreflang="{l}" lang="{l}">{LANG_NAME[l]}</a>')
    nav = "\n".join(f"{indent}    {a}" for a in links)
    made = t["made"].format(heart=HEART.format(love=t["love"]))
    return (f'{indent}<footer>\n{indent}  <nav aria-label="{e(t["footer"])}">\n{nav}\n{indent}  </nav>\n'
            f'{indent}  <p>{made}</p>\n{indent}</footer>')


def ld_json(graph):
    return json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False).replace("</", "<\\/")


def picture(lang, here, screen, attrs):
    u = up(here)
    src = f"{u}assets/screens/{lang}/{screen}-dark"
    return (f'<picture><source type="image/avif" srcset="{src}.avif"><img src="{src}.webp" width="750" height="1630" '
            f'alt="{e(SCREEN_ALT[lang][screen])}" {attrs}></picture>')


def shot(lang, here, screen):
    """A phone screen in the text, shown on narrow screens where the preview is hidden."""
    return f'<figure class="device shot">{picture(lang, here, screen, "loading=\"lazy\" decoding=\"async\"")}</figure>'


def preview(lang, here, screens):
    """The phone beside the text: main.js shows the screen of the section being read."""
    imgs = []
    for i, s in enumerate(screens):
        load = 'fetchpriority="high"' if i == 0 else 'loading="lazy"'
        imgs.append("      " + picture(lang, here, s, f'data-screen="{s}" {load} decoding="async"'))
    return (f'  <aside class="preview" aria-label="{e(T[lang]["preview"])}">\n    <div class="device">\n'
            + "\n".join(imgs) + "\n    </div>\n  </aside>")


def store_button(lang):
    return (f'<div class="get"><a class="store" href="{STORE}">{APPLE}{e(T[lang]["store"])}</a></div>')


def head(lang, here, title, description, alternates, graph):
    u = up(here)
    alt = "".join(f'  <link rel="alternate" hreflang="{l}" href="{SITE}/{alternates[l]}">\n' for l in LANGS if l in alternates)
    alt += f'  <link rel="alternate" hreflang="x-default" href="{SITE}/{alternates.get("en", here)}">\n'
    og_alt = "".join(f'  <meta property="og:locale:alternate" content="{LOCALE[l]}">\n'
                     for l in LANGS if l != lang and l in alternates)
    return f"""<!doctype html>
<html lang="{lang}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{e(title)}</title>
  <meta name="description" content="{e(description)}">
  <link rel="canonical" href="{SITE}/{here}">
{alt}  <meta name="color-scheme" content="dark">
  <meta name="theme-color" content="#0a0a0b">
  <meta name="apple-itunes-app" content="app-id=6818318860">
  <link rel="icon" href="{u}favicon.ico" sizes="any">
  <link rel="icon" type="image/png" sizes="32x32" href="{u}assets/favicon-32x32.png">
  <link rel="icon" type="image/png" sizes="16x16" href="{u}assets/favicon-16x16.png">
  <link rel="apple-touch-icon" sizes="180x180" href="{u}assets/apple-touch-icon.png">
  <link rel="manifest" href="{u}site.webmanifest">
  <link rel="preload" href="{u}assets/fonts/headland-one-latin.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="{u}assets/style.min.css">
  <script type="application/ld+json">{ld_json(graph)}</script>
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="Reliure">
  <meta property="og:title" content="{e(title)}">
  <meta property="og:description" content="{e(description)}">
  <meta property="og:url" content="{SITE}/{here}">
  <meta property="og:locale" content="{LOCALE[lang]}">
{og_alt}  <meta property="og:image" content="{SITE}/assets/{OG_IMAGE[lang]}">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta property="og:image:alt" content="{e(title)}">
  <meta name="twitter:card" content="summary_large_image">
  <script>document.documentElement.classList.add("js")</script>
</head>"""


def breadcrumb(lang, here, crumbs):
    """crumbs: [(name, path from root)], the last one being the page itself."""
    u = up(here)
    items = [f'          <li><a href="{u}{"" if lang == "en" else lang + "/"}"><img src="{u}assets/icon-dark.png" width="20" height="20" alt="">Reliure</a></li>']
    for name, path in crumbs[:-1]:
        items.append(f'          <li><a href="{u}{path}">{e(name)}</a></li>')
    items.append(f'          <li aria-current="page">{e(crumbs[-1][0])}</li>')
    return (f'      <nav class="breadcrumb" aria-label="{e(T[lang]["crumbs"])}">\n        <ol>\n'
            + "\n".join(items) + "\n        </ol>\n      </nav>")


def breadcrumb_ld(lang, crumbs):
    home = f"{SITE}/{'' if lang == 'en' else lang + '/'}"
    items = [{"@type": "ListItem", "position": 1, "name": "Reliure", "item": home}]
    for i, (name, path) in enumerate(crumbs, start=2):
        items.append({"@type": "ListItem", "position": i, "name": name, "item": f"{SITE}/{path}"})
    return {"@type": "BreadcrumbList", "itemListElement": items}


def page(lang, here, alternates, title, description, crumbs, article, screens, graph):
    """A whole page: the article on the left, the phone on the right when `screens` is given."""
    assert len(title) <= 60, (here, len(title), title)
    assert len(description) <= 160, (here, len(description), description)
    t = T[lang]
    body = f"""<body>
  <a class="skip" href="#main">{e(t["skip"])}</a>
  <div class="split">
  <main id="main" class="content">
    <article class="legal">
{breadcrumb(lang, here, crumbs)}
{article}
    </article>
{footer(lang, here, alternates)}
  </main>

  <!-- Captured from the simulator with sample data (scripts/capture-screens.sh). main.js shows the screen of the section being read. -->
{preview(lang, here, screens)}
  </div>
  <script src="{up(here)}assets/main.js" defer></script>
</body>
</html>
"""
    return head(lang, here, title, description, alternates, graph) + "\n" + body
