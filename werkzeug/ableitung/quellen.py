"""Liest die freie Quelle und liefert Kandidaten in normaler Schreibung.

Trennmuster-Wortliste (MIT): nur Wörter, die nach reformierter Rechtschreibung gelten
(Feld 2 oder Feld 4 belegt).
"""
import os
TM = os.environ.get("TRENNMUSTER", "quellen/languages-german/wortliste")

def trennmuster():
    """Wort -> Trennung mit Morphemgrenzen (= Fuge, < Präfix, > Suffix)."""
    out = {}
    for line in open(TM, encoding="utf-8"):
        f = line.rstrip("\n").split("#")[0].strip().split(";")
        if len(f) < 2: continue
        t = f[1] if not (f[1].startswith("-") and f[1][1:2].isdigit()) else (f[3] if len(f) > 3 and not f[3].startswith("-4") else None)
        if t: out[f[0]] = t
    return out
