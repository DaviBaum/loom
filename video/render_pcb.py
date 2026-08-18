#!/usr/bin/env python3
"""Render a routed .kicad_pcb to a self-contained HTML/SVG so a route is visible.
Draws: board outline (Edge.Cuts), pads, copper segments colored per layer, vias.
Usage: python render_pcb.py <routed.kicad_pcb> <out.html> [title]"""
import sys, re, math, html

src   = sys.argv[1]
out   = sys.argv[2]
title = sys.argv[3] if len(sys.argv) > 3 else "dave route"
txt   = open(src, encoding="utf-8", errors="replace").read()

# ---- layer color palette (16 copper layers) ----
LAYER_COLORS = {
    "F.Cu":"#ff4d4d","In1.Cu":"#ff9f40","In2.Cu":"#ffd740","In3.Cu":"#b6ff40",
    "In4.Cu":"#4dff88","In5.Cu":"#40ffd7","In6.Cu":"#40d7ff","In7.Cu":"#4d88ff",
    "In8.Cu":"#7c4dff","In9.Cu":"#b64dff","In10.Cu":"#ff4dd7","In11.Cu":"#ff4d88",
    "In12.Cu":"#c0a0ff","In13.Cu":"#a0ffd0","In14.Cu":"#ffa0c0","B.Cu":"#40a0ff",
}
def lcolor(l): return LAYER_COLORS.get(l, "#888888")

num = r'(-?\d+\.?\d*)'

# ---- segments: (segment (start X Y) (end X Y) (width W) (layer "L") ...) ----
seg_re = re.compile(
    r'\(segment\s+\(start '+num+r' '+num+r'\)\s+\(end '+num+r' '+num+r'\)\s+\(width '+num+r'\)\s+\(layer "([^"]+)"', re.S)
segments = [(float(a),float(b),float(c),float(d),float(w),l)
            for a,b,c,d,w,l in seg_re.findall(txt)]

# ---- vias: (via (at X Y) (size S) (drill D) ...) ----
via_re = re.compile(r'\(via[^\)]*?\(at '+num+r' '+num+r'\)\s*\(size '+num+r'\)\s*\(drill '+num+r'\)', re.S)
vias = [(float(x),float(y),float(s),float(dr)) for x,y,s,dr in via_re.findall(txt)]

# ---- edge cuts: (gr_line (start X Y) (end X Y) ... (layer "Edge.Cuts")) ----
edge_re = re.compile(r'\(gr_line\s+\(start '+num+r' '+num+r'\)\s+\(end '+num+r' '+num+r'\)[^)]*?Edge\.Cuts', re.S)
edges = [(float(a),float(b),float(c),float(d)) for a,b,c,d in edge_re.findall(txt)]

# ---- pads: walk footprints, apply footprint at+rotation to each pad ----
fp_re  = re.compile(r'\(footprint\b.*?(?=\n\t\(footprint|\n\t\(gr_|\n\t\(segment|\n\t\(via|\n\t\(zone|\Z)', re.S)
at_re  = re.compile(r'\(at '+num+r' '+num+r'(?:\s+'+num+r')?\)')
pad_re = re.compile(r'\(pad\s+"[^"]*"\s+\S+\s+\S+\s+\(at '+num+r' '+num+r'(?:\s+'+num+r')?\)\s+\(size '+num+r' '+num+r'\)', re.S)
pads = []
for fp in fp_re.findall(txt):
    m = at_re.search(fp)
    if not m: continue
    fx, fy = float(m.group(1)), float(m.group(2))
    frot = float(m.group(3)) if m.group(3) else 0.0
    a = math.radians(frot)
    ca, sa = math.cos(a), math.sin(a)
    for pm in pad_re.finditer(fp):
        px, py = float(pm.group(1)), float(pm.group(2))
        sx, sy = float(pm.group(4)), float(pm.group(5))
        # KiCad rotates pad offset by footprint angle (CCW, Y-down)
        rx = px*ca - py*sa
        ry = px*sa + py*ca
        pads.append((fx+rx, fy+ry, sx, sy))

# ---- bounding box (prefer edges; else all geometry) ----
xs, ys = [], []
for a,b,c,d in edges: xs += [a,c]; ys += [b,d]
if not edges:
    for a,b,c,d,w,l in segments: xs += [a,c]; ys += [b,d]
    for x,y,s,dr in vias: xs += [x]; ys += [y]
minx, maxx, miny, maxy = min(xs), max(xs), min(ys), max(ys)
W, H = maxx-minx, maxy-miny
pad = 2.0
scale = 1400.0 / max(W, H)          # px per mm
def X(x): return (x-minx+pad)*scale
def Y(y): return (y-miny+pad)*scale
svgW, svgH = (W+2*pad)*scale, (H+2*pad)*scale

