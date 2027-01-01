import unittest
from woerterbuch import grammatik as G, klassen as K
from woerterbuch.bauen import adjektivformen


def f(x):
    return {a for a, _ in x}


class Verben(unittest.TestCase):
    def test_schwach(self):
        self.assertEqual(f(G.verb("sagen")), set("sagen sage sag sagst sagt sagest saget sagte sagtest sagten sagtet gesagt sagend "
                         "sagende sagendem sagenden sagender sagendes Sagen Sagens".split()))

    def test_dental(self):
        x = f(G.verb("atmen"))
        self.assertTrue({"atme", "atmest", "atmet", "atmete", "geatmet"} <= x)
        self.assertFalse({"atm", "atmst", "atmt"} & x)

    def test_stark(self):
        x = f(G.verb("geben", passiv=True))
        self.assertTrue({"gib", "gibst", "gibt", "gab", "gabst", "gäbe", "gäb", "gegeben", "gegebenes", "gegebnes"} <= x)
        self.assertFalse({"gebst", "gebte", "gegebt"} & x)

    def test_trennbar(self):
        x = f(G.verb("abgeben", "ab", passiv=True, zu=True))
        self.assertTrue({"abgibst", "abgegeben", "abzugeben", "abzugebendes"} <= x)
        self.assertFalse({"abgib", "abzugebend", "abgeabt"} & x)

    def test_kein_e_einschub(self):
        x = f(G.verb("wandern"))
        self.assertTrue({"wandere", "wandre", "wander", "wanderst"} <= x)
        self.assertFalse({"wanderest", "wanderet", "wandrest"} & x)

    def test_verkuerzung_vor_r(self):
        self.assertNotIn("kellnre", f(G.verb("kellnern")))

    def test_vokalisch(self):
        x = f(G.verb("sehen", passiv=True))
        self.assertTrue({"sehn", "gesehn", "siehe", "sieh"} <= x)
        self.assertNotIn("knin", f(G.verb("knien")))

    def test_stark_und_schwach(self):
        self.assertTrue({"erschrickst", "erschreckst", "erschrak", "erschreckte"} <= f(G.verb("erschrecken")))

    def test_getrennte_formen(self):
        ohne, mit = f(G.verb("ausbaken", "aus")), f(G.verb("ausbaken", "aus", getrennt=True))
        self.assertEqual(mit - ohne, {"bak", "bake", "bakst", "bakt", "bakest", "baket", "baken", "bakte", "baktest", "bakten", "baktet"})

    def test_unpersoenlich(self):
        x = f(G.verb("schneien", unpersoenlich=True))
        self.assertTrue({"schneit", "schneite", "geschneit"} <= x)
        self.assertFalse({"schneist", "schneitest"} & x)

    def test_englisch(self):
        self.assertNotIn("tim", f(G.verb("timen", stummes_e=True)))

    def test_modal(self):
        x = f(G.verb("dürfen"))
        self.assertTrue({"darf", "dürfte", "gedurft"} <= x)
        self.assertNotIn("dürf", x)


class Adjektive(unittest.TestCase):
    def test_tilgung(self):
        self.assertTrue({"dunkle", "dunkler", "dunkelste"} <= f(G.adjektiv("dunkel", "k")))
        self.assertNotIn("dunkele", f(G.adjektiv("dunkel", "k")))
        self.assertTrue({"trockene", "trockne"} <= f(G.adjektiv("trocken", "k", "n")))

    def test_umlaut(self):
        x = f(G.adjektiv("alt", "u"))
        self.assertTrue({"älter", "älteste"} <= x)
        self.assertNotIn("alter st", x)

    def test_y(self):
        x = f(adjektivformen("sexy", "k", "", "", "i"))
        self.assertTrue({"sexy", "sexyer", "sexyste"} <= x)
        self.assertFalse({"sexye", "sexyeste"} & x)

    def test_keine_steigerung(self):
        self.assertEqual(len(f(G.adjektiv("minimal"))), 6)


class Substantive(unittest.TestCase):
    def test_haus(self):
        self.assertEqual(f(G.substantiv("Haus", ("es",), ("Häuser",))), {"Haus", "Hauses", "Hause", "Häuser", "Häusern"})

    def test_dativ_e(self):
        self.assertNotIn("Floh" + "e", f(G.substantiv("Floh", ("s", "es"), ("Flöhe",))))
        self.assertNotIn("Sexe", f(G.substantiv("Sex", ("", "es"), (), dativ_e=False)))

    def test_herz(self):
        self.assertIn("Herzen", f(G.substantiv("Herz", ("ens",), ("Herzen",))))


class Klassen(unittest.TestCase):
    def test_zahlen(self):
        x = f(K.zahlen())
        self.assertTrue({"siebzehn", "sechzig", "einundzwanzigste", "drittel", "zwölffach", "siebtens", "dreizehnt", "sechse"} <= x)
        self.assertFalse({"siebenzehn", "sechszig", "einsundzwanzig"} & x)

    def test_tonsilben(self):
        self.assertTrue(set("do re mi fa sol la si".split()) <= f(K.toene()))

    def test_pronomen(self):
        self.assertTrue({"unsre", "unserm", "eure", "derselbe", "demselben", "jenes"} <= f(K.pronomen()))


class Spielform(unittest.TestCase):
    def test_zeichen(self):
        self.assertEqual([G.spielform(x) for x in ("Größe", "Café", "Œuvre", "über")], ["GRÖSSE", "CAFE", "OEUVRE", "ÜBER"])


if __name__ == "__main__":
    unittest.main()
