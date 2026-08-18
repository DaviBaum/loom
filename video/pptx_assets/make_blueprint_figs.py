# make_blueprint_figs.py — generates the 5 figures commissioned in NEW-FIGURES.md
# Dark bg #0b0e13, deckkit palette, Segoe UI, dpi>=150, ~1800x1100 px each.
# Every printed number matches FACTS.md / LIGHTNING-RADAR-BRIEF.md exactly.
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Ellipse, FancyArrowPatch, Rectangle, Arc, Polygon
from matplotlib.lines import Line2D
import os

OUT = os.path.dirname(os.path.abspath(__file__))

BG     = "#0b0e13"
PANEL  = "#121822"
TEXT   = "#E8EDF4"
DIM    = "#8B97A7"
YELLOW = "#FFD166"
GREEN  = "#3DDC84"
RED    = "#FF5964"
BLUE   = "#4D9FFF"
PURPLE = "#B64DFF"
ORANGE = "#FF9F40"
GOLD   = "#D9C26A"
CYAN   = "#40D7FF"
GRIDLN = "#2A3340"

plt.rcParams.update({
    "font.family": ["Segoe UI", "DejaVu Sans"],
    "figure.facecolor": BG,
    "axes.facecolor": BG,
    "savefig.facecolor": BG,
    "text.color": TEXT,
    "axes.edgecolor": GRIDLN,
    "axes.labelcolor": DIM,
    "xtick.color": DIM,
    "ytick.color": DIM,
    "mathtext.default": "it",
})

DPI = 150
FIGSIZE = (12.0, 7.33)  # ~1800 x 1100 px


def save(fig, name):
    path = os.path.join(OUT, name)
    fig.savefig(path, dpi=DPI, bbox_inches="tight", facecolor=BG, pad_inches=0.25)
    plt.close(fig)
    sz = os.path.getsize(path)
    print(f"  wrote {name}  ({sz/1024:.0f} KB)")
    return path


# ---------------------------------------------------------------------------
# Figure 1 — convex_taut.png : the taut path and its convex length
# ---------------------------------------------------------------------------
def _pt_circle_touch(P, C, r, pick_top=True):
    """Tangent touch point on circle (C, r) from external point P.
    pick_top=True -> touch point with larger y, else smaller y."""
    P, C = np.asarray(P, float), np.asarray(C, float)
    d = np.hypot(*(P - C))
    phi = np.arctan2(P[1] - C[1], P[0] - C[0])
    beta = np.arccos(np.clip(r / d, -1, 1))
    cands = [C + r * np.array([np.cos(phi + s * beta), np.sin(phi + s * beta)])
             for s in (+1, -1)]
    cands.sort(key=lambda p: p[1])
    return cands[-1] if pick_top else cands[0]


def _internal_tangent(C1, r1, C2, r2, touch1_top=True):
    """Internal (crossing) tangent between two circles.
    touch1_top -> the touch point on circle 1 with larger y."""
    C1, C2 = np.asarray(C1, float), np.asarray(C2, float)
    D = np.hypot(*(C2 - C1))
    th = np.arctan2(C2[1] - C1[1], C2[0] - C1[0])
    g = np.arccos(np.clip((r1 + r2) / D, -1, 1))
    outs = []
    for s in (+1, -1):
        a = th + s * g
        t1 = C1 + r1 * np.array([np.cos(a), np.sin(a)])
        t2 = C2 - r2 * np.array([np.cos(a), np.sin(a)])
        outs.append((t1, t2))
    outs.sort(key=lambda tt: tt[0][1])
    return outs[-1] if touch1_top else outs[0]


def _arc_pts(C, r, a0, a1, ccw, n=80):
    """Arc points from angle a0 to a1 (radians), forced ccw or cw."""
    if ccw:
        while a1 < a0:
            a1 += 2 * np.pi
    else:
        while a1 > a0:
            a1 -= 2 * np.pi
    a = np.linspace(a0, a1, n)
    return C[0] + r * np.cos(a), C[1] + r * np.sin(a), abs(a1 - a0)


