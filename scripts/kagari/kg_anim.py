"""UAL animation helpers: attach the 45 clips to the Female armature (bone-name retarget, as ASH does
at runtime) as muted NLA tracks, and pose the rig on a chosen clip/frame."""
import re

import bpy

import labcommon as L


def clip_name(name):
    """Blender 4.3 appends the imported armature name to each glTF action."""
    return re.sub(r"_Armature(?:\.\d+)?$", "", name)


def attach_ual_actions(arm, ual_path):
    before_o, before_a = set(bpy.data.objects), set(bpy.data.actions)
    L.import_gltf(ual_path)
    new_objs = [o for o in bpy.data.objects if o not in before_o]
    acts = [x for x in bpy.data.actions if x not in before_a]
    arm.animation_data_create()
    for act in sorted(acts, key=lambda x: x.name):
        act.use_fake_user = True
        tr = arm.animation_data.nla_tracks.new()
        tr.name = clip_name(act.name)
        st = tr.strips.new(tr.name, 1, act)
        if hasattr(st, "action_slot") and act.slots:
            st.action_slot = act.slots[0]
        tr.mute = True
    for o in new_objs:
        bpy.data.objects.remove(o, do_unlink=True)
    return [clip_name(a.name) for a in sorted(acts, key=lambda a: a.name)]


def clip_range(arm, name):
    for tr in arm.animation_data.nla_tracks:
        if clip_name(tr.name) == name:
            st = tr.strips[0]
            return int(st.frame_start), int(st.frame_end)
    raise KeyError(name)


def pose(arm, clip, frame):
    """Evaluate the rig on `clip` at absolute scene `frame`; clip=None -> rest pose."""
    for tr in arm.animation_data.nla_tracks:
        tr.mute = clip_name(tr.name) != clip
    bpy.context.scene.frame_set(frame)
    bpy.context.view_layer.update()


def unmute_all(arm):
    for tr in arm.animation_data.nla_tracks:
        tr.mute = False
