"""Google Books Ngrams (Deutsch, Fassung 2020): Vorkommen und Zahl der Bände ab 1970 je Schreibweise und Wortart. Argument: Nummer der Datei, 0 bis 7."""
import pathlib, re, subprocess, sys
ZIEL = pathlib.Path(__file__).resolve().parents[2] / "quellen/grundformen/books"
i = int(sys.argv[1]); passt = re.compile("[A-Za-zÄÖÜäöüß]{2,16}(_[A-Z]+)?").fullmatch
url = f"https://storage.googleapis.com/books/ngrams/books/20200217/ger/1-0000{i}-of-00008.gz"
p = subprocess.Popen(f"curl -sSf --retry 5 {url} | gzip -dc", shell=True, stdout=subprocess.PIPE)
with open(ZIEL / f"{i}.tsv", "w", encoding="utf-8") as aus:
    for z in p.stdout:
        w, _, rest = z.partition(b"\t"); w = w.decode("utf-8", "replace")
        if not passt(w): continue
        n = v = 0
        for y in rest.split(b"\t"):
            a = y.split(b",")
            if a[0] >= b"1970": n += int(a[1]); v += int(a[2])
        if v >= 3: aus.write(f"{w}\t{n}\t{v}\n")
if p.wait(): sys.exit(f"Datei {i}: Abbruch beim Laden")
