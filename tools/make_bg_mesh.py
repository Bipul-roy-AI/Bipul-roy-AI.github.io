"""Background: a flexible-mesh (MIKE 21 FM-style) model domain of a synthetic delta.

Layers: low-relief land, stepped flood-depth bands around the main rivers, braided distributaries
widening into estuaries, a tidal creek network on the coast, offshore bathymetry, and an unstructured
triangular mesh refined along every channel. Output: <dir>/bg.jpg (2560 x 1600)."""
import sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
from scipy.spatial import Delaunay
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection

out_dir = sys.argv[1]
W, H = 2560, 1600
rng = np.random.default_rng(23)


def smooth_noise(scale, octaves=4):
    z = np.zeros((H, W))
    for o in range(octaves):
        n = max(2, int(W / scale * 2 ** o))
        g = rng.standard_normal((max(2, n * H // W) + 1, n + 1))
        z += ndimage.zoom(g, (H / g.shape[0], W / g.shape[1]), order=3)[:H, :W] / 2 ** o
    return z / 1.9


# ---------------------------------------------------------------- coastline
xs = np.arange(W)
coast_y = (0.80 * H + 0.025 * H * np.sin(xs / W * 2 * np.pi * 1.3 + 0.7)
           + 0.012 * H * np.sin(xs / W * 2 * np.pi * 5.1) + 6 * rng.standard_normal(W).cumsum() / np.sqrt(W) * 3)
coast_y = ndimage.gaussian_filter1d(coast_y, 25)
yy, xx = np.mgrid[0:H, 0:W]
sea = yy > coast_y[None, :]


# ---------------------------------------------------------------- channels
def walk(p0, p1, step=4.0, wiggle=0.55, smooth=60, w0=20.0, w1=12.0, flare=True, max_n=4000):
    """Smoothed random heading walk from p0 toward p1: natural meanders that always arrive."""
    noise = ndimage.gaussian_filter1d(rng.standard_normal(max_n), smooth) * np.sqrt(smooth) * wiggle
    p = np.array(p0, float); tgt = np.array(p1, float); out = [p.copy()]
    total = np.linalg.norm(tgt - p)
    for i in range(max_n):
        to = tgt - p; dist = np.linalg.norm(to)
        if dist < step * 2: break
        k = min(1.0, dist / (0.25 * total + 1e-9))        # straighten near the end
        ang = np.arctan2(to[1], to[0]) + np.clip(noise[i], -0.9, 0.9) * k
        p = p + step * np.array([np.cos(ang), np.sin(ang)]); out.append(p.copy())
        if flare and p[1] > coast_y[int(np.clip(p[0], 0, W - 1))] + 0.03 * H:
            break                                          # reached open sea
    else:
        out.append(tgt)
    if not flare or np.linalg.norm(out[-1] - tgt) < step * 2:
        out.append(tgt) if np.linalg.norm(out[-1] - tgt) > 0 else None
    pts = np.array(out)
    t = np.linspace(0, 1, len(pts)); w = w0 + (w1 - w0) * t
    if flare:
        cy = coast_y[np.clip(pts[:, 0].astype(int), 0, W - 1)]
        near = np.clip((pts[:, 1] - (cy - 0.07 * H)) / (0.07 * H), 0, 1)
        w = w * (1 + 1.4 * near ** 2)
    return pts, w


def to_coast(x, extra=0.015):
    return (x, coast_y[int(np.clip(x, 0, W - 1))] + extra * H)


channels = []   # (points, widths, rank)
conf = (0.43 * W, 0.40 * H)
split1 = (0.50 * W, 0.57 * H)
channels.append((*walk((0.30 * W, -30), conf, wiggle=1.25, smooth=45, w0=20, w1=24), 0))      # northern trunk
channels.append((*walk((-30, 0.20 * H), conf, wiggle=1.15, smooth=50, w0=18, w1=22), 0))      # western trunk
channels.append((*walk(conf, split1, wiggle=0.9, smooth=40, w0=28, w1=26), 0))
for x_end, w0, w1, rank in [(0.26 * W, 11, 12, 1), (0.40 * W, 14, 15, 1), (0.55 * W, 19, 18, 0), (0.70 * W, 11, 12, 1)]:
    channels.append((*walk(split1, to_coast(x_end, 0.03), wiggle=0.7, smooth=50, w0=w0, w1=w1), rank))
east = walk((0.83 * W, -30), to_coast(0.87 * W, 0.03), wiggle=1.2, smooth=45, w0=16, w1=18)
channels.append((*east, 0))   # eastern river
join = tuple(east[0][int(len(east[0]) * 0.45)])
for a, b in [((1.01 * W, 0.14 * H), join), ((0.22 * W, 0.50 * H), to_coast(0.14 * W)),
             ((0.08 * W, 0.45 * H), to_coast(0.04 * W)), ((0.78 * W, 0.55 * H), to_coast(0.76 * W)),
             ((0.17 * W, 0.28 * H), (0.03 * W, 0.60 * H)), ((0.62 * W, 0.18 * H), (0.70 * W, 0.48 * H))]:
    channels.append((*walk(a, b, wiggle=1.3, smooth=30, w0=6, w1=7, step=3.0), 2))

# Tidal creek trees growing inland from the coast (Sundarbans-like)
def creek_tree(x0, length, width, depth=0):
    y0 = coast_y[int(np.clip(x0, 0, W - 1))] + 4
    ang = -np.pi / 2 + rng.uniform(-0.5, 0.5)
    end = (x0 + length * np.cos(ang), y0 + length * np.sin(ang))
    pts, w = walk((x0, y0), end, step=2.5, wiggle=0.45, smooth=40, w0=width, w1=max(1.0, width * 0.2), flare=False)
    channels.append((pts, w, 3))
    if depth < 2:
        for _ in range(rng.integers(2, 5)):
            i = rng.integers(len(pts) // 5, len(pts) * 3 // 4)
            bx, by = pts[i]; side = rng.choice([-1, 1])
            a2 = ang + side * rng.uniform(0.45, 0.85)
            L2 = length * rng.uniform(0.3, 0.55)
            bp, bw = walk((bx, by), (bx + L2 * np.cos(a2), by + L2 * np.sin(a2)), step=2.5, wiggle=0.45, smooth=30,
                          w0=w[i] * 0.7, w1=0.9, flare=False)
            channels.append((bp, bw, 3))
            if depth == 0 and rng.random() < 0.6:
                j = rng.integers(len(bp) // 4, len(bp) * 3 // 4); cx_, cy_ = bp[j]; a3 = a2 + rng.choice([-1, 1]) * 0.6
                L3 = L2 * 0.45
                cp, cw = walk((cx_, cy_), (cx_ + L3 * np.cos(a3), cy_ + L3 * np.sin(a3)), step=2.5, wiggle=0.4, smooth=25,
                              w0=bw[j] * 0.7, w1=0.8, flare=False)
                channels.append((cp, cw, 3))

for x0 in np.r_[np.linspace(0.015, 0.20, 7) + rng.uniform(-0.01, 0.01, 7), [0.33, 0.47, 0.62, 0.78, 0.93]] * W:
    creek_tree(x0, rng.uniform(0.05, 0.09) * H, rng.uniform(3.0, 5.0))

# Rasterise water (supersampled)
S = 2
mask_img = Image.new("L", (W * S, H * S), 0)
dr = ImageDraw.Draw(mask_img)
for pts, w, _ in channels:
    for (x, y), ww in zip(pts[::2], w[::2]):
        r = ww * S / 2
        dr.ellipse((x * S - r, y * S - r, x * S + r, y * S + r), fill=255)
water = np.asarray(mask_img.resize((W, H), Image.LANCZOS), float) / 255.0
water = np.maximum(water, 0) * (~sea) + water * sea
land_water = water > 0.5
d_water = ndimage.distance_transform_edt(~(land_water | sea))
d_coast_sea = ndimage.distance_transform_edt(sea)          # distance offshore

# ---------------------------------------------------------------- base raster
lowrel = smooth_noise(700)
land = 0.215 + 0.02 * lowrel
# Stepped flood-depth bands around the large rivers (patchy)
big = np.zeros((H, W), bool)
for pts, w, rank in channels:
    if rank == 0:
        ix = np.clip(pts[:, 0].astype(int), 0, W - 1); iy = np.clip(pts[:, 1].astype(int), 0, H - 1)
        big[iy, ix] = True
d_big = ndimage.distance_transform_edt(~big)
patch = ndimage.gaussian_filter(rng.random((H // 16, W // 16)), 3)
patch = ndimage.zoom((patch - patch.mean()) / patch.std(), 16, order=1)[:H, :W]
depth = np.clip(1 - d_big / np.clip(150 + 60 * patch, 60, 260), 0, 1) * (~sea)
bands = np.floor(depth * 5) / 5                              # five depth classes
flood = bands > 0

r = land.copy(); g = land.copy(); b = land.copy()
r *= 0.96; g *= 1.0; b *= 1.06
for k, (cr, cg, cb) in enumerate([(0.235, 0.255, 0.28), (0.245, 0.27, 0.30), (0.255, 0.285, 0.32), (0.265, 0.30, 0.34), (0.28, 0.32, 0.365)]):
    m = np.isclose(bands, (k + 1) / 5)
    r[m], g[m], b[m] = cr, cg, cb
# Sea with bathymetry darkening offshore
off = np.clip(d_coast_sea / (0.25 * H), 0, 1)
sr, sg, sb = 0.17 - 0.06 * off, 0.195 - 0.07 * off, 0.225 - 0.08 * off
r = np.where(sea, sr, r); g = np.where(sea, sg, g); b = np.where(sea, sb, b)
# Channels: bright water, lighter toward the thalweg
core = ndimage.gaussian_filter(water, 1.2)
wr, wg, wb = 0.40 + 0.08 * core, 0.46 + 0.08 * core, 0.52 + 0.08 * core
a = np.clip(water, 0, 1) * (~sea) + np.clip(water, 0, 1) * sea * 0.35
r = r * (1 - a) + wr * a; g = g * (1 - a) + wg * a; b = b * (1 - a) + wb * a
base = np.clip(np.dstack([r, g, b]), 0, 1)

# ---------------------------------------------------------------- mesh
# Target element size: fine along channels and the coast, coarse inland and offshore.
d_any = np.minimum(d_water, np.where(sea, d_coast_sea, 1e9))
L = np.where(sea, 6.5 + 90 * np.clip(d_coast_sea / 520, 0, 1) ** 0.75,
             5.5 + 78 * np.clip((d_water - 3) / 620, 0, 1) ** 0.62)
L = ndimage.gaussian_filter(L, 4)

pts = []
levels = [84, 60, 42, 30, 21, 15, 10.5, 7.5, 5.5]
for i, s in enumerate(levels):
    gx, gy = np.meshgrid(np.arange(-s, W + s, s), np.arange(-s, H / 0.866 + s, s))
    # offset alternate rows for near-equilateral triangles
    gx = gx + (np.arange(gx.shape[0])[:, None] % 2) * s / 2
    px = gx.ravel() + rng.uniform(-0.22, 0.22, gx.size) * s
    py = gy.ravel() * 0.866 + rng.uniform(-0.22, 0.22, gy.size) * s
    keep = (px >= 0) & (px < W) & (py >= 0) & (py < H)
    px, py = px[keep], py[keep]
    Lp = L[py.astype(int), px.astype(int)]
    lo = (levels[i + 1] + s) / 2 if i + 1 < len(levels) else 0
    hi = (levels[i - 1] + s) / 2 if i else 1e9
    sel = (Lp > lo) & (Lp <= hi)
    # no free nodes inside channels: banks define them
    sel &= ~land_water[py.astype(int), px.astype(int)]
    pts.append(np.c_[px[sel], py[sel]])

# Bank-aligned nodes along each channel
for chp, w, rank in channels:
    seg = np.diff(chp, axis=0); seglen = np.hypot(*seg.T)
    sarc = np.r_[0, np.cumsum(seglen)]
    step = 6.5 if rank < 3 else 5.0
    sd = np.arange(0, sarc[-1], step)
    x = np.interp(sd, sarc, chp[:, 0]); y = np.interp(sd, sarc, chp[:, 1]); ww = np.interp(sd, sarc, w)
    tx = np.gradient(x); ty = np.gradient(y); tn = np.hypot(tx, ty) + 1e-9
    nx, ny = -ty / tn, tx / tn
    for f in ([-0.5, 0.5] if rank == 3 else [-0.5, 0, 0.5]):
        pts.append(np.c_[x + f * ww * nx, y + f * ww * ny])
# Coastline nodes
cx = np.arange(0, W, 8.0); pts.append(np.c_[cx, coast_y[cx.astype(int)]])
# Frame
for s in np.arange(0, W + 1, 60): pts += [np.array([[s, 0], [s, H - 1]])]
for s in np.arange(0, H + 1, 60): pts += [np.array([[0, s], [W - 1, s]])]

P = np.vstack(pts)
P = P[(P[:, 0] >= 0) & (P[:, 0] < W) & (P[:, 1] >= 0) & (P[:, 1] < H)]
P = np.unique(np.round(P, 1), axis=0)
tri = Delaunay(P)
T = tri.simplices
edges = np.vstack([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]])
edges = np.unique(np.sort(edges, axis=1), axis=0)
seg = P[edges]
lens = np.hypot(*(seg[:, 1] - seg[:, 0]).T)
seg = seg[lens < 260]
print(f"{len(P)} nodes, {len(T)} elements, {len(seg)} edges")

# Edge brightness: a touch brighter on water so the channel mesh reads
mid = seg.mean(axis=1).astype(int)
on_water = land_water[np.clip(mid[:, 1], 0, H - 1), np.clip(mid[:, 0], 0, W - 1)] | sea[np.clip(mid[:, 1], 0, H - 1), np.clip(mid[:, 0], 0, W - 1)]
alpha = np.where(on_water, 0.40, 0.30)
colors = np.c_[np.ones((len(seg), 3)), alpha]

# ---------------------------------------------------------------- render
fig = plt.figure(figsize=(W / 100, H / 100), dpi=100)
ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, W); ax.set_ylim(H, 0); ax.axis("off")
ax.imshow(base, extent=(0, W, H, 0), interpolation="bilinear")
ax.add_collection(LineCollection(seg, colors=colors, linewidths=0.55, antialiased=True))
ax.plot(xs, coast_y, color=(1, 1, 1, 0.35), lw=0.8)
fig.canvas.draw()
img = np.asarray(fig.canvas.buffer_rgba())[:, :, :3]
plt.close(fig)

# Vignette
v = 1 - 0.35 * (((xx / W - 0.5) / 0.8) ** 2 + ((yy / H - 0.45) / 0.75) ** 2)
img = np.clip(img * np.clip(v, 0.55, 1)[..., None], 0, 255).astype(np.uint8)
Image.fromarray(img).save(f"{out_dir}/bg.jpg", quality=82, optimize=True, progressive=True)
prev = Image.fromarray(img).resize((W // 2, H // 2), Image.LANCZOS)
prev.save("/tmp/bgmesh_preview.jpg", quality=88)
ov = Image.new("RGB", prev.size, (19, 21, 25))
Image.blend(prev, ov, 0.5).save("/tmp/bgmesh_overlaid.jpg", quality=88)
Image.fromarray(img).crop((1200, 900, 1840, 1300)).save("/tmp/bgmesh_crop.jpg", quality=90)
print("done")
