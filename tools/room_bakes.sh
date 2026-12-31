#!/bin/bash
# all the bakes of one room, one after another: tools/room_bakes.sh <room> [small]   (the room's script is tools/<room>_bake.py, on roombake.py)
# A bake that is newer than the scene is skipped, so it can be run again after a stop. "small" = quick test bakes (colour 2048, lights 256 px, 16 samples), kept apart in
# <room>-bake-small so they never pass for the real ones. A room with loose things (roombake.loose) gets a third bake for each light, `loose`. Build first. Ends with the export. The log is <work folder>/bakes.log.
cd "$(dirname "$0")/.."; R=$1; W=/home/claude/scratch/$R-bake
if [ "$2" = small ]; then mkdir -p $W-small; cp -u $W/scene.blend $W-small/; W=$W-small; export PEC_LM_PX=256 PEC_LM_SAMPLES=16; fi
export PEC_BAKE_DIR=$W; L=$W/bakes.log; cp -u $W/scene.blend $W/scene-baked.blend
[ $W/alb-things.png -nt $W/scene.blend ] || { nice -n 5 python3 tools/${R}_bake.py albedo > $W/alb.log 2>&1; echo "$(date +%T) albedo $?" >> $L; }
for s in $(python3 -c "import re;print(' '.join(re.findall(r\"'(\w+)'\", re.search(r'^SOURCES = \((.*?)\)', open('tools/${R}_bake.py').read(), re.M).group(1))))"); do for g in things shell $(grep -q 'loose(' tools/${R}_bake.py && echo loose); do
  f=$W/lm-$g-$s.npy; [ $f -nt $W/scene.blend ] && continue
  nice -n 5 python3 tools/${R}_bake.py light $s $g > $W/b-$g-$s.log 2>&1; echo "$(date +%T) $g $s $? $(grep '^light' $W/b-$g-$s.log)" >> $L
done; done; python3 tools/${R}_bake.py export > $W/export.log 2>&1; echo "$(date +%T) ALL DONE, exported $?" >> $L
