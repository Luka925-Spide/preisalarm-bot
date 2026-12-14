import json

import pytest

from preisalarm.__main__ import ein_durchlauf
from preisalarm.quellen import (DateiQuelle, ElementNichtGefunden, NichtErlaubt,
                                WebQuelle, text_aus_html)

HTML = """
<div class="produkt">
  <span class="price aktuell"> 1.299,00 € </span>
  <span id="preis"><b>89</b>,99 €</span>
</div>
"""


def test_element_ueber_id():
    assert text_aus_html(HTML, "#preis") == "89,99 €"


def test_element_ueber_klasse():
    assert text_aus_html(HTML, ".price") == "1.299,00 €"


def test_fehlendes_element():
    with pytest.raises(ElementNichtGefunden):
        text_aus_html(HTML, "#gibtsnicht")


def test_dateiquelle(tmp_path):
    datei = tmp_path / "seite.html"
    datei.write_text(HTML, encoding="utf-8")
    assert "89" in DateiQuelle(datei).lade()


class VerbotsRobots:
    """Tut so, als ob die robots.txt alles verbietet."""

    def can_fetch(self, agent, url):
        return False


def test_webquelle_respektiert_robots_txt():
    quelle = WebQuelle("https://shop.example/produkt", robots=VerbotsRobots())
    with pytest.raises(NichtErlaubt):
        quelle.lade()


def test_ganzer_durchlauf_mit_preissenkung(tmp_path, capsys):
    seite = tmp_path / "seite.html"
    watchlist = tmp_path / "watchlist.json"
    watchlist.write_text(json.dumps([
        {"name": "Demo", "datei": "seite.html", "selector": "#preis", "min_rabatt_prozent": 5}
    ]), encoding="utf-8")

    seite.write_text('<span id="preis">100,00 €</span>', encoding="utf-8")
    assert ein_durchlauf(watchlist, tmp_path / "v.json", tmp_path / "a.log") == 0

    seite.write_text('<span id="preis">80,00 €</span>', encoding="utf-8")
    assert ein_durchlauf(watchlist, tmp_path / "v.json", tmp_path / "a.log") == 1
    assert "20.0 %" in (tmp_path / "a.log").read_text(encoding="utf-8")
