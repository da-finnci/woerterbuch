# Formenbildung

`woerterbuch/grammatik.py` erzeugt aus einer Grundform und wenigen Angaben alle Formen. Die Kürzel wie V1 stehen auch in den Kommentaren des Programms.

Die Angaben je Grundform stehen in `daten/verben.tsv`, `daten/adjektive.tsv` und `daten/substantive.tsv`. `werkzeug/tabellen.py` baut diese Tabellen aus den Belegen der Quellen und den einzelnen Angaben von Claude Opus 5.6, siehe [QUELLEN.md](QUELLEN.md#formen).

```python
from woerterbuch import grammatik as G
G.verb("abgeben", trennbar="ab", passiv=True, zu=True)
G.adjektiv("alt", steigerung="u")
G.substantiv("Haus", genitiv=("es",), plural=("Häuser",))
```

## Verben

Angaben: trennbarer Teil, feste Vorsilbe, Partizip mit ge-, Partizip II beugbar, zu-Partizip, stummes e, unpersönlich. Starke Formen stehen in `daten/starke_verben.tsv`, ganz eigene wie bei *sein* in `daten/unregelmaessige_verben.tsv`. Beide Tabellen beruhen auf der Sprachkenntnis von Claude Opus 5.6.

- **V1 Einfache Formen.** Infinitiv, Präsens, Präteritum, beide Konjunktive, Imperativ, Partizip I und II. Dazu der Infinitiv als Substantiv mit -s: SAGEN, SAGENS.
- **V2 e-Einschub.** Nach d, t und schwer sprechbaren Verbindungen steht ein e: REDEST, ATMET.
- **V3 Präteritum und Partizip II.** Schwach mit -te, stark mit eigenem Stamm. Betonte erste Silbe: Partizip mit ge-, sonst ohne (STUDIERT, VERGEBEN).
- **V4 Partizipien.** Das Partizip II wird gebeugt, wenn das Verb ein Akkusativobjekt haben kann (*das gemalte Bild*) oder sein Perfekt mit *sein* bildet (*der gereiste Gast*). Formen wie ANZUMALENDE bilden wir nur für trennbare Verben mit Akkusativobjekt.
- **V5 Imperativ mit Vokalwechsel.** GIB, NIMM, ohne -e. Daneben SIEHE.
- **V6 Personalformen.** Starke Verben: GABST, FANDEST. Bei trennbaren Verben gibt es die Nebensatzform (ABGIBST), aber keinen zusammengeschriebenen Imperativ. Die Form ohne den abgetrennten Teil zählt auch allein, weil sie im Satz als eigenes Wort steht: „er bakt das Fahrwasser aus“ ergibt BAKT, „bak aus“ ergibt BAK. In der CSV steht dann „getrennt (aus)“.
- **V7 Verben ohne Schluss-e.** Wie in der gesprochenen Sprache darf das -e am Ende fehlen, in der Ich-Form (HOL), im Imperativ (DRÜCK) und im Konjunktiv II (KÄM). Das -e bleibt, wenn man das Wort sonst kaum sprechen könnte (RECHNE), und bei englischen Verben mit stummem -e.
- **V8 Verben auf -eln und -ern.** Die Ich-Form hat drei Varianten: RUDERE, RUDRE, RUDER. Ein zusätzliches e kommt nicht dazu, also nicht RUDEREST.
- **V9 Verkürztes -en.** Endet der Stamm auf einen Vokal, auch mit stummem h dahinter, darf das e fehlen: RUHN, GEFLOHN.
- **V10 Unpersönliche Verben**, die man nur mit *es* gebraucht, haben die dritte Person Singular, die Partizipien und den Infinitiv: REGNET.
- **V11 Zwei Betonungen.** Manche Verben sind trennbar und fest zugleich. Dann gelten die Formen beider Lesarten: UNTERGELEGT und UNTERLEGT, UMGEFAHREN und UMFAHREN.
- **V12 Starke und schwache Formen.** Haben starke Verben auch schwache Formen, gelten für jede Ableitung nur die üblichen: SCHUF und SCHAFFTE, aber nur BESCHAFFTE.

## Adjektive

Angaben: Steigerung (`k` regelmäßig, `u` mit Umlaut), Tilgung, nur attributiv, ungebeugt.

- **A1 Beugung.** Fünf Endungen: -e, -em, -en, -er, -es.
- **A2 Steigerung** nur, wo ein Mehr oder Weniger Sinn ergibt. Das ist je Wort festgelegt. Ohne Steigerung bleiben zum Beispiel OPTIMAL, DUNKELROT, TODMÜDE und DREITEILIG. *Gut*, *hoch*, *nah* und *viel* haben eigene Formen.
- **A3 Superlativ** auf -st oder -est: SCHÖNSTE, HEISSESTE.
- **A4 Wegfall von e.** Ob das e vor der Endung wegfällt, hängt vom Ende der Grundform ab:

  | Grundform | Formen | Beispiel |
  |---|---|---|
  | auf unbetontes -el | immer ohne e | EDLE |
  | auf unbetontes -en | mit und ohne e | OFFENE, OFFNE |
  | auf -er, deutsches Wort | mit und ohne e, auch verkürzte Endung | BITTERE, BITTRE, BITTERM |
  | auf -er, aus Latein oder romanischen Sprachen | mit und ohne e, bei einzelnen Wörtern nur ohne | MAKABERE, MAKABRE |
  | auf -er, aus anderen Sprachen | immer mit e | CLEVERE |
  | auf -auer und -euer | mit und ohne e | SAUERE, SAURE |
  | auf -ere | immer mit e | OBERE |

- **A5 Partizipien** werden wie Adjektive gebeugt. Gesteigert werden sie nur, wenn sie auch als Adjektiv gebraucht werden: VERWIRRENDERE. Die Auswahl steht in `daten/partizipien_mit_steigerung.tsv`.
- **A6 Englische Adjektive auf -y** bekommen keine deutschen Endungen, nur Steigerungsformen: SEXY, SEXYER, SEXYSTE.
- **A7 Wörter auf -weise** nach einem Substantiv werden gebeugt, aber nicht gesteigert: STUFENWEISEN. Nach einem Adjektiv wie in GLÜCKLICHERWEISE bleiben sie unverändert.
- **A8 Regionale Endungen.** Neben -haltig gilt auch -hältig, neben -farbig auch -färbig, wie es in Österreich üblich ist: ALKOHOLHÄLTIG, ANDERSFÄRBIG.
- **A9 Verkürzte Formen.** Manche Adjektive auf -e gelten auch ohne dieses e: BÖS zu *böse*, ÖD zu *öde*. Sie stehen in `daten/weitere_formen.tsv`, zusammen mit einzelnen seltenen Nebenformen wie GRÖSSESTE.

## Substantive

Angaben: Genitivendungen, Pluralformen, wie Adjektiv.

- **S1 Genitiv** je Wort: -s, -es oder beides, -en oder keine Endung.
- **S2 Plural** wird ausgeschrieben angegeben. Wörter ohne üblichen Plural wie *Obst* haben keinen.
- **S3 Dativ-e.** Wörter mit einem Genitiv auf -es haben auch einen Dativ auf -e: HAUSE, KINDE. Endet der Stamm auf einen Vokallaut wie bei *Heu* oder *Schuh*, bilden wir diese Form nicht.
- **S4 Dativ Plural** mit -n nach -e, -el und -er: HÄUSERN.
- **S5 Zusammensetzungen** beugen wie ihr letzter Teil. Fremdwörter und Wörter mit unbetonter Endsilbe haben im Genitiv nur -s: MOTORS, ABENDS.
- **S6 Vorsilben.** Wörter wie VORZUG übernehmen die Beugung von ZUG, wenn nichts anderes belegt ist.
- **S7 Substantivierte Adjektive** beugen wie Adjektive: ANGESTELLTE, ANGESTELLTER.
- **S8 Endungen** wie -ung, -heit, -in und -tum legen die Beugung fest. Weibliche Substantive haben im Genitiv Singular keine Endung.
- **S9 Mehrere Pluralformen.** Regionale und fremdsprachige Formen gelten neben der üblichen, auch in Zusammensetzungen: WÄGEN neben WAGEN, KONTI neben KONTEN, PIZZEN neben PIZZAS.
- **S10 Nur Plural.** Wörter wie FERIEN und LEUTE haben keinen Singular.

## Geschlossene Klassen

Sie stehen in `woerterbuch/klassen.py` und beruhen auf der Sprachkenntnis von Claude Opus 5.6.

- **K1 Pronomen und Artikel** mit allen Formen: UNSRE, DEMSELBEN.
- **K2 Zahlen** von 0 bis 99, volle Hunderter und Tausender bis neun, zehn- und hunderttausend, dazu die Ordnungszahlen.
- **K3 Ableitungen von Zahlen** wie ZWÖLFFACH, DREIMAL und SECHSE.
- **K4 Töne und Buchstaben:** Tonsilben, Tonnamen, Buchstabennamen.
