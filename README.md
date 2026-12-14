# Preisalarm-Bot

Ein kleiner Python-Bot, der Produktpreise beobachtet und Bescheid gibt, wenn etwas billiger wird oder einen Wunschpreis erreicht.

## Was der Bot kann

- Preise aus Webseiten oder lokalen HTML-Dateien auslesen (über `#id` oder `.klasse`)
- Fast jede Preis-Schreibweise verstehen: `1.299,00 €`, `€ 49,90`, `$1,299.99`, `1.299,-`
- Alarm bei **Zielpreis** und bei **Preissenkung** ab einem einstellbaren Prozentsatz
- Preisverlauf in `verlauf.json` speichern, Alarme in `alarme.log` schreiben
- Auf Wunsch regelmäßig prüfen, zum Beispiel alle 60 Minuten
- Hält sich an die `robots.txt` der Webseiten

## Schnellstart

Du brauchst nur Python 3.10 oder neuer, keine zusätzlichen Pakete.

```bash
python -m preisalarm
```

Die Demo nutzt zwei erfundene Shop-Seiten im Ordner `demo_shop/`. Ändere dort einen Preis, zum Beispiel beim Kopfhörer von `89,99 €` auf `74,99 €`, und starte den Bot noch einmal:

```
Kopfhörer X200 (Demo): 74.99 €
  >> ALARM Kopfhörer X200 (Demo): Zielpreis von 79.99 € erreicht (jetzt 74.99 €)
  >> ALARM Kopfhörer X200 (Demo): um 16.7 % gesunken (vorher 89.99 €) (jetzt 74.99 €)
```

Regelmäßig prüfen lassen:

```bash
python -m preisalarm --intervall 60
```

## Watchlist

Die Artikel stehen in `watchlist.json`:

```json
{
  "name": "Kopfhörer X200 (Demo)",
  "datei": "demo_shop/kopfhoerer.html",
  "selector": "#preis",
  "zielpreis": 79.99,
  "min_rabatt_prozent": 5
}
```

| Feld | Bedeutung |
|---|---|
| `name` | Name, der in der Ausgabe steht |
| `datei` oder `url` | Lokale HTML-Datei oder Webseite |
| `selector` | `#id` oder `.klasse` des Elements mit dem Preis |
| `zielpreis` | Optional: Alarm, sobald der Preis so tief oder tiefer ist |
| `min_rabatt_prozent` | Optional: Alarm erst ab so viel Prozent Preissenkung |

## Fair bleiben

Viele Shops verbieten automatisches Auslesen in ihren Nutzungsbedingungen. Der Bot prüft deshalb vor jedem Abruf die `robots.txt` und bricht ab, wenn sie den Abruf verbietet. Prüf trotzdem die Nutzungsbedingungen der Seite, bevor du eine echte URL einträgst, und frag nicht öfter als nötig ab.

## Tests

```bash
pip install pytest
python -m pytest
```

## Aufbau

```
preisalarm/
  preis.py      Preis-Text in eine Zahl umwandeln
  quellen.py    HTML laden (Datei oder Web) und Preis-Element finden
  alarm.py      Alarm-Regeln und Preisverlauf
  __main__.py   Startpunkt und Kommandozeile
tests/          22 automatische Tests
demo_shop/      Zwei erfundene Shop-Seiten zum Ausprobieren
```

## Ideen für später

- Benachrichtigung per E-Mail oder Telegram
- Preisverlauf als Diagramm

## Entwicklung

Entwickelt von Luka Neumann als eigenes Lernprojekt. Bei der Umsetzung hat mich KI (Claude) unterstützt, die ich auch zum Programmierenlernen nutze.