def _taut_path(S, T, C1, r1, C2, r2):
    """Taut path S -> over top of cap1 (cw) -> under bottom of cap2 (ccw) -> T.
    Returns (segments, total_length, wrap_angles) where segments is a list of
    (xs, ys) polylines."""
    S, T = np.asarray(S, float), np.asarray(T, float)
    C1, C2 = np.asarray(C1, float), np.asarray(C2, float)
    tA = _pt_circle_touch(S, C1, r1, pick_top=True)        # enter cap1 on top-left
    t1, t2 = _internal_tangent(C1, r1, C2, r2, touch1_top=True)
    tB = _pt_circle_touch(T, C2, r2, pick_top=False)       # leave cap2 bottom-right
    aA = np.arctan2(tA[1] - C1[1], tA[0] - C1[0])
    a1 = np.arctan2(t1[1] - C1[1], t1[0] - C1[0])
    a2 = np.arctan2(t2[1] - C2[1], t2[0] - C2[0])
    aB = np.arctan2(tB[1] - C2[1], tB[0] - C2[0])
    x1, y1, w1 = _arc_pts(C1, r1, aA, a1, ccw=False)       # over the top = cw
    x2, y2, w2 = _arc_pts(C2, r2, a2, aB, ccw=True)        # under the bottom = ccw
    L = (np.hypot(*(tA - S)) + r1 * w1 + np.hypot(*(t2 - t1))
         + r2 * w2 + np.hypot(*(T - tB)))
    segs = [([S[0], tA[0]], [S[1], tA[1]]),
            (x1, y1),
            ([t1[0], t2[0]], [t1[1], t2[1]]),
            (x2, y2),
            ([tB[0], T[0]], [tB[1], T[1]])]
    return segs, L, (w1, w2), (aA, a1, a2, aB)


