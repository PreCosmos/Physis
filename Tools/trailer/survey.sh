#!/bin/sh
# survey.sh NAME: twelve standard views of the level open in the editor (the levels since Arche share one layout:
# arrival south, a house, a first set piece, a market, west and east districts, a rock, a court in the north).
cd "/mnt/Games/Unreal Projects/Physis"
sed "s/^/$1_/; s/^$1_@/@$1_/" <<'LINES' | Tools/trailer/batch.sh survey_$1 > Saved/Trailer/v2/scout/survey_$1.log 2>&1; tail -1 Saved/Trailer/v2/scout/survey_$1.log
arrive -530 -10 3 -500 20 2 60
house -335 -32 4 -290 0 5 60
piece -242 14 3 -215 34 6 60
market -104 -12 4 -70 10 4 60
west -4 -190 6 40 -250 4 60
east -4 190 6 40 250 6 60
rock 212 268 6 262 320 25 60
mid 150 -60 8 300 60 10 60
courtfar 335 -22 6 440 0 15 60
court 398 -26 4 452 0 10 60
@airs -640 0 200 200 0 20 70
@airw 0 -520 160 200 100 20 70
LINES
