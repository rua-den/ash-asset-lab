# Kagari face E: repaint facial patch of Kagari_DF_FacialAlbedo toward Goal V1.2.
# Pixel coords below are in the 2048 atlas, y down. Character right = image left.
import bpy, numpy as np

T = dict(warm=(0.96, 0.87, 0.80), blush_keep=0.25, lip_col=(0.60, 0.34, 0.32), lip_mix=0.75,
         shade=False, contour=0.82, socket=0.86, freckles=70, freckle_dark=0.94, scalp=0.85, scar=True, seed=7)
T.update(bpy.app.driver_namespace.get("kg_tex_params", {}))

def gauss(H, W, cx, cy, rx, ry):
    y, x = np.mgrid[0:H, 0:W]
    return np.exp(-(((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2))

def apply():
    ns = bpy.app.driver_namespace
    img = bpy.data.images["Kagari_DF_FacialAlbedo"]
    W, H = img.size
    if "kg_tex_orig" not in ns:
        ns["kg_tex_orig"] = np.array(img.pixels[:], dtype=np.float32)
    px = ns["kg_tex_orig"].copy().reshape(H, W, 4)[::-1]  # flip to y-down
    rgb = px[..., :3]
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    skin = ((r > g) & (g > b) & (r - b > 0.06)).astype(np.float32)

    # work on the face patch window only for local effects
    y0, y1, x0, x1 = 100, 720, 0, 760
    F = rgb[y0:y1, x0:x1]
    h, w = F.shape[:2]
    G = lambda cx, cy, rx, ry: gauss(h, w, cx - x0, cy - y0, rx, ry)[..., None]

    # 1) remove doll blush: pull (r-g) excess toward a neutral baseline
    pink = np.clip((F[..., 0] - F[..., 1]) - 0.10, 0, None)[..., None]
    lipzone = G(376, 508, 70, 28)
    blushzone = np.clip(G(230, 430, 120, 70) + G(522, 430, 120, 70), 0, 1) * (1 - lipzone)
    F[..., 1:2] += pink * 0.55 * (1 - T["blush_keep"]) * blushzone
    F[..., 2:3] += pink * 0.45 * (1 - T["blush_keep"]) * blushzone

    # 2) lips: muted rose-brown
    lipmask = np.clip(pink * 6, 0, 1) * lipzone
    F[:] = F * (1 - lipmask * T["lip_mix"]) + np.array(T["lip_col"]) * lipmask * T["lip_mix"]

    # 3) contour + eye sockets + nose sides + jaw (multiplicative shade)
    shade = np.zeros((h, w, 1), np.float32)
    if not T['shade']:
        pass
    for cx in (205, 547):
        shade += G(cx, 495, 55, 38) * (1 - T["contour"])
    for cx in (279, 474):
        shade += G(cx, 335, 62, 26) * (1 - T["socket"])
        shade += G(cx + (-1 if cx < 376 else 1) * 40, 360, 30, 22) * 0.10
    for cx in (343, 409):
        shade += G(cx, 425, 14, 40) * 0.10
    shade += G(376, 640, 260, 40) * 0.12
    if T['shade']:
        F[:] = F * (1 - np.clip(shade, 0, 0.35))

    # 4) freckles over nose bridge and upper cheeks
    rng = np.random.default_rng(T["seed"])
    n = T["freckles"]
    cx = rng.normal(376, 105, n); cy = rng.normal(420, 28, n)
    keep = np.abs(cx - 376) > 18  # sparse on the nose ridge itself
    yy, xx = np.mgrid[0:h, 0:w]
    fr = np.zeros((h, w), np.float32)
    for x_, y_, k in zip(cx, cy, keep):
        if not k and rng.random() < 0.6: continue
        rad = rng.uniform(0.9, 1.8)
        xi, yi = int(x_ - x0), int(y_ - y0)
        sl = (slice(max(0, yi - 5), yi + 6), slice(max(0, xi - 5), xi + 6))
        fr[sl] = np.maximum(fr[sl], np.exp(-((xx[sl] - (x_ - x0)) ** 2 + (yy[sl] - (y_ - y0)) ** 2) / (rad ** 2)) * rng.uniform(0.5, 1.0))
    fr = fr[..., None]
    F[:] = F * (1 - fr * (1 - T["freckle_dark"])) * (1 - fr * 0.0) + fr * np.array([0.04, 0.0, -0.02]) * 0.0

    # 5) scar on character's right cheek: two curved diagonal slashes "/"
    if T["scar"]:
        sc = np.zeros((h, w), np.float32); halo = np.zeros((h, w), np.float32)
        # Goal V1.2: one long "(" arc from under the eye (outer half) down to nose-tip level,
        # plus a faint short companion. Points measured on the reference, mapped eye->nose into UV.
        from math import comb
        def bez(P, t):
            n = len(P) - 1
            return sum(comb(n, k) * (1 - t) ** (n - k) * t ** k * np.array(P[k], float) for k in range(n + 1))
        strokes = (([(268, 404), (246, 419), (229, 447), (224, 488)], 2.6, 1.0),
                   ([(279, 410), (270, 416)], 1.0, 0.25))
        for pts, wmax, alpha in strokes:
            for t in np.linspace(0, 1, 160):
                X, Y = bez(pts, t) - np.array([x0, y0])
                Wd = wmax * np.sin(np.pi * min(1.0, t * 1.04)) ** 0.7 + 0.4
                xi, yi = int(X), int(Y)
                sl = (slice(max(0, yi - 9), yi + 10), slice(max(0, xi - 9), xi + 10))
                d2 = (xx[sl] - X) ** 2 + (yy[sl] - Y) ** 2
                sc[sl] = np.maximum(sc[sl], alpha * np.exp(-d2 / (Wd ** 2)))
                halo[sl] = np.maximum(halo[sl], alpha * np.exp(-d2 / ((Wd * 3.0) ** 2)))
        sc = sc[..., None]; halo = halo[..., None]
        F[:] = F * (1 - halo * 0.22 * np.array([0.2, 0.9, 0.9]))
        F[:] = F * (1 - sc * 0.85) + sc * 0.85 * np.array([0.52, 0.20, 0.19])

    rgb[y0:y1, x0:x1] = F
    # 7) scalp under the bangs painted hair-dark so gaps between locks read as hair
    yy2, xx2 = np.mgrid[0:H, 0:W]
    yt = 262 - ((xx2 - 376) / 300.0) ** 2 * 60
    m = np.clip((yt - yy2) / 30.0, 0, 1) * (xx2 < 760) * (yy2 < 400)
    m = (m * T["scalp"])[..., None]
    rgb[:] = rgb * (1 - m) + np.array([0.09, 0.075, 0.075]) * m
    # 6) global warm/tan on skin pixels
    rgb[:] = rgb * (1 - skin[..., None]) + rgb * np.array(T["warm"]) * skin[..., None]
    px[..., :3] = np.clip(rgb, 0, 1)
    img.pixels.foreach_set(px[::-1].ravel())
    img.update()
    return {"size": [W, H]}

def reset():
    ns = bpy.app.driver_namespace
    img = bpy.data.images["Kagari_DF_FacialAlbedo"]
    img.pixels.foreach_set(ns["kg_tex_orig"]); img.update()


def apply_eye(ref_path, src_xy=(473.6, 368.0), src_r=15.0, dst_xy=(126.6, 127.7), dst_r=27.0, lid_cut=0.14, gain=1.3, amber=(1.0, 1.06, 0.92)):
    """Replace the iris disc of Kagari_DF_BrownEye with the Goal V1.2 iris.
    The top of the reference iris is under the lid/lashes, so that band is filled
    by mirroring the lower iris across the horizontal axis (soft blend, no seam)."""
    ns = bpy.app.driver_namespace
    img = bpy.data.images["Kagari_DF_BrownEye"]
    W, H = img.size
    if "kg_eye_orig" not in ns:
        ns["kg_eye_orig"] = np.array(img.pixels[:], dtype=np.float32)
    px = ns["kg_eye_orig"].copy().reshape(H, W, 4)[::-1]
    ri = bpy.data.images.load(ref_path, check_existing=True)
    rw, rh = ri.size
    ref = np.array(ri.pixels[:], dtype=np.float32).reshape(rh, rw, 4)[::-1, :, :3]
    yy, xx = np.mgrid[0:H, 0:W]
    dx, dy = (xx - dst_xy[0]) / dst_r, (yy - dst_xy[1]) / dst_r
    rho = np.hypot(dx, dy)

    def sample(sy):
        sxp, syp = src_xy[0] + dx * src_r, src_xy[1] + sy * src_r
        x0 = np.clip(np.floor(sxp).astype(int), 0, rw - 2); y0 = np.clip(np.floor(syp).astype(int), 0, rh - 2)
        fx, fy = (sxp - x0)[..., None], (syp - y0)[..., None]
        return (ref[y0, x0] * (1 - fx) * (1 - fy) + ref[y0, x0 + 1] * fx * (1 - fy)
                + ref[y0 + 1, x0] * (1 - fx) * fy + ref[y0 + 1, x0 + 1] * fx * fy)

    direct, mirror = sample(dy), sample(np.abs(dy))
    mb = np.clip((-dy - (lid_cut - 0.14)) / 0.14, 0, 1)[..., None]
    samp = direct * (1 - mb) + mirror * mb
    pupil = np.clip((0.40 - rho) / 0.08, 0, 1)[..., None]
    samp = np.clip(samp * (gain * (1 - pupil) + pupil) * (np.array(amber) * (1 - pupil) + pupil), 0, 1)
    # small crisp catchlight (upper right of the pupil, as in the reference)
    cl = np.exp(-(((dx - 0.16) / 0.10) ** 2 + ((dy + 0.24) / 0.08) ** 2))[..., None]
    samp = samp * (1 - cl) + np.array([0.97, 0.96, 0.94]) * cl
    a = np.clip((1.0 - rho) / 0.08, 0, 1)[..., None]          # soft limbus edge
    ring = np.exp(-((rho - 0.97) / 0.05) ** 2)[..., None] * 0.35
    rgb = px[..., :3]
    rgb[:] = rgb * (1 - a) + samp * a
    rgb[:] = rgb * (1 - ring)                                  # darker limbal ring
    img.pixels.foreach_set(px[::-1].ravel()); img.update()
    return {"eye_size": [W, H]}

def reset_eye():
    ns = bpy.app.driver_namespace
    img = bpy.data.images["Kagari_DF_BrownEye"]
    img.pixels.foreach_set(ns["kg_eye_orig"]); img.update()
