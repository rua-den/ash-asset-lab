"""Localized rest-mesh fitting for the Kagari outfit and its skin underneath."""

import math

import kg_common as C


def refine(objects):
    """Keep the fitted layers aligned while leaving the rig in its original rest pose."""
    for ob in objects:
        for vertex in ob.data.vertices:
            p = vertex.co
            x, y, z = p
            side = math.copysign(1, x)
            shoulder = (C.smoothstep(1.28, 1.41, z) * C.smoothstep(1.53, 1.43, z)
                        * C.smoothstep(0.09, 0.18, abs(x)) * C.smoothstep(0.43, 0.23, abs(x)))
            waist = C.smoothstep(1.05, 1.16, z) * C.smoothstep(1.30, 1.19, z)
            hip = C.smoothstep(0.66, 0.91, z) * C.smoothstep(1.17, 1.02, z)
            p.x *= 1 - 0.055 * shoulder - 0.042 * waist - 0.06 * hip
            p.z -= 0.008 * shoulder
            if ob.name in {"Superhero_Female", "_ProxyBody", "Eyes", "Eyebrows", "K_Hair", "K_Hood"}:
                skull = C.smoothstep(1.49, 1.60, z)
                p.x *= 1 - 0.031 * skull
                neck = C.smoothstep(1.44, 1.49, z) * C.smoothstep(1.56, 1.51, z)
                p.y -= (p.y - 0.03) * 0.06 * neck * C.smoothstep(0.12, 0.065, abs(x))
            if ob.name in {"Superhero_Female", "_ProxyBody", "K_Outfit", "K_Boots",
                           "K_TrouserDetail", "K_LeatherRig", "K_Hardware"}:
                calf = C.smoothstep(0.06, 0.18, z) * C.smoothstep(0.59, 0.39, z)
                thigh = C.smoothstep(0.52, 0.69, z) * C.smoothstep(0.94, 0.79, z)
                p.x -= (p.x - side * 0.1114) * (0.055 * calf + 0.035 * thigh)
            if abs(x) > 0.637:
                hand = C.smoothstep(0.637, 0.694, abs(x))
                p.x -= side * (abs(x) - 0.637) * 0.035 * hand
                p.y -= (y - 0.052) * 0.085 * hand
                p.z -= (z - 1.418) * 0.085 * hand
        ob.data.update()
