The parlor's baked scene (textures packed), matching assets/parlor-baked/ on the branch parlor/decanter.
Copy parlor-scene-baked.blend to /home/claude/scratch/parlor-bake/scene.blend. Never run `parlor_bake.py build` over it: that lays the maps out differently and every light must be baked again.
`python3 tools/parlor_bake.py albedo` (about a minute) redoes the colours only. `export` also needs the light maps (.npy), which are not here.
