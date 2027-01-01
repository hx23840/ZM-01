#!/bin/sh
set -eu
python diagrams.py
python charts.py
for k in fit-66-80 worst-poses datum timing loads; do
 rsvg-convert -w 1600 -o "$k.png" "$k.svg"
done
