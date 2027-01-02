"""Prüft Regeln aus doku/REGELN.md an der fertig gebauten Liste."""
import csv
import re
import unittest
from woerterbuch.bauen import WURZEL, bauen, eintraege, grundformen, tabelle, BUCHSTABEN, G


class Liste(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.w = bauen()

    def test_datei_ist_aktuell(self):
        self.assertTrue((WURZEL / "wortliste.txt").read_text(encoding="utf-8").split() == sorted(self.w), "wortliste.txt neu bauen")

    def test_zeichen_und_laenge(self):
        self.assertTrue(all(2 <= len(x) <= 15 and set(x) <= BUCHSTABEN for x in self.w))

    def test_erlaubt(self):
        for x in "DO RE MI FA SOL LA SI XI QI AA HM PST ST JOT ESZETT JEEP IRIN DEUTSCH KITA FÜRS AIDS FINSTRE TEURE TEUERE HÄUSER TISCHE GUT BESSER TUE NÄCHSTE BÄCKST BESTEN".split():
            self.assertTrue(x in self.w, x)

    def test_verboten(self):
        for x in "PARIS THOMAS BERLIN VORDRE PKW TOI QUO WANDEREST UEBER GROESSE MINIMALSTE".split():
            self.assertFalse(x in self.w, x)

    def test_eigene_regeln(self):
        for x in "UNTERLEGTES UNTERGELEGT DURCHDACHTE LANDÄRZTIN GARTENFREUNDIN KONKRET INTERNATIONAL VERWIRRENDERE STUFENWEISEN PILOTEN NACHBARN WAHLVORSTEHERIN ABZUFAHRENDE ALKOHOLHÄLTIG ANDERSFÄRBIG GESICHTS PINSELS HANDS BÖTE KONTI PIZZEN SCHUTZHERRN ABGENUTZTERE NEBENRAUMES FERIEN".split():
            self.assertTrue(x in self.w, x)
        for x in "UMTAUSCHTES KOPFHÖRERIN MAUERSEGLERIN GLÜCKLICHERWEISEN NACHBAREN ANZUZUHÄNGENDEN HELDE GEANBERAUMT ÜBERSTÄRKENS CURVYE SCOR MOTORES ABENDES SCHUTZHERRES BESCHUF".split():
            self.assertFalse(x in self.w, x)

    def test_jede_grundform_hat_formen(self):
        da = {(w, a) for a, w, _ in eintraege()}
        self.assertEqual(grundformen().keys() - da, set()); self.assertEqual(da - grundformen().keys(), set())

    def test_kurze_woerter(self):
        for x in "AB QI XI ÜB ÄH EIL ABI UNI HIMBEERE EBENE EINLUD KNIEHOHE UMFIEL BAK SAM HÜF GRATINIERE UPGEDATET GERADES".split():
            self.assertTrue(x in self.w, x)
        for x in "GEEINLADET UMFALLTE FAK TAX EINBEZIEHTES DOP RAV BIK KNIEHOCHE".split():
            self.assertFalse(x in self.w, x)


def zeilen(name):
    with open(WURZEL / name, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter=";"))