def fig_convex_taut():
    S = np.array([0.25, 0.05])
    T = np.array([9.75, -0.15])
    C1, R1 = np.array([3.05, -0.15]), 0.92
    C2, R2 = np.array([6.70, 0.55]), 1.08

    fig = plt.figure(figsize=FIGSIZE)
    gs = fig.add_gridspec(1, 2, width_ratios=[1.55, 1.0], wspace=0.16,
                          left=0.03, right=0.97, top=0.90, bottom=0.10)
    ax = fig.add_subplot(gs[0, 0])
    ax.set_aspect("equal")
    ax.axis("off")

    # clearance caps: dim gray fill, BLUE dashed ring at R, larger dashed ring at R'
    for C, R in ((C1, R1), (C2, R2)):
        ax.add_patch(Circle(C, R, facecolor=GRIDLN, edgecolor="none", zorder=1))
        ax.add_patch(Circle(C, R, fill=False, edgecolor=BLUE, linestyle="--",
                            linewidth=1.4, zorder=3))
        ax.add_patch(Circle(C, 1.32 * R, fill=False, edgecolor=BLUE, linestyle="--",
                            linewidth=1.0, alpha=0.45, zorder=2))
        ax.annotate("", xy=(C[0] + 1.32 * R * 0.7071, C[1] + 1.32 * R * 0.7071),
                    xytext=(C[0] + R * 0.7071, C[1] + R * 0.7071),
                    arrowprops=dict(arrowstyle="-|>", color=BLUE, lw=1.0, alpha=0.55))
    ax.text(C1[0] - R1 - 0.12, C1[1] - R1 - 0.32, "clearance cap  $R_v$",
            color=BLUE, fontsize=11, ha="left")
    ax.text(C2[0] + 0.45, C2[1] + 1.32 * R2 + 0.10, "$R_v'$", color=BLUE,
            fontsize=11, alpha=0.8)

    # taut path: tangent chords + arcs, GREEN 2.5pt
    segs, L, (w1, w2), (aA, a1, a2, aB) = _taut_path(S, T, C1, R1, C2, R2)
    for xs, ys in segs:
        ax.plot(xs, ys, color=GREEN, linewidth=2.5, solid_capstyle="round", zorder=5)
    ax.text(5.05, -1.95, "taut path — straight tangent chords + clearance-cap arcs",
            color=GREEN, fontsize=11.5, ha="center")

    # source / sink dots, GOLD
    for P, lab, dx in ((S, "source", -0.05), (T, "sink", 0.05)):
        ax.plot(*P, marker="o", markersize=10, color=GOLD, zorder=6)
        ax.text(P[0] + dx, P[1] - 0.42, lab, color=GOLD, fontsize=11,
                ha=("left" if dx < 0 else "right"))

    # wrap-angle annotation at cap1 (ORANGE arc spanning the wrapped angles)
    ra = R1 + 0.22
    ang0, ang1 = np.degrees(min(aA, a1)), np.degrees(max(aA, a1))
    ax.add_patch(Arc(C1, 2 * ra, 2 * ra, angle=0, theta1=ang0, theta2=ang1,
                     color=ORANGE, linewidth=2.2, zorder=6))
    mid = np.radians(0.5 * (ang0 + ang1))
    tip = C1 + (ra) * np.array([np.cos(np.radians(ang1)), np.sin(np.radians(ang1))])
    ax.annotate("", xy=tip, xytext=C1 + ra * np.array([np.cos(np.radians(ang1 - 8)),
                                                       np.sin(np.radians(ang1 - 8))]),
                arrowprops=dict(arrowstyle="-|>", color=ORANGE, lw=1.6))
    ax.annotate(r"$\varphi_v = \partial L/\partial R_v$",
                xy=C1 + ra * np.array([np.cos(mid), np.sin(mid)]),
                xytext=(C1[0] - 2.35, C1[1] + 2.05), color=ORANGE, fontsize=13,
                arrowprops=dict(arrowstyle="-", color=ORANGE, lw=0.9, alpha=0.6))

    ax.set_xlim(-0.4, 10.4)
    ax.set_ylim(-2.3, 2.75)

    # right inset: L versus clearance-radius scale — real recomputation, convex
    ax2 = fig.add_subplot(gs[0, 1])
    # k below ~0.5 makes the path lift off cap 2 (construction invalid) — stay
    # inside the wrapped regime, where L(k) is the true taut length and convex
    ks = np.linspace(0.55, 1.55, 120)
    Ls = np.array([_taut_path(S, T, C1, k * R1, C2, k * R2)[1] for k in ks])
    ax2.plot(ks, Ls, color=GREEN, linewidth=2.5, zorder=4)
    # two dim tangent lines illustrating convexity (curve stays above tangents)
    for k0 in (0.75, 1.35):
        i = int(np.argmin(np.abs(ks - k0)))
        slope = np.gradient(Ls, ks)[i]
        kk = np.linspace(ks[i] - 0.38, ks[i] + 0.38, 2)
        ax2.plot(kk, Ls[i] + slope * (kk - ks[i]), color=DIM, linewidth=1.1,
                 alpha=0.75, zorder=3)
        ax2.plot(ks[i], Ls[i], marker="o", markersize=4.5, color=TEXT, zorder=5)
    ax2.set_xlabel("clearance radius  R", fontsize=12)
    ax2.set_ylabel("taut-path length  L(R)", fontsize=12)
    ax2.set_xticks([])   # schematic: no numeric ticks (no fabricated values)
    ax2.set_yticks([])
    for s in ("top", "right"):
        ax2.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax2.spines[s].set_color(GRIDLN)
    ax2.text(0.5, 1.02, "convex in the radii", transform=ax2.transAxes,
             color=DIM, fontsize=11.5, ha="center")

    fig.text(0.5, 0.015,
             r"Hessian = tangent-chord Laplacian $\succeq 0$",
             color=TEXT, fontsize=15, ha="center",
             bbox=dict(boxstyle="round,pad=0.45", facecolor=PANEL,
                       edgecolor=GRIDLN))
    return save(fig, "convex_taut.png")


