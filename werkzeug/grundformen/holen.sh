#!/bin/sh
# Holt die Quellen der Grundformen nach quellen/grundformen/. Wikidata-Lexeme und Trennmuster-Wortliste siehe doku/QUELLEN.md. Dauer: rund 2 Stunden.
set -e
cd "$(dirname "$0")/../.."
Z=quellen/grundformen
mkdir -p $Z/books $Z/wikidata
[ -d $Z/german-wordlist ] || git clone https://github.com/enz/german-wordlist $Z/german-wordlist
git -C $Z/german-wordlist checkout -q 1071d87d9535b57b80ec076c699f2578a28ee9dc
[ -f $Z/normdatei.ttl.gz ] || curl -sSfL -o $Z/normdatei.ttl.gz https://data.dnb.de/opendata/authorities-gnd-sachbegriff_lds.ttl.gz
python3 -I werkzeug/grundformen/wikidata_holen.py
for i in 0 1 2 3 4 5 6 7; do python3 -I werkzeug/grundformen/books_holen.py $i; done
