# Aufnahmeregeln

Diese Regeln legen fest, welche Wörter ins Wörterbuch kommen. Grundlage sind die deutsche Sprache und das, was bei Wortspielen üblich ist.

Die Buchstaben-Kürzel stehen auch in den Dateien und Programmen, damit man jede Entscheidung zuordnen kann.

## Was gilt

- **R1 Wortschatz.** Es gelten Wörter aus Alltag, Dialekt und Fachsprache, ältere Wörter, Ausrufe und eingebürgerte Fremdwörter, mit allen gebeugten Formen. Jede Grundform hat eine Quelle (siehe [QUELLEN.md](QUELLEN.md)).
- **R2 Buchstaben.** A bis Z, Ä, Ö und Ü. ß wird SS, œ wird OE, Akzente fallen weg: STRASSE, CAFE.
- **R3 Zeichen.** Wörter mit Bindestrich, Apostroph, Punkt, Leerzeichen oder Ziffer gelten nicht.
- **R4 Länge.** 2 bis 15 Buchstaben.
- **R5 Rechtschreibung.** Es gilt die heutige Rechtschreibung mit allen erlaubten Varianten.

## Was nicht gilt

- **N1 Namen,** die nur eine einzelne Person, Sache oder Organisation, einen Ort, ein Werk oder ein Ereignis bezeichnen: VENUS, PAZIFIK, WELTBANK, EDDA. Das gilt auch für Beinamen, Himmelskörper, Medien und Veranstaltungen. Es gelten aber:
  - Namen, die auch eine gewöhnliche Bedeutung haben: AXEL (Sprung), CASANOVA (Frauenheld), HEINI (Dummkopf)
  - Bücher, die man einzeln im Regal hat, und Namen für eine Art von Sache: eine BIBEL, das OBERHAUS, der NORDPOL eines Magneten
  - Preise, die man einzeln verleiht: OSCAR
  - Einwohner, Völker, Sprachen, Zeitalter und Adjektive aus Namen
