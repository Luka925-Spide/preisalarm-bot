"""Entscheiden, ob es einen Alarm gibt, und den Preisverlauf speichern."""

import json
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from pathlib import Path


@dataclass
class Alarm:
    artikel: str
    grund: str
    preis: Decimal

    def __str__(self) -> str:
        return f"ALARM {self.artikel}: {self.grund} (jetzt {self.preis} €)"


def pruefe(artikel: str, preis: Decimal, letzter_preis: Decimal | None,
           zielpreis: Decimal | None = None, min_rabatt: float = 0.0) -> list[Alarm]:
    """Gibt alle Alarme für einen Artikel zurück (kann auch leer sein).

    - Zielpreis erreicht: Preis ist kleiner oder gleich dem Wunschpreis.
    - Preis gesunken: billiger als beim letzten Mal, und zwar um mindestens
      min_rabatt Prozent.
    """
    alarme = []
    if zielpreis is not None and preis <= zielpreis:
        alarme.append(Alarm(artikel, f"Zielpreis von {zielpreis} € erreicht", preis))
    if letzter_preis and preis < letzter_preis:
        rabatt = float((letzter_preis - preis) / letzter_preis * 100)
        if rabatt >= min_rabatt:
            alarme.append(Alarm(
                artikel, f"um {rabatt:.1f} % gesunken (vorher {letzter_preis} €)", preis))
    return alarme


class Verlauf:
    """Speichert alle gemessenen Preise in einer JSON-Datei."""

    def __init__(self, pfad: str | Path):
        self.pfad = Path(pfad)
        self.daten = json.loads(self.pfad.read_text("utf-8")) if self.pfad.exists() else {}

    def letzter_preis(self, artikel: str) -> Decimal | None:
        eintraege = self.daten.get(artikel, [])
        return Decimal(eintraege[-1]["preis"]) if eintraege else None

    def merke(self, artikel: str, preis: Decimal, zeit: datetime | None = None):
        zeit = zeit or datetime.now()
        self.daten.setdefault(artikel, []).append(
            {"zeit": zeit.isoformat(timespec="seconds"), "preis": str(preis)})

    def speichere(self):
        self.pfad.write_text(json.dumps(self.daten, indent=2, ensure_ascii=False), "utf-8")
