"""Orthographic presentation pose with relaxed hands and measured foot spacing."""
import math

import bpy
from mathutils import Matrix, Quaternion, Vector

import kg_anim as A


def set_pose(arm, clip, stance=0.133):
    start, _ = A.clip_range(arm, clip)
    A.pose(arm, clip, start)
    bones = arm.pose.bones
    locals_ = {b.name: b.matrix_basis.copy() for b in bones}
    A.pose(arm, None, start)
    for bone in bones:
        basis = locals_[bone.name]
        if bone.name.startswith(("thumb_", "index_", "middle_", "ring_", "pinky_")):
            location, rotation, scale = basis.decompose()
            basis = Matrix.LocRotScale(location, Quaternion().slerp(rotation, 0.27), scale)
        bone.matrix_basis = basis
    bpy.context.view_layer.update()
    for side, sign in (("l", 1), ("r", -1)):
        thigh, calf, foot = (bones[f"{part}_{side}"] for part in ("thigh", "calf", "foot"))
        matrices = [b.matrix.copy() for b in (thigh, calf, foot)]
        hip, knee, ankle = [m.translation.copy() for m in matrices]
        upper, lower = (knee - hip).length, (ankle - knee).length
        target = Vector((sign * stance, ankle.y * 0.40, ankle.z))
        ray = target - hip
        distance = min(ray.length, (upper + lower) * 0.998)
        line = ray.normalized()
        forward = Vector((0.075 * sign, -1, 0))
        bend = forward - line * forward.dot(line)
        knee_along = (upper * upper + distance * distance - lower * lower) / (2 * distance)
        new_knee = hip + line * knee_along + bend.normalized() * max(0, upper * upper - knee_along ** 2) ** 0.5
        new_ankle = hip + line * distance
        for bone, original, old_axis, new_axis, head in (
            (thigh, matrices[0], knee - hip, new_knee - hip, hip),
            (calf, matrices[1], ankle - knee, new_ankle - new_knee, new_knee),
        ):
            orient = old_axis.rotation_difference(new_axis).to_matrix().to_4x4() @ original
            orient.translation = head
            bone.matrix = orient
            bpy.context.view_layer.update()
        ball_delta = bones[f"ball_{side}"].bone.head_local - foot.bone.head_local
        direction = matrices[2].to_3x3() @ foot.bone.matrix_local.to_3x3().inverted() @ ball_delta
        angle = math.atan2(forward.y, forward.x) - math.atan2(direction.y, direction.x)
        foot_matrix = Matrix.Rotation(angle, 4, "Z") @ matrices[2]
        foot_matrix.translation = new_ankle
        foot.matrix = foot_matrix
        bpy.context.view_layer.update()
