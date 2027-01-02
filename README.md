# Freies deutsches Wörterbuch

Ein deutsches Wörterbuch für Wortspiele mit Bedeutung und Grammatik, von Grund auf gebaut, nachvollziehbar und unter MIT-Lizenz.

**1.008.942 Wortformen** mit 2 bis 15 Buchstaben zu 187.922 Grundformen (Lemmata). Alle Wortformen stehen in Großbuchstaben, mit Ä, Ö und Ü und mit SS statt ß.

## Das Wörterbuch

| Datei | Inhalt |
|---|---|
| [`wortliste.txt`](wortliste.txt) | reine Wortliste, eine Wortform je Zeile |
| [`woerterbuch.csv`](woerterbuch.csv) | jede Wortform mit Grundform, Wortart, Grammatik und Definition |
| [`grundformen/grundformen.csv`](grundformen/grundformen.csv) | alle Grundformen des Wörterbuchs mit ihren Quellen |
| [`grundformen/quellen.csv`](grundformen/quellen.csv) | Legende: was die Kürzel der Quellen bedeuten, mit Adresse und Lizenz |

So sieht eine Zeile der CSV aus:

| Wort | Grundform | Wortart | Grammatik | Definition |
|---|---|---|---|---|
| APPARATEN | Apparat | Substantiv | Dat. Pl. | Gerät |

[FORMAT.md](doku/FORMAT.md) beschreibt alle Spalten und Grammatikangaben. Die Dateien sind UTF-8 mit Semikolon als Trennzeichen. Hat eine Wortform mehrere Lesarten, hat sie mehrere Zeilen. Alle Definitionen stammen vom KI-Modell. Die Quellen eines Worts stehen bei seiner Grundform in `grundformen/grundformen.csv`.

## So entsteht das Wörterbuch

1. **Grundformen sammeln.** Aus mehreren freien Quellen und einigen Bildungsregeln entstehen 476.282 Grundformen. → [QUELLEN.md](doku/QUELLEN.md), [`grundformen/grundformen_gesammelt.csv`](grundformen/grundformen_gesammelt.csv)
2. **Unpassende Grundformen aussortieren.** Feste Regeln entfernen Namen, Abkürzungen und zu selten belegte Wörter. Was dann noch übrig ist, bewertet ein KI-Modell einzeln. 187.922 Grundformen bleiben. → [REGELN.md](doku/REGELN.md), [`grundformen/grundformen.csv`](grundformen/grundformen.csv)
3. **Bedeutung und Beugung ergänzen.** Jede Grundform bekommt eine kurze Definition und die Angaben, die man zum Beugen braucht, zum Beispiel *Haus, des Hauses, die Häuser*. → [`daten/`](daten)
4. **Formen bilden.** Die Formenbildung erzeugt daraus alle Wortformen mit 2 bis 15 Buchstaben. → [GRAMMATIK.md](doku/GRAMMATIK.md)

Jede Entscheidung lässt sich nachlesen: Jedes aussortierte Wort steht mit Regel und Grund in [`grundformen/grundformen_aussortiert.csv`](grundformen/grundformen_aussortiert.csv), jedes Urteil der KI mit Begründung in [`bewertung/`](bewertung/README.md).

Als KI-Modell wurde Claude Opus 5.6 von Anthropic genutzt. Es hat die Grundformen bewertet, die Definitionen geschrieben, die Beugung angegeben, wo sie nicht sicher aus den Quellen folgte, und Zweifelsfälle entschieden.

## Benutzen

Es genügt Python ab 3.9, ohne weitere Pakete.

```
python3 -m woerterbuch.nachschlagen HÄUSER            # warum steht das Wort im Wörterbuch?
python3 -m woerterbuch.nachschlagen --formen backen   # alle Formen einer Grundform
python3 -m woerterbuch.bauen lang.txt --laenge 21     # eigene Wortliste mit anderer Höchstlänge
```

## Etwas ändern

| Was | Wo |
|---|---|
| Grundform aufnehmen oder entfernen | `grundformen/grundformen.csv` |
| Beugung eines Worts | `daten/beugung.tsv` |
| Einzelne weitere Form eines Worts | `daten/weitere_formen.tsv` |
| Definition | `daten/definitionen.tsv` |
| Starke und unregelmäßige Verben | `daten/starke_verben.tsv`, `daten/unregelmaessige_verben.tsv` |
| Einzelne Form sperren | `daten/ausschluss.tsv` |

Danach neu bauen, das dauert unter einer Minute:

```
python3 werkzeug/tabellen.py      # Beugungstabellen in daten/
python3 -m woerterbuch.ausgabe    # wortliste.txt und woerterbuch.csv
python3 -m unittest               # Tests
```

Wie man die Quellen neu holt und die Grundformen neu sammelt, steht in [QUELLEN.md](doku/QUELLEN.md#neu-bauen).

## Aufbau

| Pfad | Inhalt |
|---|---|
| `woerterbuch/` | Formenbildung, Bau des Wörterbuchs, Nachschlagen |
| `daten/` | Beugung und Definition je Grundform, belegte Formen |
| `bewertung/` | die beiden Prompts und alle Urteile der KI |
| `grundformen/` | alle gesammelten, aussortierten und behaltenen Grundformen, Legende der Quellen |
| `doku/` | Format, Quellen, Regeln und Grammatik |
| `werkzeug/` | Programme, die Grundformen sammeln, aussortieren und die Tabellen in `daten/` bauen |

## Grenzen

- Kein Wörterbuch ist vollständig. Auch gebräuchliche Wörter können fehlen, und einzelne Namen oder Tippfehler der Quellen können noch enthalten sein.
- Bewertung, Definitionen und ein Teil der Beugung stammen aus der Sprachkenntnis eines KI-Modells. Nachgeschlagen sind nur einzelne Wörter.
- Derbe und abwertende Wörter sind enthalten. Wer sie nicht zeigen will, muss sie ausfiltern.

Hinweise auf Fehler sind willkommen.

## Lizenz

MIT, siehe [LICENSE](LICENSE). Die Lizenzen der Quellen stehen in [QUELLEN.md](doku/QUELLEN.md).
