"""Schreibt wortliste.txt (nur Wörter) und woerterbuch.csv (Grundform, Wortart, Grammatik, Definition je Wortform).

Eine Zeile je Wort und Grundform. Ein Wort mit mehreren Lesarten steht also mehrfach in der CSV.
Die Quellen der Grundformen stehen in grundformen/grundformen.csv, die belegten Formen in daten/belegte_formen.txt und daten/belegte_formen_wikidata.txt.
"""
import csv
from .bauen import WURZEL, G, ausschluss, eintraege, gueltig, tabelle

KOPF = ["Wort", "Grundform", "Wortart", "Grammatik", "Definition"]
KURZ = [("stark/schwach -e", "-e"), ("Dativ Singular m/n stark", "-em"), ("schwach, Plural -en", "-en"), ("Nominativ m stark, Dativ f", "-er"),
        ("Nominativ/Akkusativ n stark", "-es"), ("Singular", "Sg."), ("Nominativ", "Nom."), ("Genitiv", "Gen."), ("Dativ", "Dat."), ("Akkusativ", "Akk."),
        ("Plural", "Pl."), ("substantivierter Infinitiv", "Infinitiv als Substantiv"), ("Präsens", "Präs."), ("Präteritum", "Prät."), ("Konjunktiv", "Konj."), ("Imperativ", "Imp.")]


def kuerzen(b):
    for lang, kurz in KURZ: b = b.replace(lang, kurz)
    return b


def zeilen():
    weg = ausschluss()
    definition = {(w, a): d for w, a, d in tabelle("definitionen.tsv")}
    r = {}
    for art, w, formen in eintraege():
        for f, b in formen():
            k = G.spielform(f)
            if not gueltig(k) or k in weg: continue
            if art == "Ton- und Buchstabenname": b = b.split(",", 1)[1].strip() if "," in b else "Nom. Sg."
            r.setdefault((k, w, art), {})[kuerzen(b)] = 1
    # getrennte Formen (er bakt aus) nur nennen, wo das Wort sonst nicht vorkommt
    eigen = {k for (k, _, _), z in r.items() if not all(x.startswith("getrennt") for x in z)}
    for (k, w, art), b in sorted(r.items()):
        if k in eigen:
            b = [x for x in b if not x.startswith("getrennt")]
            if not b: continue
        yield [k, w, art, "; ".join(b), definition.get((w, art), "")]


if __name__ == "__main__":
    n = 0; woerter = set()
    with open(WURZEL / "woerterbuch.csv", "w", encoding="utf-8", newline="") as f:
        aus = csv.writer(f, delimiter=";", lineterminator="\n"); aus.writerow(KOPF)
        for z in zeilen():
            aus.writerow(z); woerter.add(z[0]); n += 1
    (WURZEL / "wortliste.txt").write_text("\n".join(sorted(woerter)) + "\n", encoding="utf-8")
    print(len(woerter), "Wortformen,", n, "Zeilen")
