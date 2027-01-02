"""Schreibt daten/belegte_formen.txt und daten/belegte_formen_wikidata.txt: Formen unserer Liste, die in der Trennmuster-Wortliste
oder bei einem Wikidata-Lexem unserer Grundformen stehen. Alle anderen gebeugten Formen sind nach doku/GRAMMATIK.md gebildet. Braucht die Quellen in quellen/."""
import csv, glob, sys
from pathlib import Path
WURZEL = Path(__file__).resolve().parent.parent; sys.path[:0] = [str(WURZEL), str(WURZEL / "werkzeug/ableitung")]
from quellen import trennmuster
from woerterbuch.bauen import ausschluss, eintraege, grundformen, gueltig, G


def schreibe(name, formen):
    (WURZEL / "daten" / name).write_text("\n".join(sorted(formen)) + "\n", encoding="utf-8"); print(name, len(formen))


if __name__ == "__main__":
    weg = ausschluss(); unsere = {f for _, _, formen in eintraege() for f, _ in formen() if gueltig(G.spielform(f)) and G.spielform(f) not in weg}
    schreibe("belegte_formen.txt", unsere & trennmuster().keys())
    lexeme = {y[3:] for q in grundformen().values() for y in q.split(",") if y.startswith("WD:")}
    schreibe("belegte_formen_wikidata.txt", {z["rr"].strip() for d in glob.glob(str(WURZEL / "quellen/wikidata/f*.csv")) for z in csv.DictReader(open(d, encoding="utf-8", newline=""))
                                             if z["l"].rsplit("/", 1)[1] in lexeme} & unsere)
