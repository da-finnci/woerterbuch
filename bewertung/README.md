# Arbeit des KI-Modells

Claude Opus 5.6 (`claude-opus-5-6`) hat an zwei Stellen mitgearbeitet: Es hat die Grundformen bewertet und fehlende Definitionen und unsichere Beugungen ergänzt.

| Datei | Inhalt |
|---|---|
| [`prompt.md`](prompt.md) | Prompt für die Bewertung der Grundformen |
| [`bewertung.csv`](bewertung.csv) | jedes bewertete Wort mit Begründung, Regel, Stufe und Urteil |
| [`prompt_bedeutung.md`](prompt_bedeutung.md) | Prompt für Definitionen und Beugung |
| [`../daten/definitionen.tsv`](../daten/definitionen.tsv), [`../daten/beugung.tsv`](../daten/beugung.tsv) | die Ergebnisse daraus |

# 1. Bewertung der Grundformen

Nach den Regeln F1 bis F7 blieben 267.536 Grundformen übrig. Jede davon hat das Modell mit einer Stufe von 0 bis 10 und einer kurzen Begründung bewertet. Ab Stufe 5 bleibt ein Wort im Wörterbuch (Regel F8 in [REGELN.md](../doku/REGELN.md)). Steht es im Duden von 1890, reicht Stufe 3.

## Urteil

Im Prompt steht „in“ ab Stufe 7. Die Grenze haben wir danach auf 5 gesenkt, weil uns ein vollständiger Wortschatz wichtiger ist als ein schlankes Wörterbuch. Die Spalte Urteil setzt deshalb ein Skript allein aus der Stufe: ab 5 „in“, sonst „out“. Die Stufen selbst sind unverändert. Ein Wort mit einer Regel von 6 bis 10 kann also trotzdem „in“ sein.

| Regel im Prompt | in | out |
|---|---|---|
| 1 Alltagswort | 45.145 | 1 |
| 2 Fester Begriff | 38.747 | 54 |
| 3 Bekanntes Fachwort | 34.267 | 106 |
| 4 Übliche Ableitung | 20.788 | 3.130 |
| 5 Regional, veraltet, umgangssprachlich | 21.725 | 1.849 |
| 6 Frei gebildet | 22.782 | 45.715 |
| 7 Spezialfachwort | 4.950 | 14.808 |
| 8 Name | 415 | 3.402 |
| 9 Gebeugte Form | 272 | 3.534 |
| 10 Kein deutsches Wort | 67 | 5.779 |
| zusammen | 189.158 | 78.378 |

Zahlwörter, Pronomen, Tonnamen und Wörter mit 2 oder 3 Buchstaben sind schon einzeln geprüft. Sie sind mitbewertet, bleiben aber unabhängig vom Urteil. Auch 456 Einträge mit Stufe 3 oder 4 und dem Urteil „out“ bleiben, weil sie im Duden von 1890 stehen.

## Ablauf

- Die Wörter wurden zufällig gemischt und in 2.676 Pakete zu 100 Wörtern geteilt. Zu jedem Wort sah das Modell Wortart und Zahl der Bücher, sonst nichts.
- Ein Skript hat geprüft, dass jede Zeile da ist, jedes Wort stimmt und Regel und Stufe gültig sind.

## Grenzen

Die Bewertung ist eine Einschätzung aus der Sprachkenntnis des Modells, nicht an einem anderen Wörterbuch geprüft. Ein zweiter Lauf ergäbe bei Grenzfällen andere Stufen. Rund 2.400 Wörter kannte das Modell nach eigener Angabe nicht, dort entschied die Zahl der Bücher.

# 2. Definitionen und Beugung

Für die 189.803 Grundformen, die danach bleiben, hat das Modell fehlende Definitionen geschrieben und die Beugung angegeben, wo sie nicht sicher aus den Quellen folgte.

- Die Wörter wurden in 548 Pakete zu 200 Wörtern geteilt. Ein Skript hat geprüft, dass jede Zeile da ist und die Angaben lesbar sind.
- Kannte das Modell ein Wort nicht, fällt es nach Regel F10 weg. Das betrifft 63 Wörter.
