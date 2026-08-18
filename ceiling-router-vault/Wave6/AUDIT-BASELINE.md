# Capability audit baseline (2026-07-17, 6-agent code audit, file:line verified)

Status against the human-PCB-designer capability list. This is the ground truth W6-CAP designs against.

## YES (implemented + verify-gated)
- Impedance→width windows: z_mohm = Z0 target, Wheeler fits (microstrip/stripline/diff), stackup eps_r used; enforced as per-(net,layer) width boxes (`WidthOutOfBox`). physics/compile.rs:190-296,487-495.
- Thermal/current width floor: IPC-2221-form from i_ua + dt_mk_max, ±15% band, verify-gated, Level −1 certs. compile.rs:105-114,320-337.
- Diff pairs: (w,gap) from coupled Z fit; single-virtual-net symmetric routing; serpentine skew fix; skew independently re-measured (PairSkew). realize/pairs.rs, verify/lib.rs:1590-1626.
- Pad-entry aprons: stepped tapers to entry_w_nm + teardrops, verify-gated both sides. realize/aprons.rs.
- Keepouts (tracks/vias per layer) hard-enforced; edge clearance (wall_clearance_nm) verify-gated vs Edge.Cuts outline.
- PathFinder-style negotiation (present+history pricing, exact i128 acceptance); deterministic orderings.
- Differentiators: route-or-certify Farkas certs + RepairMenu; exact verification; byte-determinism (CPU==GPU test-enforced); honest UNDECIDED.

## PARTIAL (exists, limited/steering-only)
- Crosstalk: kernel cost field, rank-only, never verify-gated, no spacing/run-length rules. router/xtalk.rs.
- Via rationing: priced (via_cost_nm 2mm-eq + cost_milli + provisional M-VIA-CHARGE); --via-opt = position refinement only.
- Blind/buried spans: catalog-driven, e2e proven (buried4l); but catalog from sidecar not KiCad rules; no microvia/HDI/backdrill.
- Steiner: exact Dreyfus–Wagner ≤6 groups, approx above; junctions flag = verify-gated Y-geometry. No pin-order control.
- --master: pricing/seeding aid + BnP **certified lower bounds**; never selects final routes.

## NO (grep-verified absent)
Return paths/plane awareness (ref_plane_layer reserved-unenforced; zones ignored-but-preserved D-054/D-056);
layer assignment policy; delay-vs-length (all geometric nm; no eps_eff, no via-barrel delay); DDR/matched
groups (match_group + length_nm_max reserved-unenforced!); pin swap; placement nudge; decoupling/loop
inductance; IR drop/planes/star/Kelvin; guard traces; creepage/HV/isolation; thermal vias/relief; flex/bend;
3D/height; EMC/ESD/loop area; fiber weave; back-drill; panelization; ICT/test points; redundancy separation;
copper balance/warpage/tombstoning; acid traps/mask dams/drill aspect (annular ring implicit via catalog only).

## Score: ~9 yes / ~5 partial / ~25 no.
Reserved-schema hooks that anticipate wave 6: ref_plane_layer, match_group, length_nm_max, loss_db_budget_milli
(all "acknowledged, never enforced in v1", physics/compile.rs:403-416).
