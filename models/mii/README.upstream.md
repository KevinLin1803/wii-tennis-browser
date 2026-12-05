# Wii Mii Body Assets for Tennis Clone

Authentic Wii Mii body models extracted from Nintendo assets (via BrawlCrate). These are the official low-poly Mii body meshes used in Wii Sports / Mii Channel.

## Contents

| File | Description |
|------|-------------|
| `maleBody.dae` / `maleBody.fbx` | Male Mii body (Collada + FBX) |
| `femaleBody.dae` / `femaleBody.fbx` | Female Mii body (Collada + FBX) |
| `env0.png` / `env1.png` | 32×32 environment/reflection maps (used by outer material) |
| `shadow.png` | 64×64 shadow texture |

## Materials

Each model contains three materials:
- **outer** — main body (uses env maps for the characteristic Mii look)
- **pants** — lower body
- **mt_shadow** — ground shadow (uses shadow.png)

Units are in centimeters, Y-up.

## Importing into Blender

1. File → Import → Collada (.dae) or FBX (.fbx)
2. Keep the texture files in the same folder as the model (or re-link them)
3. The models are already at the correct Mii scale

## Importing into Unity / Godot / Other Engines

Both DAE and FBX are supported by virtually every game engine. Drag the files in and assign the textures to the materials.

These bodies are the exact mesh topology and proportions used by official Wii Miis, so they will look and feel identical when combined with proper Mii head assets and the classic lighting/shader style.
