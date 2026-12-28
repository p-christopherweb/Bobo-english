#!/bin/sh
# Reconstruit index.html (branche android) depuis la base v24 : sh tools/i18n/build.sh base.html sortie.html
set -e
D=$(dirname "$0");T=$(mktemp -d)
python3 $D/apply_toy.py "$1" $T/1.html >/dev/null
python3 $D/apply_zone.py $T/1.html $T/2.html >/dev/null
python3 $D/apply_act.py $T/2.html $T/3.html >/dev/null
python3 $D/apply_act2.py $T/3.html $T/4.html >/dev/null
python3 $D/apply_act3.py $T/4.html $T/5.html >/dev/null
python3 $D/apply_v28.py $T/5.html "$2"
rm -rf $T
