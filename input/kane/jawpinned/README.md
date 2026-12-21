# Kane R4 · JawPinned — ASH REQUIEM baseline

This is the exact asset snapshot from [ASH REQUIEM main at c1df0fb](https://github.com/rua-den/ash-requiem/tree/c1df0fb1a75869c0fc0dae0e934319ccf6eacf1f/game/characters/models/kane_r4), derived from the [original Lab JawPinned handoff at 55cb4f7](https://github.com/rua-den/ash-asset-lab/blob/55cb4f7ca7a9aad57a692eb9c88379f3f6b5a629/reports/kane-r4-62-rework/jaw-pinned-review.md). The legacy filename `ash_side_graphite.gltf` is retained; the asset is **JawPinned**, not Ash Side Graphite.

- [Model files, lip material and authored helmet](snapshot/game/characters/models/kane_r4/) are byte-identical to the game source.
- The game uses its [model adapter](https://github.com/rua-den/ash-requiem/blob/c1df0fb1a75869c0fc0dae0e934319ccf6eacf1f/game/characters/models/kane_r4_graphite.gd) to attach the helmet to the body rig and apply the lip pass. JawPinned is an optional skin and wears the helmet in gameplay and Character Select. This snapshot does not fork the game controller.
- [Original ASH work and third-party attribution](snapshot/game/characters/models/kane_r4/PROVENANCE.md); [CC0 notice](snapshot/game/characters/models/third_party/quaternius_superhero/LICENSE.txt). No experimental Kane branch, concept art or generated output was imported.

## Verify

From this directory:

```sh
godot --headless --path snapshot --editor --import
godot --headless --path snapshot --script smoke.gd
```

Verified on Godot 4.8 stable (6b1d9928d): clean import, 65 bones, 45 animation clips, 5 facial morphs, matching helmet/body skin binds, overlay resources load. Compared all 17 source blob IDs with the game checkout. This is a headless import test, not a graphical, performance or gameplay review. The exact game source also passed [CI #119](https://github.com/rua-den/ash-requiem/actions/runs/50755759199).
