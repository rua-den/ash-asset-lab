# Kane · J3 continuation after the approved frame

Review candidate on a separate Lab branch; does not update production ASH mechanics.
Base Lab main: aace626; same scene bytes as approved 191b4ae.

Ember follows through on its whole arm only after frame 50 and rejoins the original by frame 54.5 at 30 fps. Rime, the original physical mounts, geometry, J1/J2/J4/J5, the camera, and all gameplay event times remain unchanged. All sampled frames outside 50.25–54.25 are unchanged, including the approved f50/f66 and start/end.

* Lab Godot 4.8 entry: 15/15; no motion flags/failures.
* 445 samples at 120 Hz: no overlap of Ember and Rime mesh pairs. Nine exact mesh intersection tests; 436 excluded by a conservative bound. No claim of exhaustive character/cloth intersections.
* Standalone live game prototype with the original sampling clock and unmodified sword-grip assertions: 4/4 moving J3 samples, edge lead .954 (required ≥3 and >.35). Fixed grip/tip and exact 220 action/phase/motor trace per sword test lane. This is not full game release CI or performance validation.
* 60 Hz Godot bake: 195 tracks, 223 samples, SHA-256 43b2900a05a6edc9bc606d880f3a8fb16cab0441f651c6680a5c7d3a8593ce4f.
