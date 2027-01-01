"""Holt einwortige deutsche Bezeichnungen aus Wikidata (CC0) in kleinen Abschnitten. Bereits geholte Abschnitte werden übersprungen.

artikel_*.csv  Artikelnamen der deutschen Wikipedia mit den Klassen des Objekts (P31, P279)
klassen_*.csv  Bezeichnungen aller Objekte, die selbst Klassen sind (P279)
"""
import concurrent.futures, pathlib, subprocess, time
ZIEL = pathlib.Path(__file__).resolve().parents[2] / "quellen/grundformen/wikidata"
KURZ = 'FILTER(!CONTAINS(STR(?n)," ") && STRLEN(STR(?n))<17)'
ABFRAGEN = {
    "artikel": """SELECT ?i (STR(?n) AS ?w) (STRAFTER(STR(?c),"entity/") AS ?k) (BOUND(?s) AS ?o) WHERE { hint:Query hint:optimizer "None" .
 SERVICE bd:slice { ?a schema:isPartOf <https://de.wikipedia.org/> . bd:serviceParam bd:slice.offset %d . bd:serviceParam bd:slice.limit %d }
 ?a schema:name ?n . """ + KURZ + """ ?a schema:about ?i . OPTIONAL { ?i wdt:P31 ?c } OPTIONAL { ?i wdt:P279 ?s } }""",
    "klassen": """SELECT ?i (STR(?n) AS ?w) ?p WHERE { hint:Query hint:optimizer "None" .
 SERVICE bd:slice { ?i wdt:P279 ?c . bd:serviceParam bd:slice.offset %d . bd:serviceParam bd:slice.limit %d }
 { ?i rdfs:label ?n . BIND("l" AS ?p) } UNION { ?i skos:altLabel ?n . BIND("a" AS ?p) } FILTER(LANG(?n)="de") """ + KURZ + " }"}
WURZELN = {"siedlung": "Q486972", "region": "Q82794", "volk": "Q41710", "sprache": "Q34770", "waehrung": "Q8142"}
NAMEN = """SELECT DISTINCT (STR(?n) AS ?w) WHERE { hint:Query hint:optimizer "None" . ?c wdt:P279* wd:%s . ?i %s ?c . ?i %s ?n . FILTER(LANG(?n)="de") """ + KURZ + " }"


def frage(q, ziel, zeit=75):
    r = subprocess.run(["curl", "-sS", "-f", "-m", str(zeit), "https://query.wikidata.org/sparql", "-H", "Accept: text/csv", "-A", "freie-deutsche-wortliste/1.0 (https://github.com/da-finnci/woerterbuch)", "--data-urlencode", "query=" + q], capture_output=True)
    if r.returncode or b"TimeoutException" in r.stdout or b"java." in r.stdout: return False
    ziel.write_bytes(r.stdout); return True


def einzeln(name, q):
    ziel = ZIEL / f"{name}.csv"
    for t in range(6):
        if ziel.exists() or frage(q, ziel): return
        time.sleep(10 + 20 * t)
    raise SystemExit(f"{name}: keine Antwort")


def abschnitt(art, o, n, t=0):
    ziel = ZIEL / f"{art}_{o:08d}_{n}.csv"
    if ziel.exists() or frage(ABFRAGEN[art] % (o, n), ziel): return 0
    time.sleep(5 + 10 * t)
    if t >= 2 and n > 2000: return sum(abschnitt(art, o + k * (n // 4), n // 4) for k in range(4))
    return 1 if t >= 5 else abschnitt(art, o, n, t + 1)


for name, q in WURZELN.items(): einzeln("art_" + name, f'SELECT DISTINCT (STRAFTER(STR(?c),"entity/") AS ?k) WHERE {{ ?c wdt:P279* wd:{q} }}')
for name in ("volk", "sprache", "waehrung"):
    for i, (p, l) in enumerate(((p, l) for p in ("wdt:P31", "wdt:P279") for l in ("rdfs:label", "skos:altLabel"))): einzeln(f"namen_{name}_{i}", NAMEN % (WURZELN[name], p, l))
einzeln("namen_bewohner_0", 'SELECT DISTINCT (STR(?n) AS ?w) WHERE { ?i wdt:P1549 ?n FILTER(LANG(?n)="de") }')
with concurrent.futures.ThreadPoolExecutor(4) as p:
    for art, schritt, ende in (("artikel", 50000, 3900000), ("klassen", 5000, 5285000)):
        print(art, "nicht geholt:", sum(p.map(lambda o: abschnitt(art, o, schritt), range(0, ende, schritt))))