# ---------------------------------------------------------------------------
# Figure 2 — gauntlet_verdicts.png : the honest 10-board gauntlet strip
# ---------------------------------------------------------------------------
def fig_gauntlet():
    INCOMPLETE_C = BLUE  # drawn at 40% alpha
    rows = [
        # name, layers, nets, verdict, bar color, alpha, hatch, in-bar detail
        ("omega",       2,  407, "UNRECORDED", DIM,          0.0, "///", "honesty debt H-1"),
        ("ecp5-mini",   4,  149, "UNDECIDED",  ORANGE,       0.9, None,  "92.6 % · 5 opens"),
        ("orangecrab",  6,  169, "TIMEOUT",    RED,          0.9, None,  "1500 s"),
        ("jetson-orin", 8,  799, "TIMEOUT",    RED,          0.9, None,  "1500 s"),
        ("virgo",       10, 1517, "UNDECIDED", ORANGE,       0.9, None,  "grid refused"),
        ("rdimm-ddr4",  12, 919, "INCOMPLETE", INCOMPLETE_C, 0.4, None,  ""),
        ("sodimm-ddr5", 12, 762, "UNDECIDED",  ORANGE,       0.9, None,  "grid refused"),
        ("lpddr4",      8,  670, "TIMEOUT",    RED,          0.9, None,  "1500 s"),
        ("zynq-dft",    8,  302, "INCOMPLETE", INCOMPLETE_C, 0.4, None,  ""),
        ("cnh",         4,  764, "ROUTED",     GREEN,        0.9, None,
         "100 % · 237 s · KiCad 0 unconnected"),
    ]

    fig, ax = plt.subplots(figsize=FIGSIZE)
    fig.subplots_adjust(left=0.185, right=0.975, top=0.865, bottom=0.105)
    n = len(rows)
    bh = 0.6  # 60% row height

    for i, (name, lay, nets, verdict, col, alpha, hatch, detail) in enumerate(rows):
        y = n - 1 - i
        if hatch:
            ax.barh(y, 1.0, height=bh, left=0, facecolor="none", edgecolor=DIM,
                    hatch=hatch, linewidth=1.0, alpha=0.55, zorder=2)
        else:
            ax.barh(y, 1.0, height=bh, left=0, facecolor=col, alpha=alpha,
                    edgecolor="none", zorder=2)
        # verdict word (bold) + detail inside the bar
        dark = "#10141A"
        vcol = dark if (not hatch and alpha > 0.5) else TEXT
        ax.text(0.015, y, verdict, va="center", ha="left", fontsize=13,
                fontweight="bold", color=vcol, zorder=4)
        if detail:
            dcol = dark if (not hatch and alpha > 0.5) else DIM
            ax.text(0.985, y, detail, va="center", ha="right", fontsize=12,
                    color=dcol, zorder=4)
        # left label: board name + layers/nets
        ax.text(-0.012, y + 0.10, name, va="bottom", ha="right", fontsize=13,
                color=TEXT, fontweight="bold", transform=ax.transData)
        ax.text(-0.012, y - 0.08, f"{lay} layers · {nets} nets", va="top",
                ha="right", fontsize=10.5, color=DIM)

    ax.set_xlim(0, 1)
    ax.set_ylim(-0.55, n - 0.45 + 0.9)
    ax.axis("off")

    # legend row, top right
    legend_items = [("ROUTED", GREEN, 0.9, None), ("UNDECIDED", ORANGE, 0.9, None),
                    ("TIMEOUT", RED, 0.9, None), ("INCOMPLETE", INCOMPLETE_C, 0.4, None),
                    ("UNRECORDED", "none", 1.0, "///")]
    x = 0.995
    for lab, col, a, h in reversed(legend_items):
        x -= 0.017 * len(lab) * 0.72 + 0.005
        ax.text(x + 0.004, n - 0.45 + 0.55, lab, fontsize=10.5, color=DIM,
                va="center", ha="left")
        x -= 0.030
        ax.add_patch(Rectangle((x, n - 0.45 + 0.42), 0.024, 0.26,
                               facecolor=(col if h is None else "none"),
                               alpha=(a if h is None else 1.0),
                               edgecolor=(DIM if h else "none"),
                               hatch=h, linewidth=0.8, clip_on=False))
        x -= 0.012

    fig.text(0.5, 0.028,
             "located 10/10 · parsed 10/10 · ROUTED 1/10 · fab-clean 0/10 — "
             "scored by our own rules",
             ha="center", fontsize=14, color=TEXT,
             bbox=dict(boxstyle="round,pad=0.4", facecolor=PANEL, edgecolor=GRIDLN))
    return save(fig, "gauntlet_verdicts.png")


