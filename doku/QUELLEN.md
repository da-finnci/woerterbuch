# Quellen

Alle Quellen sind frei nutzbar. [`grundformen/quellen.csv`](../grundformen/quellen.csv) erklärt die Kürzel, die in den Dateien der Grundformen stehen.

## Grundformen

| Kürzel | Quelle | Was wir daraus nehmen | Lizenz |
|---|---|---|---|
| TM | [Trennmuster-Wortliste](https://github.com/hyphenation/languages-german) der deutschsprachigen Trennmustermannschaft, Stand 1. Mai 2016 | Wörter in neuer Rechtschreibung, Trennstellen | MIT |
| WD | [Lexeme von Wikidata](https://www.wikidata.org/wiki/Wikidata:Lexicographical_data), Stand 30. Dezember 2026 | Wörter, Wortart, Formen | CC0 1.0 |
| WA | Artikelnamen der deutschen Wikipedia, wie [Wikidata](https://www.wikidata.org) sie führt | einwortige Namen von Sachartikeln | CC0 1.0 |
| WB | Deutsche Bezeichnungen in [Wikidata](https://www.wikidata.org) | Namen von Objekten, die eine Klasse von Dingen beschreiben | CC0 1.0 |
| GW | [german-wordlist](https://github.com/enz/german-wordlist) | Wörter. Woher sie dort stammen, ist nicht dokumentiert. | CC0 1.0 |
| ND | [Gemeinsame Normdatei](https://data.dnb.de/opendata/) der Deutschen Nationalbibliothek | Schlagwörter, Tiere, Pflanzen, Stoffe | CC0 1.0 |
| BU | [Google Books Ngrams](https://storage.googleapis.com/books/ngrams/books/datasetsv3.html), Deutsch, 2020 | Wörter aus Büchern ab 1970 und die Zahl der Bücher | [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/) |
| DU | Konrad Duden, [Vollständiges Orthographisches Wörterbuch der deutschen Sprache](https://www.gutenberg.org/ebooks/75007), 3. Auflage, Leipzig 1890 | Stichwörter, um ältere Wörter zu bestätigen (Regel F8) | gemeinfrei |

Dazu kommen zwei eigene Kürzel:

- **RG:** nach einer Regel aus einer anderen Grundform gebildet, zum Beispiel TANZLEHRERIN. Die Regeln G1 bis G6 stehen in [REGELN.md](REGELN.md#grundformen-bilden).
- **KI:** aus der Sprachkenntnis von Claude Opus 5.6 (`claude-opus-5-6`), einem KI-Modell von Anthropic. Das allein genügt nicht: Solche Grundformen werden aussortiert (F11 in [REGELN.md](REGELN.md)).

Die Quellen jeder Grundform stehen in [`grundformen/grundformen.csv`](../grundformen/grundformen.csv), Spalte „Quellen“. Dort sind alle genannt, in denen sie vorkommt. Nummern hinter dem Doppelpunkt führen zum Eintrag: `WD:L496896` steht für <https://www.wikidata.org/wiki/Lexeme:L496896>, `ND:4167303-7` für <https://d-nb.info/gnd/4167303-7>.

## Formen

Zwei Listen nennen die Formen, die genau so in einer Quelle stehen:

- [`daten/belegte_formen.txt`](../daten/belegte_formen.txt): in der Trennmuster-Wortliste
- [`daten/belegte_formen_wikidata.txt`](../daten/belegte_formen_wikidata.txt): in Wikidata

Alle anderen gebeugten Formen hat unsere Formenbildung nach [GRAMMATIK.md](GRAMMATIK.md) gebildet.

Die Angaben zur Beugung haben zwei Grundlagen. Ein Programm leitet sie aus den Formen in der Trennmuster-Wortliste und in Wikidata ab (`daten/abgeleitet/`). War das Ergebnis lückenhaft oder unsicher, hat Claude Opus 5.6 die Beugung einzeln angegeben (`daten/beugung.tsv`, 107.554 Grundformen). Steht ein Wort in beiden, gilt die einzelne Angabe.

## Definitionen

Alle Definitionen hat Claude Opus 5.6 in eigenen Worten geschrieben. Rund 100.000 davon entstanden schon für ein eigenes Wortspiel, die übrigen für dieses Wörterbuch. Bei einzelnen seltenen Wörtern haben wir vorher nachgeschlagen, was sie bedeuten. Der Prompt steht in [`bewertung/prompt_bedeutung.md`](../bewertung/prompt_bedeutung.md).

## Regeln

Die Regeln in [REGELN.md](REGELN.md) und [GRAMMATIK.md](GRAMMATIK.md) sind unsere eigenen. Wir folgen dem Aufbau der deutschen Sprache.

## Neu bauen

Für Änderungen an einzelnen Wörtern genügen die Befehle im [README](../README.md#etwas-ändern). Wer alles von den Quellen an neu aufbauen will, braucht rund 3 Stunden und 8 GB Speicher:

```
# Quellen holen
git clone https://github.com/hyphenation/languages-german quellen/languages-german
git -C quellen/languages-german checkout 4330a0b1254e88615cb4c83e4b3dc2f0810c76d9
sh werkzeug/ableitung/wikidata_holen.sh
sh werkzeug/grundformen/holen.sh

# Beugung aus den Quellen ableiten
sh werkzeug/ableitung/ableiten.sh

# Grundformen sammeln und aussortieren
python3 werkzeug/grundformen/zusammen.py
python3 werkzeug/grundformen/auswahl.py
python3 werkzeug/grundformen/filtern.py

# Formen bilden
python3 werkzeug/tabellen.py
python3 werkzeug/belege.py
python3 -m woerterbuch.ausgabe
```

Zwischenstände liegen in `bau/`. Wer Quellen oder Regeln ändert, löscht sie vorher. Die Urteile, Beugungen und Definitionen der KI liegen fertig im Repository und werden dabei nur gelesen.

Einzelne Entscheidungen, etwa welche Namen zugleich gewöhnliche Wörter sind, stehen als Textdateien in `werkzeug/grundformen/daten/` und `werkzeug/ableitung/daten/`. Die erste Zeile erklärt jeweils den Inhalt. Für die Auswahl der Eigennamen haben wir die Wörter auch mit Ortsnamen von [GeoNames](https://www.geonames.org) (CC BY 4.0), Personennamen aus [Faker](https://github.com/faker-js/faker) (MIT) und Ländernamen aus i18n-iso-countries (MIT) abgeglichen. Diese Daten liegen nicht im Repository.

## Lizenztext der Trennmuster-Wortliste

```
The MIT License (MIT)

Copyright (c) 2013-2014 Stephan Hennig, Werner Lemberg, Guenter Milde,
Sander van Geloven, Georg Pfeiffer, Gisbert W. Selke, Tobias Wendorf

Permission is hereby granted, free of charge, to any person obtaining
a copy of this software and associated documentation files (the
"Software"), to deal in the Software without restriction, including
without limitation the rights to use, copy, modify, merge, publish,
distribute, sublicense, and/or sell copies of the Software, and to
permit persons to whom the Software is furnished to do so, subject to
the following conditions:

The above copyright notice and this permission notice shall be
included in all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND,
EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF
MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND
NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE
LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION
OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION
WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.
```
