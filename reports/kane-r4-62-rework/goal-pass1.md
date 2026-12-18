# R4 Goal likeness, passes 1–2 (open)

Base: verified editable checkpoint on 36a7802543bf7e0f228825855e8c2e20da3568e4 (SHA-256 47a1eb22a8a18f08254ed309c28870103ee607fd529a98fdfa6561cd3833d91e). Blender 5.0.1.a3db93c5b259 via local stdio MCP, with .blend auto-execution off. No main/game changes or sign-off.

1. Registered 512 orthographic matte X/Y silhouette showed the previous profile extended 45–60 pixels farther back at several rows while the frontal part/natural lift was 15–23 pixels low. The first geometry pass sculpted the crown separately, reduced overhang, tapered original rings and preserved an outer hair shell against the actual head BVH. [Identical camera/light comparison](goal-pass1.jpg).
2. The second pass kept the real earmesh, exposed more of the existing eye aperture (no new iris or texture sprite), reshaped jaw/nose/lips, and used the native scalp cap to close the split between rear ribbons. 54/54 sampled rear rays remain hair, not skin. The two registered frontal/profiles average symmetric boundary distance 5.364→4.143 px and 10.461→6.183 px respectively. Rendered visible aperture (geometry-labelled pixels, not perceived eye size): 704→973 front; 238→322 side. See [metrics](goal-metrics.json), rows y=0–354 in two 512px Goal masks, not a global likeness percentage. Native 31 meshes, 65 bones, 45 animations, 5 facial morphs and helmet property unchanged.

At this push, the branch still plays its last verified F5 build. Current mesh colour, revised standing poses and new runtime build follow after their own checks.

Rebuild geometry from that exact editable .blend: run `hair_polish.py -- WORK GoalHair 1`, then `face_polish.py -- WORK GoalFace 1`, then `hair_detail.py -- WORK GoalHairDetail 1` with Blender 5.0.1 opened as `-b --disable-autoexec INPUT.blend --python-exit-code 1 -P <stage.py>`; each new stage lives in WORK/delivery and input is previous output. Referenced cameras are packed in the original checkpoint and left enabled.