- **N2 Marken** für Stoffe, Lebensmittel, Medikamente und Dienste: PERLON, MAIZENA, CONTERGAN. Marken für Gegenstände, die man zählen kann, gelten: ein JEEP, zwei VESPAS.
- **Volksmund.** Sehr geläufige Namen gelten trotz N1 und N2. Gezählt wird wie bei den [Grundformen](#grundformen-bilden):
  - Ereignisse, Veranstaltungen und Marken ab 10.000 Büchern: KOREAKRIEG, OKTOBERFEST, NYLON
  - Organisationen, staatliche Einrichtungen und Weltgegenden mit Artikel ab 100.000 Büchern: BUNDESTAG, der ORIENT
  - Für Länder, Erdteile, Städte, Personen, Götter und Werke gilt diese Regel nicht.
- **N3 Buchstabierte Abkürzungen.** LKW gilt nicht. Als Wort gesprochene Kurzwörter wie AZUBI und UFO gelten.
- **N4 Bruchstücke.** Vorsilben, Endungen und Wörter, die nur in festen Wendungen vorkommen.

## Grundformen bilden

Die meisten Grundformen stehen direkt in einer Quelle. Diese Regeln ergänzen weitere. Gezählt werden Bücher ab 1970 in Google Books Ngrams. In den CSV-Dateien heißt die Spalte „Bände“.

- **G1 Weibliche Formen.** Eine Personenbezeichnung bekommt eine weibliche Form, wenn zu ihr oder zu ihrem letzten Teil schon eine belegt ist: LEHRERIN, also auch TANZLEHRERIN. Sonst muss die weibliche Form in Büchern stehen, oder das Wort steht in unserer geprüften Personenliste.
- **G2 Einwohner.** Zu Orten und Ländern, wenn Wikidata sie nennt oder Bücher sie samt weiblicher Form belegen.
- **G3 Völker, Sprachen und Währungen** aus Wikidata und der Normdatei, wenn Bücher sie belegen.
- **G4 Adjektive auf -isch** zu Orten, Völkern und Sprachen, wenn Bücher sie gebeugt belegen: MAGDEBURGISCH.
- **G5 Ableitungen** mit -ung, -heit, -keit, -ität, -er, -erei, -chen, -lein, -isch, -bar, -los, -haft, -artig, -mäßig, -förmig, -frei, -voll, -reich, -haltig, -ähnlich, -farben, -farbig und un-, wenn das Ausgangswort eine Quelle hat und Bücher die Ableitung gebeugt belegen. Je nach Endung sind 15 bis 500 Bücher nötig.
- **G6 Nebenformen** auf -hältig und -färbig zu -haltig und -farbig.
- **G7 Wörter aus Büchern.** Eine Zusammensetzung gilt, wenn beide Teile bekannte Wörter sind und sie gebeugt vorkommt. Substantive brauchen 1.000 Bücher, Adjektive und Verben mit Vorsilbe 250.
- **G8 Was wir dabei aussortieren:** Lesefehler (ein sehr ähnliches Wort ist viel häufiger), Reste von Zeilenumbrüchen, alte Schreibungen bekannter Wörter, Familiennamen und Ortsnamen.

## Unpassende Grundformen aussortieren

Diese Regeln machen aus `grundformen/grundformen_gesammelt.csv` die Datei `grundformen/grundformen.csv`. Jedes aussortierte Wort steht mit Regel und Grund in `grundformen/grundformen_aussortiert.csv`.

- **F1 Namen und Marken,** die nach N1 und N2 nicht gelten. Sie stehen mit ihrer Art in `werkzeug/grundformen/daten/namen_und_marken.tsv` und `eigennamen.txt`, oder Wikidata führt sie als Name. Namen mit eigener Bedeutung bleiben: KIEL, HAVANNA.
- **F2 Kürzel** ohne Selbstlaut, meist Namen von Genen.
- **F3 Kurze Wörter** mit 2 oder 3 Buchstaben, die nicht einzeln geprüft sind.
- **F4 Lateinische Namen** von Tier- und Pflanzengruppen: MUSTELIDAE.
- **F5 Gebeugte Formen,** die eine Quelle wie eine Grundform führt: PRÜFPLÄNE, WASSERGRÄBEN, NORDDEUTSCHE. Sie kommen beim Beugen der Grundform wieder dazu. Was in Wikidata als eigenes Wort steht, bleibt: MARKE.
- **F6 Zu wenig belegt.** Ein Wort braucht mindestens 4 Punkte:

| Merkmal | Punkte |
|---|---|
| Bücher | 1 bis 9 Bücher geben 1, 10 bis 99 geben 2 und so weiter, mindestens 1 |
| Wikidata-Lexem und german-wordlist | 8 |
| nur german-wordlist | 5 |
| nur Wikidata-Lexem oder nach Regel gebildet | 4 |
| Trennmuster-Wortliste, Artikelname, Bezeichnung, Normdatei | je 1 |
| Verb | 2 |
| andere Wortart außer Substantiv | 1 |
| Länge | je vier Buchstaben über 7 einer weniger |

- **F7 Nur Namensquellen.** Artikelnamen, Klassenbezeichnungen und die Normdatei reichen allein nicht. Dort stehen viele Namen, Abkürzungen und Fachbegriffe.
- **F8 KI-Bewertung.** Was nach F1 bis F7 bleibt, bewertet ein KI-Modell einzeln mit einer Stufe von 0 bis 10. Ab Stufe 5 bleibt das Wort. Steht es im Wörterbuch von Konrad Duden aus dem Jahr 1890, reicht Stufe 3: FINSTERKEIT, VERUNEINIGUNG. Prompt, Ablauf und jedes Urteil mit Begründung stehen in [`bewertung/`](../bewertung/README.md).
- **F9 Falsche Wortart.** Einzelne Einträge, die eine Quelle mit falscher Wortart führt, etwa *vollkommen* als Verb. Sie stehen in `werkzeug/grundformen/daten/falsche_wortart.tsv`.
- **F10 Bedeutung unbekannt.** Wörter, deren Bedeutung das KI-Modell nicht sicher kannte. Sie stehen in `werkzeug/grundformen/daten/bedeutung_unbekannt.tsv`.
- **F11 Ohne Beleg.** Wörter, die nur aus der Sprachkenntnis des KI-Modells stammen und für die wir keine Quelle haben: AYE, TWERKEN.
- **F12 Doppelt.** Ein Eintrag je Bedeutung. Führen die Quellen dasselbe Wort mehrfach mit gleicher Bedeutung, etwa *la* als Tonname, als Substantiv und als unveränderliches Wort, bleibt nur ein Eintrag. Unterschiede wie *Arm* und *arm* oder *Blau* (die Farbe) und *blau* bleiben. Spielbare Wörter fallen dadurch nicht weg. Verkürzte Formen wie *bös* zählen zur vollen Form *böse*. Alle zusammengefassten Einträge stehen in `werkzeug/grundformen/daten/doppelt.tsv`.

| Regel | aussortiert |
|---|---|
| F1 Namen und Marken | 3.145 |
| F2 Kürzel | 917 |
| F3 Kurze Wörter | 912 |
| F4 Lateinische Namen | 2.619 |
| F5 Gebeugte Formen | 4.504 |
| F6 Zu wenig belegt | 142.484 |
| F7 Nur Namensquellen | 54.703 |
| F8 KI-Bewertung | 77.565 |
| F9 Falsche Wortart | 19 |
| F10 Bedeutung unbekannt | 63 |
| F11 Ohne Beleg | 14 |
| F12 Doppelt | 1.445 |

Zahlwörter, Pronomen, Ton- und Buchstabennamen und die einzeln geprüften kurzen Wörter bleiben unabhängig von diesen Regeln, außer F11 und F12. Weitere Wörter gelten nach einzelner Prüfung, etwa *moxen* und Marken wie OPEL. Sie stehen mit Begründung in `werkzeug/grundformen/daten/einzeln_geprueft.tsv`.

## Kurze Wörter und seltene Buchstaben

Wörter mit 2 und 3 Buchstaben und kurze Wörter mit seltenen Buchstaben wie Q, X, Y, J, Ö und Ü sind einzeln geprüft. Es gelten:

- **W1 Ausrufe und Laute:** HM, PST, ÄH.
- **W2 Namen von Buchstaben und Tönen:** ES, PI, XI.
- **W3 Verkürzte Verbformen:** ÜB, EIL. Auch von trennbaren Verben: BAK aus „bak aus“ (V6 in [GRAMMATIK.md](GRAMMATIK.md)). Nicht bei englischen Verben mit stummem -e (V7).
- **W4 Regionale und veraltete Wörter** aus dem ganzen deutschen Sprachraum.
- **W5 Fremde Wörter und Fachwörter,** etwa für Währungen, Maße, Spiele, Speisen und Musik.
- **W6 Umgangssprachliche Kurzformen:** ABI, UNI.
- **W7 Kurze Verbformen** mit 2 oder 3 Buchstaben nur nach einzelner Prüfung. TAX, POG, HOS, KAD und EIT sind nicht dabei. Gesperrte Formen stehen in `daten/ausschluss.tsv`.

## Zweifelsfälle

Zweifelsfälle entscheidet das KI-Modell Claude Opus 5.6 nach diesen Regeln. Einwände sind willkommen.
