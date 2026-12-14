"""Woher der Bot die Preise holt.

Es gibt zwei Quellen:
- DateiQuelle: liest eine HTML-Datei auf dem eigenen Rechner (für die Demo).
- WebQuelle: lädt eine Webseite, aber nur, wenn die robots.txt der Seite
  das erlaubt. So hält sich der Bot an die Regeln der Shops.
"""

from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin
from urllib.request import Request, urlopen
from urllib.robotparser import RobotFileParser

USER_AGENT = "PreisalarmBot/1.0 (Lernprojekt)"


class NichtErlaubt(PermissionError):
    """Die robots.txt der Seite verbietet den Abruf."""


class ElementNichtGefunden(LookupError):
    """Das gesuchte HTML-Element gibt es auf der Seite nicht."""


class _ElementText(HTMLParser):
    """Sucht das erste Element mit passender id oder class und sammelt seinen Text.

    selector "#preis"  -> Element mit id="preis"
    selector ".price"  -> Element, das die Klasse "price" hat
    """

    def __init__(self, selector: str):
        super().__init__()
        if not selector or selector[0] not in "#.":
            raise ValueError('Selector muss mit "#" (id) oder "." (Klasse) anfangen')
        self.art = "id" if selector[0] == "#" else "class"
        self.name = selector[1:]
        self.tiefe = 0          # > 0, solange wir im gesuchten Element sind
        self.fertig = False
        self.text = []

    def _passt(self, attrs) -> bool:
        werte = dict(attrs)
        if self.art == "id":
            return werte.get("id") == self.name
        return self.name in (werte.get("class") or "").split()

    def handle_starttag(self, tag, attrs):
        if self.fertig:
            return
        if self.tiefe:
            self.tiefe += 1
        elif self._passt(attrs):
            self.tiefe = 1

    def handle_endtag(self, tag):
        if self.tiefe:
            self.tiefe -= 1
            if self.tiefe == 0:
                self.fertig = True

    def handle_data(self, data):
        if self.tiefe and not self.fertig:
            self.text.append(data)


def text_aus_html(html: str, selector: str) -> str:
    """Gibt den Text des Elements zurück, auf das der Selector passt."""
    parser = _ElementText(selector)
    parser.feed(html)
    text = " ".join("".join(parser.text).split())
    if not text:
        raise ElementNichtGefunden(f"Kein Element für {selector!r} gefunden")
    return text


class DateiQuelle:
    def __init__(self, pfad: str | Path):
        self.pfad = Path(pfad)

    def lade(self) -> str:
        return self.pfad.read_text(encoding="utf-8")


class WebQuelle:
    def __init__(self, url: str, robots=None, timeout: int = 15):
        self.url = url
        self.timeout = timeout
        # robots kann in Tests durch ein Fake-Objekt ersetzt werden
        self.robots = robots or self._lade_robots()

    def _lade_robots(self) -> RobotFileParser:
        robots = RobotFileParser(urljoin(self.url, "/robots.txt"))
        robots.read()
        return robots

    def lade(self) -> str:
        if not self.robots.can_fetch(USER_AGENT, self.url):
            raise NichtErlaubt(f"robots.txt verbietet den Abruf von {self.url}")
        anfrage = Request(self.url, headers={"User-Agent": USER_AGENT})
        with urlopen(anfrage, timeout=self.timeout) as antwort:
            zeichensatz = antwort.headers.get_content_charset() or "utf-8"
            return antwort.read().decode(zeichensatz, errors="replace")


def quelle_fuer(eintrag: dict, basis: Path):
    """Baut aus einem Eintrag der Watchlist die passende Quelle."""
    if "url" in eintrag:
        return WebQuelle(eintrag["url"])
    return DateiQuelle(basis / eintrag["datei"])