# ---------------------------------------------------------------------------
# Figure 3 — speedup_honesty.png : the claim ladder under adversarial review
# ---------------------------------------------------------------------------
def fig_speedup():
    fig, ax = plt.subplots(figsize=FIGSIZE)
    fig.subplots_adjust(left=0.045, right=0.965, top=0.93, bottom=0.20)
    ax.set_xscale("log")
    ax.set_xlim(1, 500)
    ax.set_ylim(-0.7, 3.85)

    # dim decade gridlines
    for xv in (1, 10, 100):
        ax.axvline(xv, color=GRIDLN, linewidth=1.0, zorder=1)
    ax.set_xticks([1, 10, 100])
    ax.set_xticklabels(["1×", "10×", "100×"], fontsize=12, color=DIM)
    ax.set_yticks([])
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(GRIDLN)
    ax.set_xlabel("claimed / gated speedup (×)", fontsize=13, color=DIM)

    def band(x0, x1, y, col, label, sub, sub_col, strike=False):
        ax.add_patch(Rectangle((x0, y - 0.26), x1 - x0, 0.52, facecolor=col,
                               alpha=0.55, edgecolor=col, linewidth=1.6, zorder=3))
        ax.text(x0, y + 0.34, label, fontsize=13.5, color=col,
                fontweight="bold", ha="left", va="bottom", zorder=5)
        if strike:
            ax.plot([x0 * 0.82, x1 * 1.22], [y, y], color=RED, linewidth=3.0,
                    zorder=6, solid_capstyle="round")
            # stamp sits ON the band, over the strike line
            ax.text(np.sqrt(x0 * x1), y, sub, fontsize=12.5, color=RED,
                    fontweight="bold", ha="center", va="center", zorder=7,
                    bbox=dict(boxstyle="round,pad=0.32", facecolor=BG,
                              edgecolor=RED, linewidth=1.6))
        else:
            ax.text(np.sqrt(x0 * x1), y - 0.35, sub, fontsize=11.5, color=sub_col,
                    ha="center", va="top", zorder=5)

    # top to bottom rows at y = 3, 2, 1, 0
    band(100, 400, 3.0, RED, "100–400× — original claim",
         "RETRACTED by our own red-team", RED, strike=True)
    band(40, 120, 2.0, PURPLE, "40–120× — expected, Virgo-class",
         "PROVISIONAL (a model until measured)", PURPLE)
    # gate marker at 20 with arrow pointing right (>= 20x)
    y = 1.0
    ax.plot([20, 20], [y - 0.30, y + 0.30], color=GREEN, linewidth=3.2, zorder=4)
    ax.annotate("", xy=(34, y), xytext=(20, y),
                arrowprops=dict(arrowstyle="-|>", color=GREEN, lw=2.6), zorder=4)
    ax.text(20, y + 0.34, "≥ 20× — gate we must pass", fontsize=13.5,
            color=GREEN, fontweight="bold", ha="left", va="bottom")
    ax.text(20, y - 0.35, "guaranteed-by-gate", fontsize=11.5, color=GREEN,
            ha="left", va="top")
    band(4, 15, 0.0, BLUE,
         "4–6× end-to-end · 10–15× route() — bench scale, honest today",
         "", DIM)

    fig.text(0.5, 0.035,
             "Every claim survives an independent attack before it ships — "
             "GPU-ADVERSARY verdict: SOUND-WITH-AMENDMENTS (16 amendments applied).",
             ha="center", fontsize=12.5, color=TEXT,
             bbox=dict(boxstyle="round,pad=0.4", facecolor=PANEL, edgecolor=GRIDLN))
    return save(fig, "speedup_honesty.png")


