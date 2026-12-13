"""Small, deterministic face polish pass for the Quaternius head.

The source head stays in place: this edits only vertex coordinates on the existing
body mesh, so vertex groups, indices, and the 65 bone skin remain unchanged.
"""
def _smooth(a, b, x):
    if b <= a:
        return 0.0
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3.0 - 2.0 * t)


def apply(body, scar=False):
    """Soften the existing head in local space and return edited vertex count.

    Coordinates match the imported Quaternius female (Z-up, face toward -Y). The
    ranges intentionally fade into the neck so the operation does not introduce a
    hard seam or create a second head mesh.
    """
    changed = 0
    for v in body.data.vertices:
        p = v.co
        z, x, y = p.z, p.x, p.y
        head = _smooth(1.445, 1.505, z)
        if head <= 0.0:
            continue
        q = p.copy()

        # A softer adult jaw: very small centreward pull under the cheekbones.
        jaw = head * (1.0 - _smooth(1.565, 1.625, z))
        jaw *= max(0.0, 1.0 - abs(y + 0.015) / 0.19)
        q.x *= 1.0 - 0.075 * jaw

        # Lower and thinner brow ridge, with a mild outer-corner tilt.
        brow = _smooth(1.625, 1.655, z) * (1.0 - _smooth(1.682, 1.705, z))
        brow *= _smooth(-0.145, -0.035, -y)
        q.y += 0.006 * brow
        q.z += (0.0025 if x < 0.0 else -0.0025) * brow

        # Open the eye area without touching the separate eye mesh.
        eye = _smooth(1.585, 1.615, z) * (1.0 - _smooth(1.675, 1.705, z))
        eye *= _smooth(-0.15, -0.035, -y)
        q.x *= 1.0 + 0.018 * eye
        q.y -= 0.003 * eye

        # Straighten the upper bridge while leaving the nose tip alone.
        bridge = _smooth(1.595, 1.635, z) * (1.0 - _smooth(1.665, 1.69, z))
        bridge *= _smooth(-0.15, -0.075, -y)
        bridge *= max(0.0, 1.0 - abs(x) / 0.075)
        q.y += 0.004 * bridge

        if (q - p).length_squared > 1e-12:
            v.co = q
            changed += 1
    body.data.update()
    body["kagari_face_polish"] = "adult_soft_jaw_brow_eye_nose_v1"
    body["kagari_face_scar_enabled"] = bool(scar)
    return changed

