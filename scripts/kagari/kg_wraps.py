"""Bias-wrapped fitted linen with individually overlapping, tapered textile strips."""

import math

import kg_common as C


def build(rig, M):
    pieces = []
    for side in (-1, 1):
        head, tail = rig.bone("lowerarm_r" if side < 0 else "lowerarm_l")
        axis = (tail - head).normalized()
        y = C.Vector((0, 1, 0))
        y = (y - axis * axis.dot(y)).normalized()
        z = side * axis.cross(y)

        def point(s, a, loft):
            direction = y * math.cos(a) + z * math.sin(a)
            center = head.lerp(tail, s)
            hit, _ = rig.ray(center + direction * .107, -direction, .116)
            if hit is None:
                raise ValueError(f"Wrap misses the forearm at t={s:.3f} on side {side}")
            return hit + direction * (.0128 + loft)

        liner = [[point(C.lerp(.085,.928,j/11), 2*math.pi*i/24,0) for i in range(24)]
                 for j in range(12)]
        pieces.append(C.loft(liner,closed=True,uv_scale=(1.7,1.2),flip=side < 0))
        for index, center in enumerate((.142,.261,.378,.498,.612,.72,.839)):
            start = .7 * index + .3 * side
            bias = .025 + .011 * math.sin(index * 1.8)
            grid = []
            for i in range(30):
                t = i / 29
                angle = start + 2 * math.pi * 1.065 * t
                along = center + C.lerp(-bias,bias,t) + .015 * math.sin(angle + index*.7)
                width = .076 + .012 * math.sin(index*2.3) + .004 * math.sin(angle*4.1 + index)
                taper = .55 + .45 * C.smoothstep(0,.10,t) * C.smoothstep(1,.91,t)
                width *= taper
                edge_wave = .002 * math.sin(10*angle + index)
                grid.append([point(along-width+edge_wave,angle,.0043),
                             point(along-width*.80,angle,.0058),
                             point(along+width*.71,angle,.0014),
                             point(along+width-edge_wave,angle,.0004)])
            strip = C.loft(grid,uv_scale=(.47,3.2),flip=side < 0)
            for layer, face in enumerate(strip.faces):
                if layer % 3 == 0:
                    face.material_index = 1
            pieces.append(strip)
    ob = C.make_object("K_Wraps", C.merge(pieces), M["ivory"])
    ob.data.materials.append(M["linen_edge"])
    C.rig_object(ob, rig)
    C.transfer_weights(ob, rig)
    return ob