# ---------------------------------------------------------------------------
# Figure 4 — fresnel_blob.png : the resolution wall, to scale
# ---------------------------------------------------------------------------
def fig_fresnel():
    fig, ax = plt.subplots(figsize=FIGSIZE)
    fig.subplots_adjust(left=0.03, right=0.98, top=0.97, bottom=0.10)
    ax.set_aspect("equal")

    cx, cy = 140.0, -5.0
    # (a) the Fresnel pixel: orange disk radius 106 km
    ax.add_patch(Circle((cx, cy), 106, facecolor=ORANGE, alpha=0.30,
                        edgecolor=ORANGE, linewidth=2.2, zorder=2))
    ax.annotate("one Fresnel “pixel” — $r_F$ ≈ 106 km\n"
                "(10 kHz sferic, 1500 km path)",
                xy=(cx + 106 * 0.5, cy + 106 * 0.866), xytext=(255, 118),
                fontsize=13, color=ORANGE, ha="left",
                arrowprops=dict(arrowstyle="-", color=ORANGE, lw=1.1, alpha=0.7))

    # (b) the hypersonic wake: small cyan ellipse, ~30 km long, near center
    ax.add_patch(Ellipse((cx + 12, cy + 18), 30, 7, angle=18, facecolor=CYAN,
                         alpha=0.85, edgecolor=CYAN, zorder=4))
    ax.annotate("hypersonic wake (20–40 km)",
                xy=(cx + 24, cy + 22), xytext=(255, 55), fontsize=13,
                color=CYAN, ha="left",
                arrowprops=dict(arrowstyle="-", color=CYAN, lw=1.1, alpha=0.8))

    # (c) red arrow, exactly 120 km long, inside the disk
    y_arrow = cy - 45
    ax.annotate("", xy=(cx + 60, y_arrow), xytext=(cx - 60, y_arrow),
                arrowprops=dict(arrowstyle="-|>", color=RED, lw=2.8,
                                mutation_scale=22), zorder=5)
    ax.annotate("Mach 6 travel in ONE refresh (~1 minute)\n≈ 120 km ≈ one full cell",
                xy=(cx + 45, y_arrow - 4), xytext=(255, -20), fontsize=13,
                color=RED, ha="left",
                arrowprops=dict(arrowstyle="-", color=RED, lw=1.1, alpha=0.7))

    # (d) dim 100 km scale bar
    ybar = -152
    ax.plot([10, 110], [ybar, ybar], color=DIM, linewidth=2.2,
            solid_capstyle="butt")
    for xv in (10, 110):
        ax.plot([xv, xv], [ybar - 4, ybar + 4], color=DIM, linewidth=1.6)
    ax.text(60, ybar + 8, "100 km", color=DIM, fontsize=12, ha="center")

    # corner formula
    ax.text(0.015, 0.965,
            r"$r_F = \sqrt{\lambda\, d_1 d_2/(d_1+d_2)}$   ·   λ(10 kHz) = 30 km",
            transform=ax.transAxes, fontsize=14, color=TEXT, ha="left", va="top",
            bbox=dict(boxstyle="round,pad=0.4", facecolor=PANEL, edgecolor=GRIDLN))

    # x-axis as the to-scale km ruler
    ax.set_xlim(-70, 470)
    ax.set_ylim(-175, 140)
    ax.set_yticks([])
    ax.set_xticks([0, 100, 200, 300])
    ax.set_xticklabels(["0 km", "100 km", "200 km", "300 km"], fontsize=11.5,
                       color=DIM)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(GRIDLN)
    ax.tick_params(axis="x", color=GRIDLN)

    fig.text(0.5, 0.015,
             "blobs and glimpses — never a shape, never a track "
             "(the wall the extension exists to dissolve)",
             ha="center", fontsize=13.5, color=TEXT,
             bbox=dict(boxstyle="round,pad=0.4", facecolor=PANEL, edgecolor=GRIDLN))
    return save(fig, "fresnel_blob.png")


