"""Geschlossene Wortklassen: Pronomen und Artikel, Zahlwörter, Ton- und Buchstabennamen (K1-K4)."""
import re
from .grammatik import adjektiv, _gebeugt, ENDUNGEN

ART = "e em en er es".split()


def pronomen():
    r = [(w, "Personalpronomen") for w in "ich mich mir mein meiner du dich dir deiner er ihn ihm sein seiner sie ihr "
         "ihrer es wir uns unser euch euer sich ihnen man".split()]
    r += [(w, "Artikel, Relativpronomen") for w in "der die das des dem den dessen deren derer denen".split()]
    r += [(w, "Fragepronomen") for w in "wer was wem wen wes wessen".split()]
    r += [(w, "Indefinitpronomen") for w in "jemand jemandem jemanden jemandes niemand niemandem niemanden niemandes "
          "etwas nichts jedermann jedermanns irgendwer irgendwen irgendwem irgendwessen irgendetwas irgendwas irgendjemand "
          "irgendjemandem irgendjemanden irgendjemandes".split()]
    for w in "ein mein dein sein ihr kein irgendein".split():
        r += [(w, "Pronomen, ungebeugt")] + _gebeugt(w, "Pronomen")
        r.append((w + "s", "Pronomen, Neutrum (verkürzt)"))
    for w, kurz in (("unser", "unsr"), ("euer", "eur")):
        r += [(w, "Pronomen, ungebeugt")] + (_gebeugt(w, "Pronomen") if w == "unser" else []) + _gebeugt(kurz, "Pronomen")
        r += [(w + "m", "Pronomen, Dativ (verkürzt)"), (w + "n", "Pronomen (verkürzt)"), (w + "s", "Pronomen, Neutrum (verkürzt)")]
    for w in "dies jen jed jedwed jeglich welch solch manch irgendwelch etwelch all beid etlich mehrer ebensolch derartig folgend".split():
        r += _gebeugt(w, "Pronomen")
    r += [(w, "Pronomen, ungebeugt") for w in "dies welch solch manch all".split()]
    for a in "der die das des dem den".split():
        r += [(a + "selbe" + e, "Pronomen") for e in (("", "n") if a in ("der", "die", "das") else ("n",)) if a + e not in ("dern", "dasn")]
        r += [(a + "jenige" + e, "Pronomen") for e in (("", "n") if a in ("der", "die", "das") else ("n",)) if a + e not in ("dern", "dasn")]
    for w in "meinig deinig seinig ihrig unsrig unserig eurig".split():
        r += _gebeugt(w, "Pronomen")[:1] + [(w + "en", "Pronomen")]
    r += _gebeugt("ander", "Zahlwort") + _gebeugt("andr", "Zahlwort") + [("andern", "Zahlwort"), ("anderm", "Zahlwort"), ("anders", "Zahlwort")]
    return r


EINER = "null eins zwei drei vier fünf sechs sieben acht neun zehn elf zwölf".split()
ZEHNER = {2: "zwanzig", 3: "dreißig", 4: "vierzig", 5: "fünfzig", 6: "sechzig", 7: "siebzig", 8: "achtzig", 9: "neunzig"}


def zahlwort(n):
    if n < 13:
        return EINER[n]
    if n < 20:
        return {16: "sech", 17: "sieb"}.get(n, EINER[n - 10]) + "zehn"
    if n < 100:
        z, e = divmod(n, 10)
        return ZEHNER[z] if not e else ("ein" if e == 1 else EINER[e]) + "und" + ZEHNER[z]
    if n < 1000:
        h, rest = divmod(n, 100)
        return ("ein" if h == 1 else EINER[h]) + "hundert" + (zahlwort(rest) if rest else "")
    t, rest = divmod(n, 1000)
    return ("ein" if t == 1 else zahlwort(t)) + "tausend" + (zahlwort(rest) if rest else "")


def ordnungsstamm(n):
    if n in (1, 3, 7, 8):
        return {1: "erst", 3: "dritt", 7: "siebt", 8: "acht"}[n]
    return zahlwort(n) + ("t" if n < 20 else "st")


