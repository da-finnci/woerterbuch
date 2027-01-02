#!/bin/sh
# Leitet daten/abgeleitet/ neu aus der Trennmuster-Wortliste und Wikidata ab (rund 5 Minuten). Vorher die Quellen holen, siehe doku/QUELLEN.md.
set -e
cd "$(dirname "$0")/../.."
mkdir -p bau
rm -f bau/zusatz_*.tsv
A=werkzeug/ableitung
python3 -I $A/verben_finden.py
python3 -I $A/adjektive_finden.py & a=$!
python3 -I $A/substantive_finden.py
wait $a
python3 $A/tabellen_bauen.py bau ohne-wikidata
python3 $A/luecken.py                          # zweiter Durchgang für bisher nicht erklärte Wörter
python3 $A/tabellen_bauen.py bau ohne-wikidata
if [ -d quellen/wikidata ]; then               # sonst gilt die mitgelieferte Auswahl werkzeug/ableitung/daten/wikidata_*.tsv
  python3 $A/bestand.py bau/ohne_wikidata.txt
  python3 -I $A/wikidata_finden.py bau/ohne_wikidata.txt
fi
python3 $A/tabellen_bauen.py
