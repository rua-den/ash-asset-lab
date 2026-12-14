"""Overlapping linen strips fitted to the forearm cross-section with skin weights."""

import math

import kg_common as C


def build(rig, M):
    parts = []
    turns, samples = 6.35, 124
    for side in (-1, 1):
        suffix = "_r" if side < 0 else "_l"
        head, tail = rig.bone("lowerarm" + suffix)
        length = (tail - head).length
        axis = (tail - head).normalized()
        tangent = C.Vector((0, 1, 0))
        tangent = (tangent - tangent.dot(axis) * axis).normalized()
        bitangent = side * axis.cross(tangent)

        def point(t, angle, outer):
            center = head.lerp(tail, t)
            radial = tangent * math.cos(angle) + bitangent * math.sin(angle)
            hit, _ = rig.ray(center + radial * 0.104, -radial, 0.112)
            if hit is None:
                raise ValueError(f"Forearm wrap misses the arm at {t:.3f}, {angle:.2f}")
            return hit + radial * (0.012 + outer)

        liner = [[point(C.lerp(0.08, 0.936, j / 13), 2 * math.pi * i / 22, 0)
                  for i in range(22)] for j in range(14)]
        parts.append(C.loft(liner, closed=True, uv_scale=(1.9, 2.0), flip=side < 0))
        rows = []
        for k in range(samples):
            t = k / (samples - 1)
            angle = 2 * math.pi * turns * t + 0.6 * side
            along = C.lerp(0.081, 0.931, t) + 0.015 * math.sin(angle + 0.7 * side) * math.sin(math.pi * t)
            width = 0.034 + 0.0045 * math.sin(2 * math.pi * t * 3.5 + side)
            width *= 0.42 + 0.58 * C.smoothstep(0, 0.04, t) * C.smoothstep(1, 0.96, t)
            half = width / (2 * length)
            rows.append([point(along - half, angle, 0.001), point(along, angle, 0.0056),
                         point(along + half, angle, 0.0027)])
        parts.append(C.loft(rows, uv_scale=(0.55, 7.5), flip=side < 0))
        for t in (0.071, 0.934):
            border = [point(t, 2 * math.pi * i / 22, 0.001) for i in range(22)]
            cuff = C.tube(border, 0.0025, sides=5, closed=True)
            C.box_uv(cuff, 4.0)
            parts.append(cuff)
    ob = C.make_object("K_Wraps", C.merge(parts), M["ivory"])
    C.rig_object(ob, rig)
    C.transfer_weights(ob, rig)
    return ob
