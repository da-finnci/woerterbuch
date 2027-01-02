"""Zeigt, warum ein Wort in der Liste steht, oder alle Formen einer Grundform.

python3 -m woerterbuch.nachschlagen BÄCKST      Herkunft einer Form
python3 -m woerterbuch.nachschlagen --formen backen
"""
import argparse
from .bauen import DATEN, ausschluss, eintraege, grundformen, gueltig
from .grammatik import spielform


def beleg(form, w):
    """Quellen, in denen genau diese Form steht"""
    if form == w: return ""
    q = [n for n, d in (("Trennmuster-Wortliste", "belegte_formen.txt"), ("Wikidata", "belegte_formen_wikidata.txt")) if form in (DATEN / d).read_text(encoding="utf-8").split()]
    return ", Form belegt in: " + ", ".join(q) if q else ", Form nach doku/GRAMMATIK.md gebildet"


def herkunft(wort):
    ziel = spielform(wort)
    for art, w, formen in eintraege():
        for f, b in formen():
            if spielform(f) == ziel:
                yield art, w, f, b


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("wort")
    a.add_argument("--formen", action="store_true", help="alle Formen der Grundform")
    x = a.parse_args()
    gefunden = False; quellen = grundformen()      # Kürzel siehe grundformen/quellen.csv
    if x.formen:
        for art, w, formen in eintraege():
            if w.lower() == x.wort.lower():
                gefunden = True
                print(f"{w} ({art}, Quelle: {quellen[w, art]})")
                for f, b in dict.fromkeys(formen()):
                    print(f"  {f:28}{b}")
    else:
        alle = list(dict.fromkeys(herkunft(x.wort)))
        alle = [z for z in alle if not z[3].startswith("getrennt")] or alle      # getrennte Formen nur, wenn es keine andere Herkunft gibt
        for art, w, f, b in alle:
            gefunden = True
            print(f"{f}: {b} von {w} ({art}, Quelle: {quellen[w, art]}{beleg(f, w)})")
        if spielform(x.wort) in ausschluss():
            print("ausgeschlossen, siehe daten/ausschluss.tsv")
        elif gefunden and not gueltig(spielform(x.wort)):
            print("nicht in der Liste, weil kürzer als 2 oder länger als 15 Buchstaben")
    if not gefunden:
        print(f"{x.wort}: nicht vorhanden")
