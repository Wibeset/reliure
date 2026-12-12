"""When a page last changed: its date moves only when the page's own content changes.

Each page has a key (its path) and a fingerprint of its content in modified.json. A build that
leaves the content as it was keeps the old date, so a template or footer change doesn't re-date
every page, and the sitemap's lastmod keeps meaning something.
"""
import datetime
import hashlib
import json
import re
from pathlib import Path

FILE = Path(__file__).with_name("modified.json")
_dates = json.loads(FILE.read_text()) if FILE.exists() else {}

MONTHS = {
    "en": ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
           "November", "December"],
    "fr": ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre",
           "novembre", "décembre"],
    "es": ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre",
           "noviembre", "diciembre"],
}


def date(key, content):
    """The page's modification date (ISO): today if its content is new or changed, else the stored date."""
    fingerprint = hashlib.sha256(
        json.dumps(content, sort_keys=True, ensure_ascii=False, default=str).encode()).hexdigest()[:16]
    stored = _dates.get(key)
    if stored and stored[0] == fingerprint:
        return stored[1]
    _dates[key] = [fingerprint, datetime.date.today().isoformat()]
    return _dates[key][1]


def save():
    FILE.write_text(json.dumps(_dates, indent=1, sort_keys=True, ensure_ascii=False) + "\n")


def label(lang, iso):
    """The date as it reads on the page: December 11, 2026 / 11 décembre 2026 / 11 de diciembre de 2026."""
    y, m, d = (int(x) for x in iso.split("-"))
    month = MONTHS[lang][m - 1]
    if lang == "en":
        return f"{month} {d}, {y}"
    if lang == "fr":
        return f"{'1er' if d == 1 else d} {month} {y}"
    return f"{d} de {month} de {y}"


def page_date(file):
    """The dateModified a built page declares, for the sitemap's lastmod."""
    m = re.search(r'"dateModified": "(\d{4}-\d\d-\d\d)"', Path(file).read_text())
    return m.group(1) if m else None
