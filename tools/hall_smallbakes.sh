#!/bin/bash
# small test bakes of the hall (segment 3): colour at 2048, lights at 256 px, 16 samples. Opus does the full ones (segment 4).
cd "$(dirname "$0")/.."
export PEC_ALB_PX=2048 PEC_LM_PX=256 PEC_LM_SAMPLES=16
cp /home/claude/scratch/hall-bake/scene.blend /home/claude/scratch/hall-bake/scene-baked.blend
python3 tools/hall_bake.py albedo
for src in gas sconce stair sky; do for m in shell things; do
  f=/home/claude/scratch/hall-bake/lm-$m-$src.npy
  [ -f "$f" ] && [ "$f" -nt /home/claude/scratch/hall-bake/scene-baked.blend ] && continue
  python3 tools/hall_bake.py light $src $m
done; done
( cd /home/claude/scratch && [ -x three170/node_modules/.bin/gltfpack ] || (mkdir -p three170 && cd three170 && npm install gltfpack >/dev/null 2>&1) )
python3 tools/hall_bake.py export
echo ALL DONE
