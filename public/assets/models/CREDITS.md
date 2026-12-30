# 3D model credits

## grom-orc.glb

- Look: Grom as an armored green orc, from the concept sketch Adrian committed on Dec 18 2026
  (commit 95774db1, "Hero Grom Proposed Avatar Design").
- Body: new low-poly meshes (helmet with eye slits, ears, pauldrons, chest plate, gauntlets, belt,
  tabard, leg armor, boots) made in Blender by `tools/grom-model/build_grom.py`.
- Skeleton, the six animations and the 2-handed axe are kept from "Barbarian" in
  KayKit : Adventurers Character Pack 1.0 by Kay Lousberg (https://www.kaylousberg.com),
  Creative Commons Zero (CC0 1.0), https://creativecommons.org/publicdomain/zero/1.0/.
  Credit isn't required, but we give it gladly.
- Animations in the file: 2H_Melee_Idle, 2H_Melee_Attack_Chop, Hit_A, Block, Death_A, Cheer.

To rebuild: install Blender's Python module (`pip install bpy`), then run
`python -I tools/grom-model/build_grom.py <KayKit Barbarian .glb> public/assets/models/grom-orc.glb grom-orc.blend`.
The KayKit source file is the previous `grom-barbarian.glb` from git history (commit 0b850bfa).

To swap in a model of your own from Blender: export a rigged character as glTF Binary (.glb) with the
same animation names (or change the clip names in `src/three/GlbHero.tsx`), drop it in this folder,
and point `url` at it.
