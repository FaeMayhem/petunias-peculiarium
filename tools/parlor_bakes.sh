#!/bin/bash
# every bake of the parlor, one after another; a bake that is already there and newer than the scene is skipped, so this can be run again
cd /home/claude/petunias-peculiarium; W=/home/claude/scratch/parlor-bake; L=$W/bakes.log
[ $W/alb-things.png -nt $W/scene.blend ] || { nice -n 5 python3 tools/parlor_bake.py albedo > $W/alb.log 2>&1; echo "$(date +%T) albedo $?" >> $L; }
for s in sconce gas fire lamp sky; do for g in things shell; do
  f=$W/lm-$g-$s.npy; [ $f -nt $W/scene.blend ] && continue
  nice -n 5 python3 tools/parlor_bake.py light $s $g > $W/b-$g-$s.log 2>&1; echo "$(date +%T) $g $s $? $(grep '^light' $W/b-$g-$s.log)" >> $L
done; done; echo "$(date +%T) ALL DONE" >> $L
