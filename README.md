# Fish For Animals: Blender tools

Blender 5.x scripts that generate low-poly 3D models for a Roblox fishing game,
plus a few small helper tools. This repository does **not** contain the game
itself: no Luau source, no place files, no economy data and no textures.

> Status: the scripts are a snapshot of work in progress. They were written for
> one specific project layout and need adjusting before they run elsewhere.

## Contents

| Path | Purpose |
|---|---|
| `blender/*.py` | Scripts that build meshes with the `bpy` module (fish, boats, props, environment pieces) |
| `tools/icons.py` | Packs rendered icons into compressed text sheets |
| `tools/photo.py` | Renders preview images |
| `tools/proxy.py` | Writes proxy geometry for export |
| `docs/INSTALL.md` | How to run the scripts |

## Requirements

- Blender 5.x (run headless with `blender -b --python ...`)
- Python 3 for the helper tools

## License

MIT, proposed and not yet confirmed by the owner. See `LICENSE`.
