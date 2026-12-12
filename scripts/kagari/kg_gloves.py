"""Fingerless gloves: thin leather shell over palm, back of hand and thumb base (fingers stay bare),
cut from the real hand surface. The forearm wrap overlaps the wrist end."""
import bmesh

import kg_common as C
import kg_outfit as O

GROUPS = {"hand_l", "hand_r", "thumb_01_l", "thumb_01_r"}


def build(rig, M):
    bm = O.body_shell(rig, GROUPS, 0.0042, absx=0.700, extra=lambda c: abs(c.x) > 0.612, smooth=2,
                      min_member=0.45, floor=0.05)
    ob = C.make_object("K_Gloves", bm, M["leather"])
    C.decimate(ob, 0.6)
    b2 = bmesh.new()
    b2.from_mesh(ob.data)
    C.box_uv(b2, 2.0)
    b2.to_mesh(ob.data)
    b2.free()
    C.rig_object(ob, rig)
    C.transfer_weights(ob, rig)
    return ob
