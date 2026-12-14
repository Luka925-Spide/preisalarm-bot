"""Preise aus Text lesen.

Shops schreiben Preise sehr unterschiedlich: "1.299,99 €", "€ 49,90",
"$1,299.99" oder "1.299,-". Diese Datei macht daraus eine saubere Zahl.
"""

import re
from decimal import Decimal, InvalidOperation

# Erste Ziffer, danach beliebig viele Ziffern, Punkte, Kommas oder Leerzeichen
_ZAHL = re.compile(r"\d[\d.,   ]*")


class KeinPreisGefunden(ValueError):
    """Wird geworfen, wenn im Text keine Zahl steht."""


def parse_preis(text: str) -> Decimal:
    """Wandelt einen Preis-Text in eine Dezimalzahl mit 2 Nachkommastellen um.

    Regeln:
    - Stehen Punkt und Komma drin, ist das hintere Zeichen das Dezimalzeichen.
    - Steht nur eins von beiden drin und danach kommen genau 3 Ziffern,
      ist es ein Tausenderpunkt ("1.299" = 1299). Sonst ist es das
      Dezimalzeichen ("49,9" = 49,90).
    """
    treffer = _ZAHL.search(text)
    if not treffer:
        raise KeinPreisGefunden(f"Kein Preis in: {text!r}")

    roh = re.sub(r"[   ]", "", treffer.group()).rstrip(".,")

    if "," in roh and "." in roh:
        dezimal = "," if roh.rfind(",") > roh.rfind(".") else "."
    elif "," in roh or "." in roh:
        zeichen = "," if "," in roh else "."
        teile = roh.split(zeichen)
        dezimal = zeichen if len(teile) == 2 and len(teile[1]) != 3 else None
    else:
        dezimal = None

    if dezimal:
        tausender = "." if dezimal == "," else ","
        roh = roh.replace(tausender, "").replace(dezimal, ".")
    else:
        roh = roh.replace(".", "").replace(",", "")

    try:
        return Decimal(roh).quantize(Decimal("0.01"))
    except InvalidOperation as fehler:
        raise KeinPreisGefunden(f"Kein gültiger Preis in: {text!r}") from fehler
