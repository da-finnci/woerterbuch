"""Stichwörter aus Konrad Duden, Vollständiges Orthographisches Wörterbuch der deutschen Sprache (3. Auflage, 1890, gemeinfrei) -> daten/duden1890.txt
Aufruf: duden1890.py TEXTDATEI (https://www.gutenberg.org/ebooks/75007.txt.utf-8)"""
import pathlib, re, sys
text = open(sys.argv[1], encoding="utf-8").read()
text = text[text.index("+Aal"):text.index("*** END")]
ohne_akzent = str.maketrans("éèàâêôçñë", "eeaaeocne")
woerter = set()
for m in re.findall(r"\+([^+\n]{2,60})\+", text):            # Stichwörter stehen zwischen Pluszeichen
    for w in re.split("[ ,;/]+", m):
        w = re.sub(r"[\[\]().|!?]", "", w)                         # Wortteile wie =seitig zählen nicht
        if re.fullmatch("[A-Za-zÄÖÜäöüßéèàâêôçñë]+(-[A-Za-zäöü]+)*", w) and len(w) > 1: woerter.add(w.replace("-", "").translate(ohne_akzent))
ziel = pathlib.Path(__file__).parent / "daten/duden1890.txt"
ziel.write_text("".join(w + "\n" for w in sorted(woerter, key=lambda w: (w.lower(), w))), encoding="utf-8")
print(len(woerter), "Stichwörter")
