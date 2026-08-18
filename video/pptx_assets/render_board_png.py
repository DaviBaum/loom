#!/usr/bin/env python3
"""Render a (routed) .kicad_pcb to a dark-theme PNG for the research deck.
Usage: python render_board_png.py IN.kicad_pcb OUT.png "Title" [--layers-only]"""
import sys, re, math
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle
from matplotlib.collections import LineCollection

BG = "#0b0e13"
LAYER_COLORS = {
    "F.Cu":"#ff5964","In1.Cu":"#ff9f40","In2.Cu":"#ffd166","In3.Cu":"#b6ff40",
    "In4.Cu":"#3ddc84","In5.Cu":"#40ffd7","In6.Cu":"#40d7ff","In7.Cu":"#4d9fff",
    "In8.Cu":"#7c4dff","In9.Cu":"#b64dff","In10.Cu":"#ff4dd7","In11.Cu":"#ff4d88",
    "In12.Cu":"#c0a0ff","In13.Cu":"#a0ffd0","In14.Cu":"#ffa0c0","B.Cu":"#4d9fff",
}
def lcolor(l): return LAYER_COLORS.get(l, "#8b97a7")

src, out, title = sys.argv[1], sys.argv[2], sys.argv[3]
txt = open(src, encoding="utf-8", errors="replace").read()
num = r'(-?\d+\.?\d*)'

seg_re = re.compile(r'\(segment\s+\(start '+num+r' '+num+r'\)\s+\(end '+num+r' '+num+r'\)\s+\(width '+num+r'\)\s+\(layer "([^"]+)"', re.S)
segments = [(float(a),float(b),float(c),float(d),float(w),l) for a,b,c,d,w,l in seg_re.findall(txt)]
via_re = re.compile(r'\(via[^\)]*?\(at '+num+r' '+num+r'\)\s*\(size '+num+r'\)', re.S)
vias = [(float(x),float(y),float(s)) for x,y,s in via_re.findall(txt)]
edge_re = re.compile(r'\(gr_line\s+\(start '+num+r' '+num+r'\)\s+\(end '+num+r' '+num+r'\)[^)]*?Edge\.Cuts', re.S)
edges = [(float(a),float(b),float(c),float(d)) for a,b,c,d in edge_re.findall(txt)]

# pads: apply footprint at + rotation (KiCad: x' = x cosT + y sinT, y' = -x sinT + y cosT, y-down)
pads = []
fp_re = re.compile(r'\(footprint\b.*?(?=\n\t?\(footprint|\n\t?\(gr_|\n\t?\(segment|\n\t?\(via|\n\t?\(zone|\Z)', re.S)
at_re = re.compile(r'\(at '+num+r' '+num+r'(?:\s+'+num+r')?\)')
pad_re = re.compile(r'\(pad\s+"[^"]*"\s+\S+\s+\S+[^\n]*?\(at '+num+r' '+num+r'(?:\s+'+num+r')?\)[^\n]*?\(size '+num+r' '+num+r'\)')
for fp in fp_re.findall(txt):
    m = at_re.search(fp)
    if not m: continue
    fx, fy = float(m.group(1)), float(m.group(2))
    rot = math.radians(float(m.group(3)) if m.group(3) else 0.0)
    ca, sa = math.cos(rot), math.sin(rot)
    for pm in pad_re.finditer(fp):
        px, py = float(pm.group(1)), float(pm.group(2))
        sx, sy = float(pm.group(4)), float(pm.group(5))
        rx, ry = px*ca + py*sa, -px*sa + py*ca
        pads.append((fx+rx, fy+ry, sx, sy))

xs, ys = [], []
for a,b,c,d in edges: xs += [a,c]; ys += [b,d]
if not xs:
    for a,b,c,d,w,l in segments: xs += [a,c]; ys += [b,d]
    for x,y,s,sx in [(p[0],p[1],0,0) for p in pads]: xs.append(x); ys.append(y)
x0,x1,y0,y1 = min(xs),max(xs),min(ys),max(ys)
W,H = x1-x0, y1-y0

fig, ax = plt.subplots(figsize=(14, 14*H/W if W>0 else 10), dpi=150)
fig.patch.set_facecolor(BG); ax.set_facecolor("#070a0e")
# pads
for x,y,sx,sy in pads:
    ax.add_patch(Rectangle((x-sx/2, y-sy/2), sx, sy, facecolor="#d9c26a", alpha=0.5, linewidth=0))
# traces grouped by layer
by_layer = {}
for a,b,c,d,w,l in segments: by_layer.setdefault(l, []).append(((a,b),(c,d),w))
order = [l for l in LAYER_COLORS if l in by_layer] + [l for l in by_layer if l not in LAYER_COLORS]
for l in order:
    segs = by_layer[l]
    lc = LineCollection([ (p,q) for p,q,w in segs ],
                        linewidths=[max(w*1.6,0.7) for _,_,w in segs],
                        colors=lcolor(l), capstyle="round", alpha=0.95)
    ax.add_collection(lc)
# vias
for x,y,s in vias:
    ax.add_patch(Circle((x,y), s/2, facecolor="#eeeeee", edgecolor="#111111", linewidth=0.4, zorder=5))
# outline
for a,b,c,d in edges:
    ax.plot([a,c],[b,d], color="#2f7d32", linewidth=2.0, zorder=6)

pad_m = max(W,H)*0.03
ax.set_xlim(x0-pad_m, x1+pad_m); ax.set_ylim(y1+pad_m, y0-pad_m)  # y-down like KiCad
ax.set_aspect("equal"); ax.axis("off")
# legend
handles = [plt.Line2D([0],[0], color=lcolor(l), lw=3) for l in order]
if handles:
    leg = ax.legend(handles, order, loc="lower right", fontsize=8, framealpha=0.25,
                    facecolor="#111820", edgecolor="#333", labelcolor="#c7d0dc", ncol=min(len(order),4))
ax.set_title(title, color="#e8edf4", fontsize=13, pad=12, fontfamily="Segoe UI")
fig.tight_layout()
fig.savefig(out, facecolor=BG, bbox_inches="tight")
print(f"WROTE {out}  segs={len(segments)} vias={len(vias)} pads={len(pads)} layers={len(by_layer)}")