# ---- build SVG ----
p = []
# board outline
for a,b,c,d in edges:
    p.append(f'<line x1="{X(a):.1f}" y1="{Y(b):.1f}" x2="{X(c):.1f}" y2="{Y(d):.1f}" stroke="#2f7d32" stroke-width="2.5"/>')
# pads (subtle)
for x,y,sx,sy in pads:
    p.append(f'<rect x="{X(x)-sx*scale/2:.1f}" y="{Y(y)-sy*scale/2:.1f}" width="{sx*scale:.1f}" height="{sy*scale:.1f}" rx="1" fill="#d9c26a" fill-opacity="0.55"/>')
# copper traces, grouped by layer for legend toggling
used = {}
by_layer = {}
for a,b,c,d,w,l in segments:
    by_layer.setdefault(l, []).append((a,b,c,d,w))
for l, segs in by_layer.items():
    used[l] = len(segs)
    col = lcolor(l)
    p.append(f'<g class="ly" data-layer="{html.escape(l)}" stroke="{col}" stroke-linecap="round">')
    for a,b,c,d,w in segs:
        p.append(f'<line x1="{X(a):.1f}" y1="{Y(b):.1f}" x2="{X(c):.1f}" y2="{Y(d):.1f}" stroke-width="{max(w*scale,1.2):.1f}"/>')
    p.append('</g>')
# vias
for x,y,s,dr in vias:
    p.append(f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="{s*scale/2:.1f}" fill="#eeeeee" stroke="#111" stroke-width="0.8"/>')
    p.append(f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="{dr*scale/2:.1f}" fill="#111"/>')

# legend
leg = []
for l in [k for k in LAYER_COLORS if k in used]:
    leg.append(f'<span class="chip"><i style="background:{lcolor(l)}"></i>{html.escape(l)} <b>{used[l]}</b></span>')

total_seg = sum(used.values())
doc = f"""<!doctype html><html><head><meta charset="utf-8"><title>{html.escape(title)}</title>
<style>
 body{{margin:0;background:#0b0e13;color:#e8edf4;font:15px/1.5 "Segoe UI",system-ui,sans-serif}}
 header{{padding:16px 22px;border-bottom:1px solid #1d2530}}
 h1{{margin:0 0 4px;font-size:20px}} .sub{{color:#8b97a7;font-size:13px}}
 .stats{{margin-top:8px;font-size:13px;color:#c7d0dc}} .stats b{{color:#fff}}
 .legend{{display:flex;flex-wrap:wrap;gap:10px;padding:12px 22px;border-bottom:1px solid #1d2530}}
 .chip{{font-size:12px;color:#c7d0dc;display:inline-flex;align-items:center;gap:6px;cursor:pointer;user-select:none;opacity:1}}
 .chip.off{{opacity:0.3}} .chip i{{width:14px;height:14px;border-radius:3px;display:inline-block}} .chip b{{color:#fff}}
 .wrap{{padding:18px;overflow:auto}} svg{{background:#070a0e;border:1px solid #1d2530;border-radius:8px;max-width:100%;height:auto}}
</style></head><body>
<header><h1>{html.escape(title)}</h1>
 <div class="sub">rendered from the routed KiCad file dave emitted &middot; click a layer to toggle it</div>
 <div class="stats"><b>{total_seg}</b> track segments &middot; <b>{len(vias)}</b> vias &middot; <b>{len(pads)}</b> pads &middot; <b>{len(used)}</b> copper layers used &middot; board <b>{W:.1f}&times;{H:.1f} mm</b></div>
</header>
<div class="legend">{''.join(leg)}</div>
<div class="wrap"><svg viewBox="0 0 {svgW:.0f} {svgH:.0f}" width="{svgW:.0f}" height="{svgH:.0f}">
{''.join(p)}
</svg></div>
<script>
 document.querySelectorAll('.chip').forEach(function(c){{
   var name=c.textContent.trim().split(' ')[0];
   c.addEventListener('click',function(){{
     c.classList.toggle('off');
     document.querySelectorAll('g.ly').forEach(function(g){{
       if(g.getAttribute('data-layer')===name) g.style.display = c.classList.contains('off')?'none':'';
     }});
   }});
 }});
</script>
</body></html>"""
open(out,"w",encoding="utf-8").write(doc)
print(f"WROTE {out} | {total_seg} segs, {len(vias)} vias, {len(pads)} pads, layers used: {sorted(used)}")
