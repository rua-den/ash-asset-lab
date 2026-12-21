# Ember & Rime — Blackened Steel

![Blender A/B and Kane R4 pose](ASH-Ember-and-Rime-Blackened-Steel-Review.jpg)

Owner-approved color direction (2026-12-21): blue-black steel, muted brass and a wine wrap. Ember's red and Rime's icy teal are limited to a few seams and the pommel gems. This is a material update to the R1 fantasy game prop meshes.

- [Approved color Goal](../../../docs/art/weapons/goals/ember-and-rime/ASH-Ember-and-Rime-Blackened-Steel-Goal.png)
- [Original shape reference in ASH REQUIEM](https://github.com/rua-den/ash-requiem/blob/c1df0fb1a75869c0fc0dae0e934319ccf6eacf1f/docs/wiki/refer/song%20kiem.jpg)
- [Editable props (.blend)](../../../input/weapons/ember-rime-blackened-steel/ASH-Ember-and-Rime-Blackened-Steel.blend)
- [Game export (.glb)](../../../input/weapons/ember-rime-blackened-steel/ASH-Ember-and-Rime-Blackened-Steel.glb)

The GLB contains the two props and their separate grip roots, not a character or animation library. Both edges still face outward in the unchanged Kane R4 V4 preview pose. The image shows actual Blender renders without VFX; both palette samples use the same lights and camera.

[Godot 4.8 headless import](godot-import.txt) passed: 98 meshes, 20,352 triangles, both roots present, no emissive surfaces. Blender checks found no change to [prop geometry](qa-props.json) or the [Kane fit/pose](qa-kane.json). Game integration, attack-motion clipping and live performance were not tested.
