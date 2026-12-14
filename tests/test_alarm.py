from decimal import Decimal

from preisalarm.alarm import Verlauf, pruefe

D = Decimal


def test_zielpreis_erreicht():
    alarme = pruefe("Test", D("79.99"), None, zielpreis=D("79.99"))
    assert len(alarme) == 1
    assert "Zielpreis" in alarme[0].grund


def test_preis_gesunken_ueber_mindestrabatt():
    alarme = pruefe("Test", D("90"), D("100"), min_rabatt=5)
    assert len(alarme) == 1
    assert "10.0 %" in alarme[0].grund


def test_kleiner_rabatt_unter_grenze_gibt_keinen_alarm():
    assert pruefe("Test", D("99"), D("100"), min_rabatt=5) == []


def test_preis_gestiegen_gibt_keinen_alarm():
    assert pruefe("Test", D("110"), D("100"), zielpreis=D("50")) == []


def test_beide_alarme_gleichzeitig():
    alarme = pruefe("Test", D("70"), D("100"), zielpreis=D("75"), min_rabatt=5)
    assert len(alarme) == 2


def test_verlauf_speichern_und_laden(tmp_path):
    pfad = tmp_path / "verlauf.json"
    verlauf = Verlauf(pfad)
    assert verlauf.letzter_preis("A") is None
    verlauf.merke("A", D("10.00"))
    verlauf.merke("A", D("9.50"))
    verlauf.speichere()

    neu = Verlauf(pfad)
    assert neu.letzter_preis("A") == D("9.50")
    assert len(neu.daten["A"]) == 2
