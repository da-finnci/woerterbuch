# Wörterbuchformat

So ist ein Wörterbuch als CSV-Datei aufgebaut. [`woerterbuch.csv`](woerterbuch.csv) hat dieses Format, und eigene Wörterbücher lassen sich genauso anlegen. Woher die Wörter kommen, steht in [QUELLEN.md](QUELLEN.md).

## Beispiel

```csv
Wort;Grundform;Wortart;Grammatik;Definition
BANK;Bank;Substantiv;Nom. Sg.;"Sitzmöbel; Geldinstitut"
BÄNKE;Bank;Substantiv;Nom. Pl.;"Sitzmöbel; Geldinstitut"
LAUFEN;laufen;Verb;Infinitiv;rennen
LAUFEN;Lauf;Substantiv;Dat. Pl.;"Rennen; Rohr der Waffe"
LÄUFT;laufen;Verb;er Präs.;rennen
SCHÖNES;schön;Adjektiv;Positiv, -es;hübsch, angenehm anzusehen
```

## Spalten

Die erste Zeile nennt die Spalten. Alle fünf müssen vorkommen, die Reihenfolge ist frei.

| Spalte | Inhalt | Darf leer sein |
|---|---|---|
| `Wort` | das Wort, wie es gelegt wird, auch jede gebeugte Form | nein |
| `Grundform` | ungebeugte Form (Lemma) in normaler Schreibung, zum Beispiel `Bank` für BÄNKE | ja, dann gilt das Wort selbst |
| `Wortart` | zum Beispiel Substantiv oder Verb, [alle Wortarten](#wortarten-und-grammatik) | ja |
| `Grammatik` | welche gebeugte oder ungebeugte Form das ist, [alle Angaben](#wortarten-und-grammatik) | ja |
| `Definition` | kurze Bedeutung der Grundform | ja |

Weitere Spalten sind erlaubt, zum Beispiel für eigene Notizen. Beim Einlesen eines eigenen Wörterbuchs werden sie übergangen.

## Regeln

- **Trennzeichen** ist das Semikolon. Enthält ein Feld selbst ein Semikolon, steht es in Anführungszeichen: `"Sitzmöbel; Geldinstitut"`. Ein Anführungszeichen darin wird verdoppelt: `""`.
- **Eine Zeile je Eintrag.** Zeilenumbrüche innerhalb eines Feldes sind nicht möglich.
- **Mehrere Lesarten** eines Worts stehen in mehreren Zeilen, siehe LAUFEN im Beispiel.
- **Wörter** haben 2 bis 15 Buchstaben: A bis Z, Ä, Ö und Ü. Groß- und Kleinschreibung ist egal, ß zählt als SS. Zeilen mit anderen Zeichen im Wort entfallen.
- **Jede Form zählt einzeln.** Steht nur BANK in der Datei, gilt BÄNKE nicht.
- **Kodierung** ist UTF-8.

Ohne weitere Angaben genügt eine Textdatei mit einem Wort je Zeile, wie [`wortliste.txt`](wortliste.txt).

## Wortarten und Grammatik

Hier stehen alle Angaben, die unser Wörterbuch verwendet. Eigene Wörterbücher sollten dieselben benutzen, damit alles einheitlich aussieht. Vorgeschrieben sind sie nicht: Anderer Text wird genauso angezeigt.

- **Mehrere Formen** einer Grundform, die gleich lauten, stehen in einem Feld, getrennt durch Semikolon und Leerzeichen: `"Infinitiv; wir/sie Präs.; Infinitiv als Substantiv"`.
- **Endungen:** Wo in der Tabelle `-e` mit Stern steht, gibt es die Angabe auch mit `-em`, `-en`, `-er` und `-es`.
- **`(verkürzt)`** heißt, dass ein e ausgefallen ist, wie in WANDRE.

Abkürzungen: Nom., Gen., Dat. = Nominativ, Genitiv, Dativ; Sg., Pl. = Singular, Plural; Präs., Prät. = Präsens, Präteritum; Konj. = Konjunktiv; Imp. = Imperativ.

### Substantiv

| Grammatik | Beispiel |
|---|---|
| `Nom. Sg.` | BANK |
| `Gen. Sg.` | HAUSES |
| `Dat. Sg.` | VORNAMEN |
| `Dat. Sg. (gehoben)` | HAUSE |
| `Nom. Pl.` | BÄNKE |
| `Dat. Pl.` | BÄNKEN |
| `wie Adjektiv, -e` * | GESELCHTE |

### Verb

| Grammatik | Beispiel |
|---|---|
| `Infinitiv` | WANDERN |
| `Infinitiv (verkürzt)` | ABBAUN |
| `Infinitiv als Substantiv` | WANDERN |
| `Infinitiv als Substantiv, Gen.` | WANDERNS |
| `Infinitiv mit zu` | ABZUGEBEN |
| `Infinitiv mit zu (verkürzt)` | ABZUBAUN |
| **Präsens, Konjunktiv I und Imperativ** | |
| `ich Präs.` | HABE |
| `ich Präs., Imp.` | ABBRENNE |
| `ich Präs., Imp. (verkürzt)` | WANDER |
| `ich Präs., er Konj. I, Imp.` | WANDERE |
| `ich Präs., er Konj. I, Imp. (verkürzt)` | WANDRE |
| `ich/er Präs.` | ABKANN |
| `du Präs.` | WANDERST |
| `du Präs., Konj. I` | SAGEST |
| `du/er Präs.` | ABBLÄST |
| `er Präs.` | LÄUFT |
| `er/ihr Präs.` | WANDERT |
| `er/ihr Präs., Konj. I` | ABBRENNET |
| `ihr Präs.` | SEID |
| `ihr Präs., Konj. I` | SAGET |
| `wir/sie Präs.` | WANDERN |
| `ich/er Konj. I` | ABKÖNNE |
| `ich/er Konj. I, Imp.` | SEI |
| `du Konj. I` | SEIST |
| `ihr Konj. I` | SEIET |
| `wir/sie Konj. I` | SEIEN |
| `Imp.` | BEFIEHL |
| **Präteritum und Konjunktiv II** | |
| `ich Prät.` | WANDERTE |
| `ich/er Prät.` | WAR |
| `du Prät.` | WARST |
| `er/sie/es Prät.` | WANDERTE |
| `wir Prät.` | WANDERTEN |
| `ihr Prät.` | WART |
| `sie Prät.` | WANDERTEN |
| `wir/sie Prät.` | WAREN |
| `ich/er Konj. II` | WÄRE |
| `du Konj. II` | WÄRST |
| `ihr Konj. II` | WÄRT |
| `wir/sie Konj. II` | WÄREN |
| `ich/er Prät., Konj. II` | SENDETE |
| `du Prät., Konj. II` | SENDETEST |
| `ihr Prät., Konj. II` | SENDETET |
| `wir/sie Prät., Konj. II` | SENDETEN |
| **Partizipien** | |
| `Partizip I, ungebeugt` | WANDERND |
| `Partizip I, -e` * | WANDERNDE |
| `Partizip II` (bei Verben, die es nicht beugen) | GEFLEHT |
| `Partizip II (verkürzt)` | ABGEHAUN |
| `Partizip II, ungebeugt` | GEWESEN |
| `Partizip II, -e` * | GEWESENE |
| `Partizip I, Komparativ, ungebeugt` | ABWEICHENDER |
| `Partizip I, Komparativ, -e` * | ABWEICHENDERE |
| `Partizip I, Superlativ, -e` * | ABWEICHENDSTE |
| `Partizip II, Komparativ, ungebeugt` | ABGEHETZTER |
| `Partizip II, Komparativ, -e` * | ABGEHETZTERE |
| `Partizip II, Superlativ, -e` * | ABGEHETZTESTE |
| `zu-Partizip, -e` * | ABZUGEBENDE |

Zählt bei einem trennbaren Verb die Form ohne den abgetrennten Teil, steht dieser davor: `getrennt (aus): ich Präs., Imp. (verkürzt)`, zum Beispiel BAK von „bak aus“. Dahinter kann jede passende Angabe aus der Tabelle stehen.

### Adjektiv

| Grammatik | Beispiel |
|---|---|
| `Positiv, ungebeugt` | SCHÖN |
| `Positiv, -e` * | SCHÖNE |
| `Positiv, Dat. (verkürzt)` | UNSAUBERM |
| `Positiv, schwach (verkürzt)` | UNSAUBERN |
| `Positiv, unveränderlich` | GAY |
| `Komparativ, ungebeugt` | SCHÖNER |
| `Komparativ, -e` * | SCHÖNERE |
| `Superlativ, -e` * | SCHÖNSTE |

### Pronomen

| Grammatik | Beispiel |
|---|---|
| `Pronomen` | DASJENIGE |
| `Pronomen, ungebeugt` | SEIN |
| `Pronomen, -e` * | SEINE |
| `Pronomen, Neutrum (verkürzt)` | DEINS |
| `Pronomen, Dat. (verkürzt)` | EUERM |
| `Pronomen (verkürzt)` | EUERN |
| `Personalpronomen` | DU |
| `Fragepronomen` | WAS |
| `Indefinitpronomen` | ETWAS |
| `Artikel, Relativpronomen` | DAS |
| `Zahlwort` | ANDERM |
| `Zahlwort, -e` * | ANDERE |

### Zahl

| Grammatik | Beispiel |
|---|---|
| `Zahlwort` | DREI |
| `Ordnungszahl, -e` * | ACHTE |
| `Bruchzahl` | ACHTEL |
| `Bruchzahl, Gen.` | ACHTELS |
| `Bruchzahl, Dat. Pl.` | ACHTELN |
| `Zahladjektiv, ungebeugt` | ACHTFACH |
| `Zahladjektiv, -e` * | ACHTFACHE |
| `Zahladverb` | ACHTENS |
| `Substantiv` | ZWÖLF |
| `Substantiv, Gen.` | ACHTERS |
| `Substantiv, Pl.` | ACHTEN |
| `Substantiv, Dat. Pl.` | ACHTERN |
| `zu zweit, zu dritt` | ACHT |
| `unveränderlich: zwanziger Jahre` | ACHTZIGER |

### Ton- und Buchstabenname

| Grammatik | Beispiel |
|---|---|
| `Nom. Sg.` | AIS |
| `Gen. und Pl.` | ALEPHS |

### Unveränderlich

| Grammatik | Beispiel |
|---|---|
| `unveränderlich` | AB |
