#!/usr/bin/env python3
"""Extra figures: sferic waveform+spectrum, blob-vs-voxel resolution comparison."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BG = "#0b0e13"; PANEL = "#0e131b"; TXT = "#e8edf4"; DIM = "#8b97a7"
def style(ax):
    ax.set_facecolor(PANEL)
    for sp in ax.spines.values(): sp.set_color("#2a3340")
    ax.tick_params(colors=DIM, labelsize=9)
    ax.xaxis.label.set_color(DIM); ax.yaxis.label.set_color(DIM)
    ax.title.set_color(TXT)

# ---- 1. sferic waveform + spectrum ----
fig, (a1, a2) = plt.subplots(1, 2, figsize=(12, 4.2), dpi=150)
fig.patch.set_facecolor(BG)
t = np.linspace(0, 3.0, 4000)  # ms
wave = (np.exp(-t/0.7) * np.sin(2*np.pi*8*t*(1+0.25*np.exp(-t/0.4)))
        + 0.25*np.exp(-t/1.6)*np.sin(2*np.pi*3.2*t + 1.2))
wave += 0.02*np.random.default_rng(3).standard_normal(t.size)
a1.plot(t, wave, color="#ffd166", lw=1.1)
a1.set_title("A sferic: the radio pulse of one lightning stroke", fontsize=12, fontfamily="Segoe UI")
a1.set_xlabel("time (ms)"); a1.set_ylabel("field amplitude"); style(a1)
f = np.linspace(1, 30, 500)
spec = (f/9)**2 * np.exp(-((f-9.5)/6.5)**2) + 0.05
a2.fill_between(f, spec, color="#40d7ff", alpha=0.35)
a2.plot(f, spec, color="#40d7ff", lw=1.6)
a2.axvline(10, color="#ffd166", lw=1.2, ls="--")
a2.text(10.4, spec.max()*0.92, "peak ≈ 10 kHz → λ = 30 km", color="#ffd166", fontsize=10, fontfamily="Segoe UI")
a2.set_title("Its energy peaks in VLF — the waveguide band", fontsize=12, fontfamily="Segoe UI")
a2.set_xlabel("frequency (kHz)"); a2.set_ylabel("spectral power"); style(a2)
fig.tight_layout()
fig.savefig("sferic.png", facecolor=BG, bbox_inches="tight"); plt.close(fig)
print("WROTE sferic.png")

# ---- 2. blobs vs voxels ----
fig, (a1, a2) = plt.subplots(1, 2, figsize=(12, 5.2), dpi=150)
fig.patch.set_facecolor(BG)
rng = np.random.default_rng(7)
X, Y = np.meshgrid(np.linspace(0, 1000, 240), np.linspace(0, 600, 150))
truth_x, truth_y = 620, 300
# left: line-integral blob — huge smeared gaussian + streaks
blob = 1.0*np.exp(-(((X-truth_x)/190)**2 + ((Y-truth_y)/130)**2))
for _ in range(7):
    x0, y0, ang = rng.uniform(0,1000), rng.uniform(0,600), rng.uniform(0, np.pi)
    d = np.abs(np.cos(ang)*(Y-y0) - np.sin(ang)*(X-x0))
    blob += 0.16*np.exp(-(d/38)**2)
blob += 0.10*rng.standard_normal(X.shape)
a1.imshow(blob, extent=(0,1000,0,600), origin="lower", cmap="inferno", aspect="auto")
a1.set_title("TODAY — linear tomography: ~100–300 km blobs\n(line integrals have no depth)  [ESTABLISHED limit]",
             fontsize=11.5, fontfamily="Segoe UI")
circ = plt.Circle((truth_x, truth_y), 106, fill=False, color="#40d7ff", lw=1.4, ls="--")
a1.add_patch(circ)
a1.text(truth_x, 175, "one Fresnel-zone 'pixel' (r ≈ 106 km)", color="#40d7ff",
        fontsize=9.5, ha="center", fontfamily="Segoe UI")
a1.set_xlabel("km"); a1.set_ylabel("km"); style(a1)
# right: voxel samples at crossings —