class Dateien(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.w = set((WURZEL / "wortliste.txt").read_text(encoding="utf-8").split())
        cls.csv = zeilen("woerterbuch.csv")
        cls.ids = {z["ID"] for z in zeilen("grundformen/quellen.csv")}

    def test_grundformen(self):
        with open(WURZEL / "grundformen/grundformen_gesammelt.csv", encoding="utf-8-sig", newline="") as f: z = list(csv.DictReader(f, delimiter=";"))
        self.assertEqual(len(z), len({(x["Grundform"], x["Wortart"]) for x in z}))
        for x in z:
            q = {y.split(":")[0] for y in x["Quellen"].split(",")}
            self.assertTrue(q <= self.ids, x); self.assertTrue(x["Herkunft"] or not q & {"RG", "BU"}, x)

    def test_gefiltert(self):
        def lies(n):
            with open(WURZEL / n, encoding="utf-8-sig", newline="") as f: return {(z["Grundform"], z["Wortart"]): z for z in csv.DictReader(f, delimiter=";")}
        alle, gut, weg = lies("grundformen/grundformen_gesammelt.csv"), lies("grundformen/grundformen.csv"), lies("grundformen/grundformen_aussortiert.csv")
        self.assertFalse(gut.keys() & weg.keys()); self.assertEqual(alle.keys() - gut.keys(), weg.keys())
        self.assertFalse([x for x, z in gut.items() if z["Quellen"] == "KI"])
        self.assertTrue(all(z["Regel"] and z["Grund"] for z in weg.values()))
        self.assertFalse([x for x, z in gut.items() if len(x[0]) > 3 and not z["Herkunft"].startswith("einzeln geprüft") and {y.split(":")[0] for y in z["Quellen"].split(",")} <= {"WA", "WB", "ND"}])
        b = lies("bewertung/bewertung.csv")
        self.assertTrue(all((int(z["Stufe"]) >= 5) == (z["Urteil"] == "in") and z["Begründung"] and 1 <= int(z["Regel"]) <= 10 for z in b.values()))
        self.assertEqual([x for x, z in gut.items() if x not in b and not z["Herkunft"].startswith("einzeln geprüft")], [("Mase", "Substantiv"), ("zerschrunden", "Adjektiv")]);      # F9 und F10: bewertet als Verb und als Masen
        self.assertFalse([x for x, z in weg.items() if z["Regel"] == "F8" and b[x]["Urteil"] == "in"])
        self.assertFalse([x for x, z in gut.items() if x in b and b[x]["Urteil"] == "out" and not (",DU" in z["Quellen"] and int(b[x]["Stufe"]) >= 3) and len(x[0]) > 3 and not z["Herkunft"].startswith("einzeln geprüft: ") and z["Wortart"] not in ("Zahl", "Pronomen", "Ton- und Buchstabenname")])
        woerter = {x[0] for x in gut}
        self.assertTrue({"Marke", "Beta", "Westend", "schön"} <= woerter); self.assertFalse({"Wassergräben", "Prüfpläne"} & woerter)
        self.assertTrue(all(z["Herkunft"].startswith(("Einzahl zu", "berichtigt aus")) for x, z in gut.items() if x not in alle))

    def test_csv_und_txt_gleich(self):
        self.assertEqual({z["Wort"] for z in self.csv}, self.w)

    def test_spalten(self):
        self.assertEqual(list(self.csv[0]), ["Wort", "Grundform", "Wortart", "Grammatik", "Definition"])

    def test_belegte_formen(self):
        for n in ("belegte_formen.txt", "belegte_formen_wikidata.txt"):
            formen = (WURZEL / "daten" / n).read_text(encoding="utf-8").split()
            self.assertFalse([f for f in formen if G.spielform(f) not in self.w][:5], n)

    def test_grundform_hat_quellen(self):
        q = grundformen(); self.assertFalse([z["Wort"] for z in self.csv if not q.get((z["Grundform"], z["Wortart"]))][:5])

    def test_definition(self):
        self.assertFalse([z["Wort"] for z in self.csv if not z["Definition"]][:5])

    def test_nichts_doppelt(self):
        """F12: Gleich geschriebene Grundformen haben keine Bedeutung gemeinsam, und jedes zusammengefasste Wort bleibt spielbar."""
        weg = list(tabelle("grundformen/daten/doppelt.tsv", WURZEL / "werkzeug")); da = grundformen()
        for w, a, w2, a2 in weg:
            self.assertNotIn((w, a), da); self.assertIn((w2, a2), da); self.assertIn(G.spielform(w), self.w)
        gruppen = {}
        for w, a, d in tabelle("definitionen.tsv"):
            gruppen.setdefault(G.spielform(w), []).append((w, a, d))
        for g in gruppen.values():
            teile = [(t, w, a) for w, a, d in g for t in {re.sub(r"^[^:]*: |\W", "", x).lower() for x in d.split(";")}]
            self.assertEqual(len(teile), len({t for t, _, _ in teile}), g)

    def test_dateigroesse(self):
        self.assertLess((WURZEL / "woerterbuch.csv").stat().st_size, 100 * 10**6)      # mehr nimmt GitHub nicht an

    def test_ausschluss(self):
        self.assertFalse({z[0] for z in tabelle("ausschluss.tsv")} & self.w)


if __name__ == "__main__":
    unittest.main()
