#!/usr/bin/env python3
"""3D figures for the two-program deck: exploded PCB, bistatic ellipsoid,
Earth-ionosphere waveguide, cross-modulation voxel. Dark theme PNGs."""
import re, math
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
from mpl_toolkits.mplot3d.art3d import Line3DCollection, Poly3DCollection

BG = "#0b0e13"
def newfig(w=12, h=8):
    fig = plt.figure(figsize=(w, h), dpi=150)
    fig.patch.set_facecolor(BG)
    ax = fig.add_subplot(111, projection="3d")
    ax.set_facecolor(BG)
    ax.xaxis.pane.set_visible(False); ax.yaxis.pane.set_visible(False); ax.zaxis.pane.set_visible(False)
    ax.grid(False); ax.set_axis_off()
    return fig, ax

def save(fig, name):
    fig.savefig(name, facecolor=BG, bbox_inches="tight", pad_inches=0.1)
    plt.close(fig); print("WROTE", name)

# ---------- 1. exploded 4-layer routed PCB (real CNH copper) ----------
txt = open(r"C:/Users/Davi/loom/video/cnh_full.routed.kicad_pcb", encoding="utf-8", errors="replace").read()
num = r'(-?\d+\.?\d*)'
segs = re.findall(r'\(segment\s+\(start '+num+' '+num+r'\)\s+\(end '+num+' '+num+r'\)\s+\(width '+num+r'\)\s+\(layer "([^"]+)"', txt)
LAYERS = {"F.Cu": ("#ff5964", 3.0), "In1.Cu": ("#ff9f40", 2.0), "In2.Cu": ("#ffd166", 1.0), "B.Cu": ("#4d9fff", 0.0)}
fig, ax = newfig(13, 9)
xs = [float(s[0]) for s in segs] + [float(s[2]) for s in segs]
ys = [float(s[1]) for s in segs] + [float(s[3]) for s in segs]
x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
for lname, (col, z) in LAYERS.items():
    lines = [ [(float(a)-x0, y1-float(b), z), (float(c)-x0, y1-float(d), z)]
              for a,b,c,d,w,l in segs if l == lname ]
    if lines:
        ax.add_collection3d(Line3DCollection(lines, colors=col, linewidths=1.1, alpha=0.95))
    # translucent layer plane
    W, H = x1-x0, y1-y0
    verts = [[(0,0,z),(W,0,z),(W,H,z),(0,H,z)]]
    ax.add_collection3d(Poly3DCollection(verts, facecolors="#1a2330", alpha=0.24, edgecolors="#2a3340", linewidths=0.8))
    ax.text(x1-x0+8, 0, z, lname, color=col, fontsize=11, fontfamily="Segoe UI")
ax.set_xlim(0, x1-x0); ax.set_ylim(0, y1-y0); ax.set_zlim(-0.4, 3.6)
ax.set_box_aspect((x1-x0, y1-y0, 60))
ax.view_init(elev=28, azim=-65)
ax.set_title("The routed CNH board, exploded by copper layer (real solver output)",
             color="#e8edf4", fontsize=13, fontfamily="Segoe UI", pad=0)
save(fig, "pcb3d.png")

# ---------- 2. bistatic iso-range ellipsoid ----------
fig, ax = newfig(12, 8)
a, c_len = 5.0, 3.4          # semi-major, focal half-distance
b = math.sqrt(a*a - c_len*c_len)
u = np.linspace(0, 2*np.pi, 60); v = np.linspace(0, np.pi, 30)
X = a*np.outer(np.cos(u), np.sin(v))
Y = b*np.outer(np.sin(u), np.sin(v))
Z = b*np.outer(np.ones_like(u), np.cos(v))
ax.plot_wireframe(X, Y, Z, color="#2f6fb0", linewidth=0.4, alpha=0.5)
ax.scatter([-c_len],[0],[0], color="#ffd166", s=90, depthshade=False)
ax.scatter([ c_len],[0],[0], color="#3ddc84", s=90, depthshade=False)
tgt = (a*math.cos(0.9)*math.sin(1.2), b*math.sin(0.9)*math.sin(1.2), b*math.cos(1.2))
ax.scatter(*[[t] for t in tgt], color="#ff5964", s=110, depthshade=False)
ax.plot([-c_len, tgt[0]],[0, tgt[1]],[0, tgt[2]], color="#ffd166", lw=1.8)
ax.plot([ c_len, tgt[0]],[0, tgt[1]],[0, tgt[2]], color="#3ddc84", lw=1.8)
ax.text(-c_len, -0.6, -0.9, "Tx (illuminator\nof opportunity)", color="#ffd166", fontsize=11, ha="center")
ax.text( c_len, -0.6, -0.9, "Rx (passive node)", color="#3ddc84", fontsize=11, ha="center")
ax.text(tgt[0], tgt[1]+0.3, tgt[2]+0.35, "target", color="#ff5964", fontsize=11)
ax.text(0, 0, -b-1.0, "one delay measurement  ⇒  target lies ON this ellipsoid\nmany Tx–Rx pairs  ⇒  intersect ellipsoids  ⇒  a point",
        color="#8b97a7", fontsize=11, ha="center")
ax.set_box_aspect((a, b, b)); ax.view_init(elev=18, azim=-55)
ax.set_title("Bistatic geometry: Rₜ + Rᵣ = c·τ defines a prolate spheroid with foci Tx, Rx",
             color="#e8edf4", fontsize=12.5, fontfamily="Segoe UI")
save(fig, "ellipsoid3d.png")