def zahlen():
    """K2: Welche Zahlen Grundformen sind: 0-99, volle Hunderter und Tausender bis neun, zehn- und hunderttausend."""
    r = []
    grund = list(range(100)) + [100 * i for i in range(1, 10)] + [1000 * i for i in range(1, 11)] + [100000]
    woerter = {n: zahlwort(n) for n in grund}
    woerter |= {"elfhundert": "elfhundert", "zwölfhundert": "zwölfhundert"}
    for n, w in woerter.items():
        r.append((w, "Zahlwort"))
        if isinstance(n, int) and n:
            r += _gebeugt(ordnungsstamm(n), "Ordnungszahl")
    for w, st in (("hundert", "hundertst"), ("tausend", "tausendst"), ("abertausend", None), ("aberhundert", None)):
        r += [(w, "Zahlwort"), (w + "e", "Zahlwort"), (w + "en", "Zahlwort"), (w + "er", "Zahlwort")]
        if st:
            r += _gebeugt(st, "Ordnungszahl") + [(st + "el", "Bruchzahl")]
    r += [(w, "Zahlwort") for w in "zwo zwote zwotem zwoten zwoter zwotes zween beide zweie dreie viere fünfe sechse siebene achte neune "
          "zehne elfe zwölfe zweien dreien vieren fünfen sechsen sieben achten neunen zehnen elfen zwölfen zweier dreier "
          "fuffzehn fuffzig".split()]
    for n in list(range(3, 21)) + [10 * i for i in range(3, 10)] + [100, 1000]:            # Drittel, Zwanzigstel
        w = {3: "drittel", 7: "siebtel", 8: "achtel"}.get(n, zahlwort(n) + ("tel" if n < 20 else "stel"))
        w = {100: "hundertstel", 1000: "tausendstel"}.get(n, w)
        r += [(w, "Bruchzahl"), (w[0].upper() + w[1:], "Bruchzahl"), (w[0].upper() + w[1:] + "s", "Bruchzahl, Genitiv"),
              (w[0].upper() + w[1:] + "n", "Bruchzahl, Dativ Plural")]
    for n in list(range(1, 21)) + [10 * i for i in range(3, 10)] + [100, 1000]:             # erstens, zwanzigstens
        r.append(({100: "hundertst", 1000: "tausendst"}.get(n, ordnungsstamm(n)) + "ens", "Zahladverb"))
    for n in list(range(1, 13)) + [10 * i for i in range(2, 10)] + [100, 1000]:             # K3
        w = {1: "ein", 100: "hundert", 1000: "tausend"}.get(n, zahlwort(n))
        r += [(w + "mal", "Zahladverb"), (w + "erlei", "Zahladverb")]
        for x in ("fach", "malig", "jährig", "teilig", "stellig", "stündig", "tägig", "wöchig", "monatig")[:9 if n < 13 else 3]:
            r += adjektiv(w + x, bestimmung="Zahladjektiv")
    for n in range(2, 20):
        r.append((ordnungsstamm(n), "zu zweit, zu dritt"))
    for z in list(ZEHNER.values()) + ["zehn", "hundert", "tausend"]:                       # die Zwanziger
        g = z[0].upper() + z[1:] + "er"
        r += [(z + "er", "unveränderlich: zwanziger Jahre"), (g, "Substantiv"), (g + "s", "Substantiv, Genitiv"), (g + "n", "Substantiv, Dativ Plural")]
    for w in ["Einer", "Zweier", "Dreier", "Vierer", "Fünfer", "Sechser", "Siebener", "Achter", "Neuner", "Elfer", "Zwölfer"]:
        r += [(w, "Substantiv"), (w + "s", "Substantiv, Genitiv"), (w + "n", "Substantiv, Dativ Plural")]
    for w in ["Null", "Eins", "Zwei", "Drei", "Vier", "Fünf", "Sechs", "Sieben", "Acht", "Neun", "Zehn", "Elf", "Zwölf", "Dreizehn"]:
        r += [(w, "Substantiv")] + ([(w + "en", "Substantiv, Plural")] if w not in ("Sieben",) else [])
    for h in ("ein", "zwei", "drei", "vier", "fünf", "sechs"):
        r.append((h + "einhalb" if h != "ein" else "eineinhalb", "Zahlwort"))
    r += [("anderthalb", "Zahlwort"), ("siebeneinhalb", "Zahlwort"), ("achteinhalb", "Zahlwort"), ("neuneinhalb", "Zahlwort"), ("zehneinhalb", "Zahlwort")]
    return r


def toene():
    """K4: Tonsilben und Tonnamen; Buchstabennamen"""
    r = [(w, "Tonsilbe") for w in "do re mi fa sol la si ti".split()]
    for t in ["Ces", "Cis", "Des", "Dis", "Es", "Eis", "Fes", "Fis", "Ges", "Gis", "As", "Ais", "His",
              "Ceses", "Cisis", "Deses", "Disis", "Eses", "Eisis", "Feses", "Fisis", "Geses", "Gisis", "Asas", "Aisis", "Hisis"]:
        r.append((t, "Tonname (auch Genitiv und Plural)"))
    r += [(t, "Tonname") for t in ("Heses",)]
    for b in ("Alpha Beta Gamma Delta Epsilon Zeta Eta Theta Jota Iota Kappa Lambda My Ny Xi Omikron Pi Rho Sigma Tau Ypsilon Phi "
              "Chi Psi Omega Digamma Jot Eszett Aleph").split():
        r += [(b, "Buchstabenname"), (b + "s", "Buchstabenname, Genitiv und Plural")]
    return r


def alle():
    return [("Pronomen", *x) for x in pronomen()] + [("Zahl", *x) for x in zahlen()] + [("Ton- und Buchstabenname", *x) for x in toene()]


PRON = {"dies": "dieser", "jen": "jener", "jed": "jeder", "jedwed": "jedweder", "jeglich": "jeglicher", "welch": "welcher", "solch": "solcher", "manch": "mancher", "irgendwelch": "irgendwelcher", "etwelch": "etwelcher",
        "all": "alle", "beid": "beide", "etlich": "etliche", "mehrer": "mehrere", "unsr": "unser", "eur": "euer", "ander": "anderer", "andr": "anderer", "folgend": "folgender", "derartig": "derartiger", "ebensolch": "ebensolcher"}


def grundform(art, w, b):
    """Grundform einer Form aus den geschlossenen Klassen: dritten -> dritte, jedem -> jeder"""
    m = re.match(r"(Zahladjektiv|Ordnungszahl|Pronomen|Zahlwort), (.*)", b)
    if m and m[2] in {x for _, x in ENDUNGEN}:
        st = re.sub("(e|em|en|er|es)$", "", w)
        if m[1] == "Ordnungszahl": return st + "e"
        return st if m[1] == "Zahladjektiv" else PRON.get(st, st)
    if art == "Pronomen": return PRON.get(w, w)
    if "Genitiv" in b and "auch" not in b and w.endswith("s"): return w[:-1]
    if "Dativ Plural" in b and w.endswith("n"): return w[:-1]
    return w
