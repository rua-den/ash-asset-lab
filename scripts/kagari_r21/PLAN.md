# R21 trial • Rebuild neutral closed mouth on an isolated branch

Source of truth: exact R19 Glb SHA
`8c9cd725af1ac41b6edcef10c45b368713710253c8e9d05358fe93e7a924921e`.
Approved main B is not the editing or shipping lane. The owner’s
full-body Goal V1.2 remains the reference; a facial-only pass cannot
claim improvement to clothing, hair/cape, or motion poses.

## Gates

1. Read-only topology gate: locate a single physically welded outward
   loop enclosing all of the folded cavity and distorted lip. Confirm
   that all five old chart boundaries and head/neck skinning are
   continuous. Source patch #3: 60 external edges and 1,288 triangles,
   including all 432 cavity triangles and four inherited unshared
   edges. An external loop outside the facial region is illegal.
2. Design gate: construct a physically closed neutral upper and lower
   lip surface in live Blender MCP using the fixed ring. Keep the
   actual seam shallow and closed, not a texture over an opening.
   Temporarily export a duplicate, identically shaded material as a
   marker for the replaced faces. This does not add a material slot
   to the final runtime.
3. Before acceptance: inspect the same lights, camera, crop and actual
   materials at front, left and right ¾, near profile and from below.
   Use exact full-body render if comparing anything outside the local
   face patch. Need visible reduction in broken closure without a new
   low-angle artifact, synthetic blur or lost expression. Goal art
   perspective is illustrative, not a 3D ground truth.
4. Runtime capacity: prove the shipped model had no jaw or face
   morph animation to lose. Retain the exact 65 joints, 53 clips, 13
   unrelated morphs, existing body geometry, skinning and textures.
   Exact external face attributes and material are retained in the
   runtime. Document any scoped UV/appearance change, especially
   sharing portrait texture with hands.
5. Regression: exact packed reimport through MCP; compare neutral
   rest and 658 poses. Reject new patch↔patched/retained faces unless
   documented coincident adjacency; quantify any changed hits against
   external hair, hood, collar, eyes, wraps or gloves and check
   matched frames for inherited wrap cross. Confirm positive signed
   projected area, closed edge ring, 5 UV and 3 color streams.
6. Integration only on verified outcome: independent art and
   untouched baseline review, isolated cold Linux/X11 Godot
   4.7.2-stable import and original Full HD viewer/control checks,
   type-valid repo overlay rebuild with exact GLB hash and no CMD.
   Report Linux truth separately from physical Windows/FPS. Do not
   publish a perceptually worse or numerically unsafe trial.