# ---------- 3. Earth-ionosphere waveguide + sferic + wake ----------
fig, ax = newfig(13, 8)
th = np.linspace(-0.62, 0.62, 120)   # along-ground angle span
R_E, H_D = 100.0, 12.0               # scaled Earth radius, D-region height
ph = np.linspace(-0.16, 0.16, 40)
TH, PH = np.meshgrid(th, ph)
def shell(r):
    return r*np.sin(TH), r*np.cos(TH)*np.sin(PH), r*np.cos(TH)*np.cos(PH) - R_E
Xg, Yg, Zg = shell(R_E)
ax.plot_surface(Xg, Yg, Zg, color="#14351f", alpha=0.9, linewidth=0, antialiased=True)
Xi, Yi, Zi = shell(R_E + H_D)
ax.plot_surface(Xi, Yi, Zi, color="#1f2f52", alpha=0.32, linewidth=0, antialiased=True)
# lightning bolt (source)
bx = R_E*math.sin(-0.5); bz = R_E*math.cos(-0.5) - R_E
ax.plot([bx, bx+1.0, bx+0.4, bx+1.6],[0,0,0,0],[bz+7.5, bz+5.0, bz+2.6, bz+0.2], color="#ffd166", lw=2.6)
ax.text(bx+0.4, 0, bz+8.6, "lightning stroke\n(geolocated by WWLLN)", color="#ffd166", fontsize=10.5, ha="center")
# sferic bouncing rays in waveguide
for k, phof in [(3, 0.0), (4, 0.05), (5, -0.05)]:
    pts = []
    for i in range(k+1):
        t = -0.5 + (i/k)*0.95
        r = R_E + (H_D if i % 2 else 0.0)
        pts.append((r*math.sin(t), r*math.cos(t)*math.sin(phof), r*math.cos(t)*math.cos(phof) - R_E))
    seg = [[pts[i], pts[i+1]] for i in range(len(pts)-1)]
    ax.add_collection3d(Line3DCollection(seg, colors="#40d7ff", linewidths=1.6, alpha=0.85))
# receiver
rx = R_E*math.sin(0.45); rz = R_E*math.cos(0.45) - R_E
ax.scatter([rx],[0],[rz+0.3], color="#3ddc84", s=90, depthshade=False)
ax.text(rx, 0, rz+2.2, "passive VLF node\n($100–300)", color="#3ddc84", fontsize=10.5, ha="center")
# hypersonic wake blob (below D-region)
wx = R_E*math.sin(0.02); wz = (R_E+H_D*0.35)*math.cos(0.02) - R_E
ax.scatter([wx],[0],[wz], color="#ff5964", s=260, alpha=0.55, depthshade=False)
ax.text(wx, 0, wz+2.4, "hypersonic + plasma wake\n(the anomaly on crossing paths)", color="#ff5964", fontsize=10.5, ha="center")
ax.text(0, 0, H_D+4.8, "D-region (~60–90 km): the waveguide's upper wall", color="#8b97a7", fontsize=10.5, ha="center")
ax.set_box_aspect((3, 1, 1)); ax.view_init(elev=16, azim=-90)
ax.set_title("The Earth–ionosphere waveguide: ~50 sferics/second, worldwide, free, unjammable",
             color="#e8edf4", fontsize=12.5, fontfamily="Segoe UI")
save(fig, "waveguide3d.png")

# ---------- 4. cross-modulation voxel (two beams intersect) ----------
fig, ax = newfig(11, 8)
g = np.linspace(0, 8, 5)
for x in g:
    for y in g:
        ax.plot([x,x],[y,y],[0,8], color="#1b2431", lw=0.5)
for x in g:
    for z in g:
        ax.plot([x,x],[0,8],[z,z], color="#1b2431", lw=0.5)
for y in g:
    for z in g:
        ax.plot([0,8],[y,y],[z,z], color="#1b2431", lw=0.5)
# pump wavefront (sferic): a translucent expanding disc
tt = np.linspace(0, 2*np.pi, 40)
for r_, al in [(2.2, 0.16), (3.0, 0.22), (3.8, 0.3)]:
    xs_ = 2.0 + 0.0*tt; ys_ = 4 + r_*np.cos(tt); zs_ = 4 + r_*np.sin(tt)
    ax.plot(xs_, ys_, zs_, color="#ffd166", alpha=al+0.35, lw=1.6)
ax.plot([0, 2.0],[4,4],[4,4], color="#ffd166", lw=2.6)
ax.text(0.1, 4.15, 5.3, "PUMP: sferic wavefront\n(heats the D-region patch)", color="#ffd166", fontsize=11)
# probe carrier: straight line crossing the wavefront region
ax.plot([2.0, 2.0],[0.5, 7.5],[7.2, 0.8], color="#40d7ff", lw=2.6)
ax.text(2.05, 0.4, 7.6, "PROBE: Navy VLF carrier\n(always on)", color="#40d7ff", fontsize=11)
# intersection voxel
ix, iy, iz = 2.0, 4.05, 3.95
ax.scatter([ix],[iy],[iz], color="#ff5964", s=420, alpha=0.85, depthshade=False, marker="s")
ax.text(ix+0.15, iy+0.2, iz-1.5, "intermodulation is generated\nONLY where both fields overlap\n⇒ a point-like voxel sample",
        color="#ff5964", fontsize=11.5)
ax.text(4, 4, -1.6, "mᵢⱼ ∝ ∫ χ(r)·|E_pump|²·E_probe dV — a product of two KNOWN fields localizes",
        color="#8b97a7", fontsize=11, ha="center")
ax.set_box_aspect((1,1,1)); ax.view_init(elev=16, azim=-60)
ax.set_title("Cross-modulation tomography [SPECULATIVE]: two-photon microscopy of the ionosphere",
             color="#e8edf4", fontsize=12.5, fontfamily="Segoe UI")
save(fig, "voxel3d.png")
