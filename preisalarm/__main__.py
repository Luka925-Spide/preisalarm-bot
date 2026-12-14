"""Startpunkt: python -m preisalarm

Liest die Watchlist, holt für jeden Artikel den aktuellen Preis,
vergleicht ihn mit dem letzten Preis und meldet Alarme.
"""

import argparse
import json
import sys
import time
from decimal import Decimal
from pathlib import Path

from .alarm import Verlauf, pruefe
from .preis import parse_preis
from .quellen import quelle_fuer, text_aus_html


def ein_durchlauf(watchlist: Path, verlauf_pfad: Path, log_pfad: Path) -> int:
    """Prüft alle Artikel einmal. Gibt die Anzahl der Alarme zurück."""
    artikel_liste = json.loads(watchlist.read_text("utf-8"))
    verlauf = Verlauf(verlauf_pfad)
    anzahl = 0

    for eintrag in artikel_liste:
        name = eintrag["name"]
        try:
            html = quelle_fuer(eintrag, watchlist.parent).lade()
            preis = parse_preis(text_aus_html(html, eintrag["selector"]))
        except Exception as fehler:  # ein kaputter Artikel soll nicht alles stoppen
            print(f"FEHLER bei {name}: {fehler}", file=sys.stderr)
            continue

        ziel = eintrag.get("zielpreis")
        alarme = pruefe(
            name, preis, verlauf.letzter_preis(name),
            zielpreis=Decimal(str(ziel)) if ziel is not None else None,
            min_rabatt=float(eintrag.get("min_rabatt_prozent", 0)),
        )
        verlauf.merke(name, preis)

        print(f"{name}: {preis} €")
        for alarm in alarme:
            print(f"  >> {alarm}")
            with log_pfad.open("a", encoding="utf-8") as log:
                log.write(f"{alarm}\n")
        anzahl += len(alarme)

    verlauf.speichere()
    return anzahl


def main(argv=None):
    parser = argparse.ArgumentParser(description="Preisalarm-Bot")
    parser.add_argument("--watchlist", default="watchlist.json")
    parser.add_argument("--verlauf", default="verlauf.json")
    parser.add_argument("--log", default="alarme.log")
    parser.add_argument("--intervall", type=int, default=0,
                        help="Minuten zwischen zwei Prüfungen (0 = nur einmal)")
    args = parser.parse_args(argv)

    while True:
        ein_durchlauf(Path(args.watchlist), Path(args.verlauf), Path(args.log))
        if args.intervall <= 0:
            break
        time.sleep(args.intervall * 60)


if __name__ == "__main__":
    main()
