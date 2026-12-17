# Rebuild the editable from the exact R4

The actual run used official Blender 5.0.1 build `a3db93c5b259`, CPU Cycles, on Linux via a local private stdio MCP. The service negotiated MCP `2025-11-25`, listed its one fixed stage tool and called it against real Blender processes. No user's Windows Blender session or OS GUI screenshot is implied. Every input .blend was opened with auto-execution disabled. The Python sculpt files are ordinary bpy scripts; the local MCP is optional.

1. Obtain the editable R4 matching SHA-256 `e202b3b161f0875e79e0f232455c8e96c3f03ebad4322e86d0ed4ecffe80f4e4`. The GLB alone cannot recover the editable sources.
2. With Python, numpy, scipy and Pillow already installed, run `python scripts/kane_r4_rework/prepare_refs.py WORK REPO [--inferred-zip ARTIST-STUDIES.zip]`. It copies the six existing owner originals and reconstructs the rear crop/pigment and protected skin-only / hair-only donors. Omitting the private four-view ZIP still rebuilds all of the game mesh; its four optional cameras do not participate in the sculpt or atlas.
3. Run each stage from this checkout using `blender -b --disable-autoexec INPUT.blend --python-exit-code 1 --python SCRIPT.py -- /absolute/WORK`. Stage order (each .blend in WORK/delivery):
   - `sculpt_face.py` on exact input → Face
   - `sculpt_hair.py` on Face → Hair
   - `sculpt_body.py` on Hair → Body
   - `register.py` on Body → Registered
   - `polish.py` on Registered → Aligned
   - `sculpt_nape.py` on Aligned → Nape
   - `refine_temples.py` on Nape → Temples
   - `handoff.py` on Temples → Kane-R4-62-Rework.blend.
   `pose_asset.py` on Aligned builds a **separate** one-pose library; it does not alter the game clips.
4. Optional local MCP using Python MCP SDK: set `KANE_INPUT`, `KANE_WORK_DIR`, `BLENDER` and use `studio_mcp.py` as a local stdio server. This runs fixed stages only; it does not listen on a network interface.
5. With the same Blender command, run `check_stage.py -- WORK baseline` against R4 and `check_stage.py -- WORK Final` against the candidate. For runtime export run `bake_deltas.py -- WORK baseline` against R4 and `bake_deltas.py -- WORK rework` against the candidate. Call `python runtime.py WORK /absolute/original/Kane-R4.glb GODOT_DIR/KaneR4` with numpy, scipy, Pillow and a C compiler (`cc`; tested Linux). The compiler is only for reproducing the two 2K atlas bakes, not needed to open an existing Godot project. Source SHA and bounds checks reject an incompatible R4. Blender file hashes describe this delivered binary, not a promise that resaving a .blend produces byte-identical bytes. See the [Godot smoke](GODOT.md).
