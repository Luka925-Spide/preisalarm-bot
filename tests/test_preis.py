from decimal import Decimal

import pytest

from preisalarm.preis import KeinPreisGefunden, parse_preis


@pytest.mark.parametrize("text, erwartet", [
    ("89,99 €", "89.99"),
    ("1.299,00 €", "1299.00"),
    ("€ 49,90", "49.90"),
    ("$1,299.99", "1299.99"),
    ("1.299,-", "1299.00"),
    ("1299", "1299.00"),
    ("12.5", "12.50"),
    ("Jetzt nur 7,5 Euro!", "7.50"),
    ("2 499,95 €", "2499.95"),
])
def test_verschiedene_schreibweisen(text, erwartet):
    assert parse_preis(text) == Decimal(erwartet)


def test_ohne_zahl_gibt_fehler():
    with pytest.raises(KeinPreisGefunden):
        parse_preis("ausverkauft")
