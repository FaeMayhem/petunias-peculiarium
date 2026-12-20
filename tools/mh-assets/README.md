# MakeHuman assets (CC0)

The neutral base body (`base.obj`), the default skeleton (`default.mhskel`) and its weights (`default_weights.mhw`), and a few shape targets, all from the MakeHuman project (github.com/makehumancommunity/makehuman, `makehuman/data`). They were released as CC0 in 2020; the licence text is `LICENSE.ASSETS.md`.

Marie agreed on 17 Dec 2026 that a CC0 base body is allowed: it carries no artist's style. Everything that makes it Petunia (proportions, face, hair, clothes and skin) is built on top of it in code, in `tools/mh_body.py` and `tools/char_blender.py`.

`targets/face/` (added 18 Dec 2026): MakeHuman's face and head shape targets (nose, mouth, chin, cheek, eyes, eyebrows, forehead, head, ears, neck), from the same repository at commit a8bc2d5, also CC0. `tools/face_fit.py` sets them so the head matches Marie's face photos.
