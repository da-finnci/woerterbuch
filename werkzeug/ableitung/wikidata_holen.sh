#!/bin/sh
# Holt alle deutschen Lexeme mit ihren Formen von Wikidata (CC0) nach quellen/wikidata/ (100 Abfragen, rund 5 Minuten).
set -e
cd "$(dirname "$0")/../.."
mkdir -p quellen/wikidata
for i in $(seq -w 0 99); do
  curl -sSf -m 120 -G https://query.wikidata.org/sparql -H "Accept: text/csv" -A "freie-deutsche-wortliste/1.0 (https://github.com/da-finnci/woerterbuch)" \
    --data-urlencode "query=SELECT ?l ?c (SAMPLE(?lem) AS ?w) ?f (SAMPLE(?r) AS ?rr) (GROUP_CONCAT(DISTINCT STRAFTER(STR(?g),'entity/');separator=' ') AS ?gg) WHERE { ?l dct:language wd:Q188; wikibase:lexicalCategory ?c; wikibase:lemma ?lem . FILTER(STRENDS(STR(?l),'$i')) OPTIONAL { ?l ontolex:lexicalForm ?f . ?f ontolex:representation ?r . OPTIONAL { ?f wikibase:grammaticalFeature ?g } } } GROUP BY ?l ?c ?f" \
    > "quellen/wikidata/f$i.csv"
  sleep 2
done
: > quellen/wikidata/geschlecht.csv          # grammatisches Geschlecht (P5185)
for i in 0 1 2 3 4 5 6 7 8 9; do
  curl -sSf -m 120 -G https://query.wikidata.org/sparql -H "Accept: text/csv" -A "freie-deutsche-wortliste/1.0 (https://github.com/da-finnci/woerterbuch)" \
    --data-urlencode "query=SELECT ?l ?g WHERE { ?l dct:language wd:Q188; wdt:P5185 ?g . FILTER(STRENDS(STR(?l),'$i')) }" \
    | tail -n +2 | tr -d '\r' | sed 's#http://www.wikidata.org/entity/##g' >> quellen/wikidata/geschlecht.csv
  sleep 2
done