# ---------------------------------------------------------------------------
# Figure 5 — tomo_mesh.png : crossing sferic paths over a voxel grid
# ---------------------------------------------------------------------------
def fig_tomo():
    rng = np.random.default_rng(42)
    fig, ax = plt.subplots(figsize=FIGSIZE)
    fig.subplots_adjust(left=0.035, right=0.975, top=0.95, bottom=0.06)
    W, H = 1500.0, 900.0
    ax.set_xlim(-40, W + 40)
    ax.set_ylim(-60, H + 60)
    ax.set_aspect("equal")
    ax.axis("off")

    # dim voxel grid
    for xv in np.arange(0, W + 1, 150):
        ax.plot([xv, xv], [0, H], color=GRIDLN, linewidth=0.6, zorder=1)
    for yv in np.arange(0, H + 1, 150):
        ax.plot([0, W], [yv, yv], color=GRIDLN, linewidth=0.6, zorder=1)
    ax.add_patch(Rectangle((0, 0), W, H, fill=False, edgecolor=GRIDLN,
                           linewidth=1.2, zorder=1))

    # 7 lightning strikes (yellow starbursts) at scattered edge positions
    strikes = [(60, 780), (380, 880), (940, 895), (1440, 810),
               (30, 260), (520, 15), (1180, 25)]
    for sx, sy in strikes:
        for a in np.linspace(0, np.pi, 6, endpoint=False):
            dx, dy = 22 * np.cos(a), 22 * np.sin(a)
            ax.plot([sx - dx, sx + dx], [sy - dy, sy + dy], color=YELLOW,
                    linewidth=1.5, zorder=5)
        ax.plot(sx, sy, marker="o", markersize=5, color=YELLOW, zorder=6)

    # 4 receiver nodes (cyan triangles) at other edges
    receivers = [(1470, 430), (900, 12), (150, 20), (1460, 100)]
    for rx, ry in receivers:
        ax.plot(rx, ry, marker="^", markersize=15, color=CYAN,
                markeredgecolor="#10141A", markeredgewidth=0.8, zorder=6)

    # rays: strikes -> receivers, dense crossing mesh (21 rays)
    ray_cols = [CYAN, BLUE, GREEN, ORANGE]
    rays, k = [], 0
    for si, (sx, sy) in enumerate(strikes):
        for ri, (rx, ry) in enumerate(receivers):
            if (si + ri) % 4 == 3:  # thin out to 21 of 28
                continue
            rays.append(((sx, sy), (rx, ry)))
            ax.plot([sx, rx], [sy, ry], color=ray_cols[k % 4], alpha=0.7,
                    linewidth=1.2, zorder=3)
            k += 1

    # the anomaly: red translucent blob where many rays cross — place it at the
    # densest crossing point of the actual rays (searched over the central region)
    def _n_near(px, py, rad=85.0):
        n = 0
        for (ax_, ay_), (bx_, by_) in rays:
            vx, vy = bx_ - ax_, by_ - ay_
            t = np.clip(((px - ax_) * vx + (py - ay_) * vy) / (vx * vx + vy * vy),
                        0, 1)
            if np.hypot(px - (ax_ + t * vx), py - (ay_ + t * vy)) < rad:
                n += 1
        return n
    best, bx, by = -1, 0, 0
    for px in np.arange(350, 1200, 25):
        for py in np.arange(280, 640, 25):
            n = _n_near(px, py)
            if n > best:
                best, bx, by = n, px, py
    ax.add_patch(Ellipse((bx, by), 190, 150, angle=-18, facecolor=RED,
                         alpha=0.30, edgecolor=RED, linewidth=1.8, zorder=2.5))
    ax.annotate("moving electron-density anomaly (the wake)",
                xy=(bx + 70, by + 45), xytext=(1000, 660), fontsize=13.5,
                color=RED, ha="left", zorder=8,
                bbox=dict(boxstyle="round,pad=0.32", facecolor=BG, alpha=0.85,
                          edgecolor="none"),
                arrowprops=dict(arrowstyle="-|>", color=RED, lw=1.4))

    # annotations
    ax.text(35, 862, "every strike geolocated (WWLLN / GLD360)\n"
                     "⇒ known source, known time",
            fontsize=12.5, color=YELLOW, ha="left", va="top", zorder=7,
            bbox=dict(boxstyle="round,pad=0.35", facecolor=BG, alpha=0.85,
                      edgecolor=GRIDLN))
    ax.text(W - 20, -48,
            "many strikes × many receivers = an ever-refreshing mesh — "
            "invert  $m = A\\,x$",
            fontsize=13, color=TEXT, ha="right", va="top", zorder=7,
            bbox=dict(boxstyle="round,pad=0.35", facecolor=PANEL,
                      edgecolor=GRIDLN))
    return save(fig, "tomo_mesh.png")


if __name__ == "__main__":
    print("generating blueprint figures ->", OUT)
    fig_convex_taut()
    fig_gauntlet()
    fig_speedup()
    fig_fresnel()
    fig_tomo()
    print("done.")
