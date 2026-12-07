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

## Mii Tennis roster

The game loads four separately skinned models from `players/`. Each uses the tennis skeleton and shares the action clips from `Tennis_Animations.glb` and `Hop_Groundstrokes.glb`. The editable Blender scenes and build script live in `blender/mii/players/`. Rebuild them with Blender 3.4 from the repository root:

```sh
blender -b -P blender/mii/players/build_players.py
```

You uses the head adapted locally from [Matt Mii Rig by animatezach](https://sketchfab.com/3d-models/matt-mii-rig-5582d0a7ec8e4b79810ac28e5bd610a4). The downloaded asset identifies its license as CC BY-NC-ND 4.0. Pip, Rook and Tess use separate skull and nose profiles, with eyes, brows, hairlines and lips drawn from landmarks in the Mike, Sarah and Elisa gameplay portraits. The build generates clean 1024 × 1024 colour atlases. Their materials use the same base and emissive mix as Matt, so the scene lights shade the sculpted head and nose as the player turns.
