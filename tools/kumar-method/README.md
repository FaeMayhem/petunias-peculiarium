# Kumar Method promo kit (28 Dec 2026)

Petunia's version of the Kumar Method meme (@thekumarmethod): she announces she is
coming for every ghost tour guide's job to become the number one dark history
influencer. Built once with the undressed turn renders; Marie calls that one mid.
**The plan: once the 3D Petunia is dressed (burgundy tour gown), stand her in her
front parlor and shoot this again.** Everything here is reusable for that remake.

## What lives where
- Drive → the renders folder ("Kumar Method" files, 28 Dec 2026): the v1 video,
  the mastered 30s audio, and a kit zip with the prepped vocal takes, the cut
  music stabs, the source beat, and the original reference video.
- This folder: the render harness and the two build scripts.

## The audio (already final — reuse as-is)
petunia-kumar-30s.mp3 (30.2s, -16 LUFS, TP -1.5). Vocal prep followed the house
pipeline: deadpan take, Praat PSOLA -2 semitones (lands 154 Hz), 7 kHz cut,
gap-noise cleanup. Structure, in order (line → stab):
  name+anatomist → A | 203 years old → B | "steal your jobs." (hard cut mid-
  sentence, masked by stab) → B | wellness girls / bone saw → A | "You have been
  warned." → outro tail (2.3s) | "please follow me anyway." (dry)
Stabs are cut from Marie's extracted beat (~132 BPM, hits at 0.57/1.95/3.30/4.70/6.05),
boosted +9 dB, 30 ms fade-in so they don't click.

## The look (matched to the reference video, which is in the Drive kit)
- Dim figure, face readable but low; warm light on hair/shoulders dying toward
  the floor; near-black background with a faint warm halo behind the head.
- White dust sheet recolored to near-black (#17151a-ish) — the approved covering
  until she is dressed. make_plates.py does this; skip it once she wears the gown.
- Captions: IM FELL English, red 0xD81F26, borderw 5 black; slam words in
  IM FELL English SC, big. Captions sit at the collar line or lower, never on
  her face. Punch beats flash white (white@0.55 for 0.1s), not red.
- Zooms gentle (the 600x1080 turn renders don't survive more than ~1.2x);
  with high-res parlor renders the Kumar-style face punch-ins become possible.

## Remake steps (dressed Petunia in the parlor)
1. Render her in the parlor — tools/parlor_petunia.py (needs Blender), ideally
   at 1200+ px wide so slams can punch into her face.
2. python3 tools/kumar-method/make_plates.py <renders-dir> — skip the recolor.
3. python3 tools/kumar-method/render_scenes.py — scene table + captions are in
   the script; drop in the same petunia-kumar-30s.mp3 from Drive.

render3d.html + room-render.js here are the real-time head harness used for the
first drafts (light presets ?look=kumar|backlit, ?sheet=black, camera via
__p3.set) — serve the repo root, open /tools/kumar-method/render3d.html after
copying room-render.js next to room.js in assets/petunia3d/.
