# Wii Mii bodies

Source Wii Mii Channel body meshes (BrawlCrate extracts, from
`~/Downloads/Wii - Mii Channel - Mii - Body.zip`): `maleBody` /
`femaleBody` in FBX (used - it carries the armature + skin weights) and
DAE, plus the `env0`/`env1`/`shadow` textures. See `README.upstream.md`.
These are Nintendo assets, kept here at Kevin's request for this local
game (2026-12-04).

The game loads `maleBody.glb` / `femaleBody.glb`, generated from the FBX
by `blender/mii/build_mii.py` (`blender -b -P blender/mii/build_mii.py`).
The GLBs are rigid part splits (torso, neck, shorts/skirt, arms, legs),
metres, Y-up, T-pose; colours are applied by the game per player, so the
Blender materials in the GLBs are only for previews.

## Animated tennis character

`Tennis_Animations.glb` is the skinned character loaded by the game. It
includes Idle, RunForward, LateralRecovery, Forehand, Backhand and Serve.
Each player has its own skeleton and animation mixer. The game mirrors the
character for left-handed play and drives court position independently of
the animation. Swing contact is aligned to the game’s ball-hit event.

`Mii_Tennis.glb` and `tennisBody.glb` are the earlier pose study and baked
model kept alongside the current export.
