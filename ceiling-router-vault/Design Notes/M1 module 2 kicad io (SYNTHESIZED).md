# M1 module 2 kicad io (SYNTHESIZED)

#M1 #law-numerics #law-checker #law-traceability #law-stopping

Date: 2026-07-11. Judge/synthesis of the three independent M1 proposals; the panel verdict, scoring, and D-numbering plan live in [[Design Notes/M1 module 1 exact kernel (SYNTHESIZED)]] §0 — this note is the module-2 half of the same synthesis. Sources read in full: the 462-line directive, `launch-prompt.txt`, [[Home]], [[Reference/Agent Protocol]], [[Design Notes/M0 skeleton design (SYNTHESIZED)]], and all three M1 proposals. Module-2 spine = kicad-io-first (strongest §4.5/§6.2/Appendix-G fidelity), with test-program-first's structural grafts (warnings-as-data, fixture design, in-test EOL variants) and exact-kernel-first's centering/scope rulings.

**Builder's blueprint** (§15.2 test; copy to repo `docs/design/m1-kicad-io.md` at build start). Every open question is RESOLVED here. DESIGN ONLY until the M0 gate is green.

## 0. Scope, gates, dependencies

Module 2 (§4.5, §6.2, §3.3, Appendix G; override 2) in `ceiling-io-kicad`. Gates: **T-INGEST-MINI, T-ROUNDTRIP, T-INGEST-FUZZ** green; mini fixture committed as a string in the test file.

Dependencies: (a) M0 facts — io-kicad is **checker-visible** (D-005/D-006: internal deps {core} only; `ceiling-run` is structurally out of reach — this drives §8 and §6); `.gitattributes` marks `*.kicad_pcb -text` (D-036); `Fail::Input` shell (D-008); stub/no-fake-signature rule (D-038). (b) Module-1 facts — D-041 (2^29 gate + centering, this note implements the ingest side), `dist2_ps_cmp`/`dist2_pp`/`orient`/`seg_intersects` incl. `Overlap` (D-042/D-043) for outline and pad verification. (c) New module file `core::decimal` (D-049) — additive to the M0 tree, recorded.

## 1. Pass-through AST + emission — D-046

**Span-tree over immutable bytes; emission is a splice, never a re-serialization.**

```rust
pub struct PassthroughDoc {
    bytes: Arc<[u8]>,            // the file verbatim, BOM and all
    root: SExpr,                 // span tree
    insert_at: usize,            // byte offset of the root list's closing ')'
    eol: EolStyle,               // Lf | CrLf — detected once; used ONLY for appended text
}
pub struct SExpr { kind: SExprKind, span: Span }          // Span { start: u32, end: u32 }, token-exact
pub enum SExprKind { List(Vec<SExpr>), Atom(AtomKind) }   // AtomKind: Bare | Quoted (raw span kept)
pub struct EditPlan { insertions: Vec<(usize, Vec<u8>)>, excisions: Vec<Span> }  // sorted, non-overlapping
```

- Inter-token trivia (whitespace, newlines, BOM, encoding quirks) is **never modeled** — it lives only in `bytes` and is never rewritten. Default plan: ONE insertion at `insert_at`. Strip mode (§4.5 "--respect-existing off → strip with WARNING") is the one forced non-append edit: **excision of the exact recorded spans** (plus leading whitespace runs), tested byte-exactly. Byte fidelity of everything untouched holds **by construction** — the CRLF/BOM/unknown-token round-trip bug class cannot exist.
- Atoms decode **on demand, only when consumed** (`as_str`, `as_decimal_nm`, `as_int`). Malformed content in unconsumed tokens cannot fail ingest (T-INGEST-FUZZ leans on this locality). Non-UTF8 in pass-through regions survives byte-identical; in consumed tokens → InputError.
- Parser: **iterative with an explicit stack** (the directive's "60-line recursive tokenizer" is a size hint, not a stack mandate); `SEXPR_DEPTH_MAX = 64` → InputError (tolerance entry; safe direction: too-low rejects exotic-but-valid nesting cleanly — raise by D-entry; never a stack/memory hazard; real boards nest ≤ ~12). Tokenizer: single-pass state machine, every token span-carrying. Root must be `(kicad_pcb …)` → else InputError naming the nearest supported alternative.

## 2. Numbers — D-049 (`core::decimal`)

- **Exact decimal mm→nm; no f64 anywhere on the ingest value path** (Law 3). sign/int/frac digits → i128 accumulate → scale 10^(6−k). Values feed the D-041 span check + centering, then the 2^29 gate.
- **>6 fractional digits → InputError** with the token, offset, and "nearest supported alternative: quantize to 1 nm". RULING (overrules test-program-first's round-half-even): no clause authorizes rounding; a bidirectional coordinate rounding has **no safe direction**, and "a tolerance with no safe direction is a design bug" (§7.3) — InputError's direction is trivially safe. KiCad's own writers are nm-exact, so conformant files are unaffected. Reopen only with field evidence via an explicit sanctioned-rounding D-entry.
- Scientific notation, hex, inf/nan in consumed numerics → InputError. i64 parse overflow → InputError.
- **Zero-length primitives** (gr_line with a==b, degenerate copper) → dropped with a counted warning-datum (§8); rationale: they carry no geometry, rejecting a whole board over export lint is product-hostile; the degradation is surfaced, D-entry-authorized.
- Non-coordinate decimals: `eps_r`/`loss_tangent` parse as exact decimals → converted to f64 at the model boundary (consumers are float-side physics fits per §7.1; conversion is deterministic round-to-nearest). `roundrect_rratio` stays an exact rational (num/den) and feeds integer radius arithmetic (§6).
- Emit direction: nm → mm string in pure integer arithmetic (int part = n/10^6, |n|%10^6 zero-trimmed, no trailing dot, deterministic); `t_decimal_exact` asserts nm→string→nm identity.
- Homed in `core::decimal` because DSN `(resolution/unit)`, Gerber FS/MO, and Excellon INCH/METRIC all reduce to the same exact scaled-decimal codec (checker-visible, shared seam).

## 3. Centering at ingest (io side of D-041)

Raw bbox over all **consumed** coordinates; if any |coord| > 2^29 and per-axis span ≤ 2^30: translate all consumed model coordinates by the negated bbox center (exact ints; center rounded half-even), record `centering_offset: (Nm, Nm)` in provenance; span > 2^30 → InputError. Emission adds the offset back to every appended primitive (exact) — pass-through bytes are untouched by construction, so only appended geometry transforms. Re-ingest stability: appended copper lies inside the board, so the re-derived bbox and offset are identical → model equality holds (documented invariant, tested). `run_id`/board hash are over raw bytes (M0 D-011) — unaffected.

## 4. Version gate and scope rulings — D-056

- `(version N)` accepted **20221018 ..= 20240108** (§4.5 letter). Else InputError naming the found version and nearest supported. **§1.3 ("KiCad 7/8/9") vs §4.5 conflict: RESOLVED per §0.4** — the more specific clause (§4.5) wins; the conflict is REPORTED (session note + Dave batch). KiCad 9 (2025xxxxx) widening is an M8 item **gated on a validated KiCad-9 golden sample**; pre-widening is exactly R6 drift.
- **gr_circle on Edge.Cuts → InputError** ("nearest supported: polygonal outline of gr_line/gr_arc/gr_rect") — §4.5's consumed list is exhaustive; round boards become an M8 widening candidate alongside KiCad 9. RESOLVED (test-program-first's open question).
- **Copper pour zones** (zone without keepout): NOT consumed per §4.5 — preserved byte-identically, ignored by the model, surfaced as a counted warning-datum + report assumption line ("zones are repoured after routing" — the ecosystem convention). RESOLVED against pours-as-obstacles: a full-board GND pour as obstacle makes every instance infeasible — wrong-conservative, product-dead. Reopening hook: reserved `--respect-zones` note (M8 candidate).

## 5. Extraction contract (Appendix G, line by line — this is T-INGEST-MINI's spec)

1. **Stackup**: copper layer thicknesses, dielectric height, eps_r, loss_tangent — the five FEAS-1 numbers typed-pinned; loss_tangent parsed/stored/reserved (loss_db_budget). Absent stackup → `io-kicad::defaults` table (1.6 mm FR4 core eps_r 4.5, 35 µm outer copper, IPC-reference provenance comments) + warning-datum(§4.5) + report assumption.
2. **Layers**: copper only, mapped by file ordinal top→bottom (0 = F.Cu); full name→id table retained for `(layer …)` references; Edge.Cuts/Cmts.User recognized, not modeled; unknown layer name in a consumed context → InputError.
3. **Nets**: `(net N "name")`; net 0 "" = unconnected, never routed. Netclass→VClass: hook `apply_netmap(nets, BTreeMap<String, VClass>)` frozen now; YAML parse + dep land with the consumer (M2 Stage 0); absent map → all default class + warning-datum (§4.5).
4. **Pads**: shapes rect|roundrect|circle|oval; others → InputError naming the supported set. **Placement pinned**: absolute center = `footprint.at + R(footprint.rot) · pad.at.xy`; the pad's stored angle is its **absolute** orientation (KiCad folds footprint rotation in — the known format quirk); coordinates stay in the file's y-down frame, **no axis flip**; matrix pinned: `(dx,dy) → (dx·cosθ + dy·sinθ, −dx·sinθ + dy·cosθ)`. 90°-multiples are exact integer swaps (no float). Each pad = terminal of its own net (`*.Cu` → all copper) AND PadObstacle for every foreign net. **Mandatory M1 step**: cross-check the convention against a real KiCad-generated rotated board before M2 consumes pads; on mismatch, Q20 procedure (verify independently → D-entry updating pin + test data). The mini fixture's rotated footprint breaks typed equality on any composition mistake.
5. **Keepouts**: `(zone (keepout …))` + rule areas → hard track obstacle on named layers AND via-span exclusion for every span touching them; polygon pts exact-decimal → Pt verbatim.
6. **Edge.Cuts** → outline assembly (§7).
7. **Existing copper**: `(segment)/(via)` always parsed (typed list + spans recorded); policy applied by the **pipeline** (--respect-existing → obstacles; default → strip via EditPlan excision + warning-datum); io-kicad supplies mechanism, not policy.
8. **Everything else** (gr_text, properties, unknown tokens) — pass-through byte-identical; T-ROUNDTRIP asserts the diff touches only appended content.

## 6. Pads → dual polygons; directed rounding — D-055 + D-047 (Law-3 review: PASS)

- **Obstacle (foreign nets): must CONTAIN the true pad.** Per curved boundary arc of radius r: circumscribed regular 16-gon fan, vertex radius `(r + INGEST_ROUND_GUARD_NM)/cos(π/16)`, deterministic phase (edge-midpoint tangency at angle 0 relative to the shape axis); vertices computed in f64, **rounded per-coordinate away from the arc center** (distance to center is nondecreasing under away-rounding — proven per-coordinate). Roundrect straight edges offset outward by the guard in exact rational→int arithmetic (rratio·min(w,h) rounded **up**); oval = stadium analogously; circle = full 16-gon; rect = exact polygon (no rounding path).
- **Terminal (own net): must be CONTAINED in the true pad** (connections land on real copper). Inscribed 16-gon, vertex radius r − guard, rounded toward center; rratio rounded **down**.
- **Exact post-verification at construction** (not only in tests): convex polygon ⊇ disk(c, r) ⟺ c inside (orient signs) ∧ every edge `dist2_ps_cmp(c, edge, r²) != Less`; roundrect containment decomposes into per-corner disk checks + the core rectangle's 4 vertices inside (orient). Terminal side: every vertex in-disk (`dist2_pp ≤ r²`) / in rect-body ∪ corner-disks. Verification failure → widen/shrink one step, retry once; second failure → InternalError (should be unreachable).
- **Guard lemma** (`INGEST_ROUND_GUARD_NM = 2`, new tolerance entry; safe direction: obstacles only grow, terminals only shrink): arbitrary-angle rotation snaps the pad center by ≤ √2/2 ≈ 0.71 nm; per-coordinate rounding contributes ≤ ~1.2 nm of edge-tangency dip; 2 > 0.71 + 1.2, and the **exact post-verification makes guard tightness non-load-bearing** (a guard failure is InternalError, never wrong output). Containment against the true (irrational-center) pad: polygon ⊇ disk(c_snapped, r + guard) ∧ |c_true − c_snapped| ≤ 0.71 < guard — ships as a doc comment.
- **D-047 ruling (the panel's Law-3 question, decided)**: ingest directed rounding is a **sanctioned, narrowly-scoped float→int construction distinct from §7.2 snap** — different invariant (geometric containment, not row-feasibility re-verification), licensed by §6.2's direction rule ("obstacle polygons must CONTAIN the true pad; enlargement is safe, shrinkage is a bug" — stated twice; the isolated "snapped inward" phrase is a slip, resolved in the CONTAIN direction). It cannot ride `run::snap` because pad construction must live in the checker's closure (M0 crate-graph fact). Admissibility under Law 3 = (a) the float only proposes, (b) directional rounding with guard, (c) an exact test disposes. Conservative discipline honored: recorded as a D-entry reviewed against Law 3 (this judge's review; both readings of §7.1 are satisfied). Mechanism: private `round_out_from(center)` / `round_in_toward(center)` helpers, the ONLY functions under the scoped `LINT-ALLOW(snap-policy): §6.2 direction rule` entry.

## 7. Outline chaining — D-048

1. Collect Edge.Cuts gr_line/gr_arc/gr_rect (rect → 4 lines).
2. **Cluster endpoints**: grid hash (cell = TOL_OUTLINE_NM) for candidates, union-find merge iff exact `dist2_pp ≤ TOL_OUTLINE_NM²`; representative = **lexicographically smallest member point** (deterministic; no invented coordinates — overrules centroid averaging); per-vertex snap distances recorded in provenance.
3. **Degree check**: every representative touches exactly 2 primitive endpoints. Degree 1 → InputError "open outline, gap at (x, y)" naming both dangling endpoints + gap distance in mm (§4.5 letter). Degree ≥ 3 → InputError naming the junction (covers the ≥2-candidates-in-tolerance ambiguity — the union-find makes it a degree violation).
4. Chain rings; exact i128 shoelace; largest |area| = outer ring, oriented CCW; holes CW (§4.1).
5. **Arcs**: polygonized in the internal model at sagitta ≤ TOL_SAG_NM (second Consumed-by line added to §7.3's entry) under the closed invariant: **polygonized free space ⊆ true free space** — chord-side-safe arcs take vertices on the arc; where the chord would add free space (concave outer pieces, hole bulges) vertices offset radially to the safe side by the ceil'd sagitta. Per-arc direction is derived from the invariant, not case-enumerated (Law-4 style); tests verify by exact sampling. File bytes keep the true arc verbatim — no fidelity loss where it matters. Wall clearances (≥0.2 mm) dwarf the ≤0.5 µm debit.
6. **Simplicity**: exact `seg_intersects` all pairs — adjacent ring segments may Touch at the shared endpoint only; any Cross/**Overlap**/non-adjacent Touch → InputError with both offsets (Overlap is why D-043 exists: a collinear backtrack spike between adjacent segments is illegal and 3-variant classification would have blessed it).
7. No Edge.Cuts at all → InputError ("no board outline found; nearest supported: closed Edge.Cuts ring").

## 8. Warnings-as-data — D-054; InputError anatomy

io-kicad is inside the checker's import closure → it **cannot** call `run::log` (Law 2 as a Cargo fact). Every §4.5 WARNING mandate (absent stackup, absent netmap, stripped copper, ignored pours, dropped zero-length primitives) returns as data:

```rust
pub struct Degradation { pub clause: &'static str, pub message: String, pub count: u32 }
// BoardBundle.warnings: Vec<Degradation>
```

The CLI pipeline is the sole logger (`run::log::warn_degraded(clause, …)` per event); the checker re-ingests the same file and ignores warnings. `t_warnings_as_data` asserts every degraded path yields its clause-carrying datum. (This graft fixes exact-kernel-first's `warn_degraded`-from-io closure violation.)

```rust
InputError { path: PathBuf, byte_offset: u64, line: u32, col: u32,
             excerpt: String,            // exactly two lines: offending line + next (prev if last), lossy-UTF8, caret at col
             token: Option<String>, nearest_supported: String, dialect: Dialect }
```

Extends M0's `Fail::Input` additively. Every ingest error carries all fields; fuzz asserts offset ≤ len, non-empty excerpt, non-empty nearest_supported.

## 9. Emission and provenance — D-053

`emit_bytes(&BoardBundle, &Routing, &EmitPolicy) -> Result<Vec<u8>, Fail>` (pure — testable, no IO); thin `emit(bundle, routing, out: &Path)` wrapper preserves the E.2 row. `EmitPolicy { strip_existing: bool, provenance: Option<ProvenanceLine> }`. Appended block (deterministic order: net id, then routing primitive order), un-centered per §3, formatted per §2:
- `(segment (start …) (end …) (width …) (layer "…") (net N))` — M1 handles Seg + via primitives; arc discretization at TOL_SAG_NM is the realizer's M5 job.
- `(via (at …) (size …) (drill …) (layers "…" "…") (net N))`.
- **Provenance (RULING — the panel split three ways)**: one appended `(gr_text "ceiling-router <ver> run <run_id> board <hash> appended <k>seg <m>via [offset <dx> <dy>]" (at <corner>) (layer "Cmts.User") (effects …))` — kicad_pcb has **no comment production**, so §6.2's "provenance comment block" is honored in the format's own annotation idiom: grammar-legal across the window, DRC-inert, KiCad-loadable. PLUS a sidecar `<out>.provenance.json` (run_id, source hash, dialect version, flag echo, centering offset, warnings) written by the **CLI** via `run::artifacts` (io-kicad stays run-free). Sidecar-only fallback pre-recorded if the kicad-cli smoke test (first Part-IX contact) shows gr_text intolerance. Adapting the letter beats dropping it (sidecar-only) and beats corrupting the file (invented tokens).
- Empty routing + no provenance → **byte-identical output** (T-ROUNDTRIP's identity case). Appended text uses the detected EOL; reparses under both window-endpoint versions (tested).

## 10. Format seams (interfaces only) — D-050

In `ceiling-formats` (bodies stay `Unknown(…)` per M0 stub law); **module-fn convention over trait objects** (formats are compiled-in and asymmetric; a trait can be extracted later without breaking module fns):

```rust
pub enum Dialect { KicadPcb { version: u32 }, SpecctraDsn, SpecctraSes, GerberX2, Excellon, EagleBrd }
pub struct IngestBundle { pub board: Board, pub nets: Vec<Net>, pub existing: ExistingCopper,
                          pub warnings: Vec<Degradation> }          // NO ast/SourceDoc field: pass-through is KiCad-only
pub struct ExportFile { pub name: String, pub bytes: Vec<u8> }
// per-format fns (each module also exposes sniff(head: &[u8]) -> bool for CLI dispatch):
dsn::ingest(bytes, path) -> Result<IngestBundle, Fail>;   dsn::export_board(&Board, &[Net]) -> Result<Vec<u8>, Fail>;
ses::ingest_routing(bytes, path) -> Result<RoutingImport, Fail>;   ses::export(&Board, &Routing) -> Result<Vec<u8>, Fail>;
gerber_x2::export(&Board, &Routing) -> Result<Vec<ExportFile>, Fail>;   excellon::export(..) -> Result<Vec<ExportFile>, Fail>;
eagle::ingest(bytes, path) -> Result<IngestBundle, Fail>;
```

- All four DSN/SES directions are frozen: Part IX needs DSN-out + SES-in (FreeRouting loop); override 2 names DSN-in + SES-out (interop). SES emission is a **fresh session document**, never an edited DSN (asymmetry recorded).
- Shared substrate landed at M1 for later formats: `core::decimal`, the span tokenizer core, the per-dialect InputError anatomy.
- Per D-026, non-KiCad ingest emits the canonical KiCad snapshot board-of-record → **`io-kicad::compose::write_board(&Board, &[Net]) -> Vec<u8>`** (canonical full-file writer, DISTINCT from pass-through emission) — signature reserved at M1, implemented when the first consumer arrives (fixture generators, M2/M3).
- The generic seam carries no pass-through payload (Eagle/DSN are never re-emitted as themselves; the snapshot is the board-of-record) — rejects the dialect-opaque SourceDoc as speculative.
- Netmap/rules YAML: deferred to M2 with the `apply_netmap` hook (§5.3).

## 11. The mini fixture (pinned spec)

`const MINI_KICAD_PCB: &str = r##"…"##;` **in the test file** (§6.2 letter), re-exported via testkit; ALSO written to `crates/fixtures/data/mini.kicad_pcb` with a meta-test asserting file bytes == embedded string (RESOLVES the string-vs-disk question: both, byte-equated; the disk copy serves GUI/demo/manual-KiCad checks). Committed LF; **CRLF/BOM/mixed-EOL variants are constructed in-test by byte transformation, never committed** (a committed-CRLF `.rs` fights `.gitattributes`).

Content spec (exact text authored at implementation to satisfy these pins): `(version 20240108)`; `(general (thickness 1.6))`; layers 0 F.Cu / 31 B.Cu + Edge.Cuts + Cmts.User + F.SilkS; full Appendix-G stackup (0.035 / core 0.8 FR4 eps_r 4.5 loss_tangent 0.02 / 0.035); nets 0 "", 1 "N1", 2 "N2_µ" (non-ASCII exercises UTF-8 spans); board ~10×10 mm near (100, 100) mm (realistic off-origin, below the centering threshold); outline = 3 gr_lines + 1 gr_arc corner with **one junction deliberately 500 nm mismatched**; footprint A `(at … 90)` with roundrect pad `(at -1.75 0.25 90)` (rratio 0.25, the Appendix-G rotation pin) + circle pad; footprint B unrotated with rect pad + **thru-hole oval pad at 45° on `*.Cu`** (both-layer obstacle + arbitrary-angle guard path); nets assigned so terminal AND foreign-obstacle extraction are both visible; one keepout zone (tracks+vias not_allowed) on F.Cu; one `(gr_text "Ω µm" …)` on F.SilkS and one invented `(x_ceiling_unknown 42 "x")` — pass-through witnesses. Clean mini must load in real KiCad (verified manually once; noted in the test).

## 12. Complete test list (write before implementation, §0.3)

- **T-INGEST-MINI (`t_ingest_mini`)** — typed equality against hand-written expected structure: the five stackup numbers (35000 nm, 800000 nm, 4.5, 0.02, 35000 nm); layer map; net table incl. "N2_µ"; keepout polygon exact vertices + via-span exclusion on F.Cu-touching spans; outline rings (snapped junction = lexicographic-smallest representative; arc polygonization vertex count + vertices hand-derived; CCW outer); **rect pad's 4 corners fully hand-computed under footprint-rot-90 composition** (literal ints — any order mistake breaks equality); roundrect/circle/oval pads asserted by the **exact containment properties** (obstacle ⊇ true pad ⊇ terminal via `dist2_ps_cmp`/`dist2_pp`, convexity via orient) where literal vertices are irrational; thru-hole pad appears as obstacle on BOTH layers; pads are terminals for own net, obstacles for others; version accepted; zero warnings on the clean fixture.
- **T-ROUNDTRIP (`t_roundtrip`)** — on LF, CRLF, BOM, and mixed-EOL in-test variants: (1) parse → emit(empty routing, no provenance) **byte-identical**; (2) with 2 segments + 1 via + provenance: output == `f[..insert_at] + block + f[insert_at..]` (prefix AND suffix byte-compared — Appendix G's "diff touches only appended" made literal); block EOL matches variant; (3) re-ingest emitted file → model equality on all non-copper content; appended copper reparses nm-identical; (4) emit-again idempotence; (5) strip-mode variant with pre-existing copper: diff = insertion + exactly the recorded excised spans, byte-exact; (6) **checker re-run half explicitly deferred to M6** (checker is an M0 stub): `// M6: checker gate attaches here (§4.5)` marker + traceability row "landed-partial, completes M6". RULING: this satisfies the M1 gate wording; the deferral is recorded, visible, and owned.
- **T-INGEST-FUZZ (`t_ingest_fuzz`)** — proptest, persistence committed; universal property: **Ok or Fail::Input, never a panic**; every InputError has in-bounds offset + two-line excerpt + nearest_supported. Generators: G1 random deletion of 1–10 tokens from mini (§6.2 letter; success is legal); G2 random byte mutations/truncations incl. invalid UTF-8 (pass-through regions → success + byte fidelity; consumed tokens → InputError); G3 structural — paren imbalance, truncation, duplicated subtrees, nesting to 10^5 (must hit SEXPR_DEPTH_MAX InputError, never stack overflow); G4 valid-by-construction random boards (rect outlines, 0–8 pads, 0–2 keepouts) → must parse AND satisfy the pad-containment invariant + outline simplicity (doubles as seed corpus for the M2/M3 fixture generators).
- **`t_outline_chain`** — 500 nm gap chains (representative = lexicographic-smallest); 1001 nm gap → InputError containing both gap coordinates + distance; degree-3 junction → InputError; two-ring board → outer/hole orientation; arc polygonization free-space-⊆ invariant by exact sampling; figure-eight → InputError; collinear-spike adjacent Overlap → InputError (the D-043 case).
- **`t_pad_containment`** — randomized shapes/sizes/rratios/rotations (incl. arbitrary angles): obstacle ⊇ true pad ⊇ terminal, exact, via the §6 decompositions; 90° path produces exact integer polygons; guard-failure injection → InternalError (unreachable in practice).
- **`t_centering`** — far-origin variant of mini constructed in-test (coordinates shifted +600 mm by decimal rewriting): parses with recorded offset; model equality with near-origin parse modulo offset; emission restores raw-frame coordinates byte-consistently; re-ingest of emitted file derives the identical offset; span > 2^30 → InputError.
- **`t_decimal_exact`** — mm↔nm identity incl. negatives/bare ints; 7 fraction digits → InputError; scientific notation → InputError; i64 overflow → InputError; guard violation (post-centering) → InputError.
- **`t_version_gate`** — 20221017 and 20250101 rejected naming version + range; both endpoints accepted; missing version rejected.
- **`t_emit_format`** — nm→mm formatting exact/trimmed/deterministic; appended block reparses under both window-endpoint versions; provenance gr_text lands on Cmts.User; no-provenance mode emits none.
- **`t_respect_existing`** — policy matrix: obstacles mode (typed ExistingCopper); strip mode (excisions + warning-datum "§4.5").
- **`t_warnings_as_data`**, **`t_input_error_shape`**, **`t_sexpr_depth`**, **`t_keepout_zone`**, **`t_stackup_defaults`**, **`t_netmap_absent`**, **`t_pour_preserved`** (zone-without-keepout → warning + byte-fidelity), **`t_coord_guard`**, meta-test (embedded == on-disk fixture).
- **`t_determinism` retarget** (cli crate): runs `ceiling route <tmp>/mini.kicad_pcb` twice (real parse in the loop; stages 0–5 still stubs); D-009 comparison + different-seed divergence unchanged; FEAS-1 retarget lands when FEAS-1 exists (M2/M3) — recorded against §3.2's letter.
- Strategies committed in testkit: `arb_pad_spec`, `arb_token_deletion`, `arb_byte_mutation`, `arb_valid_board`, plus module-1's geometric strategies.

## 13. CI mechanics + io-owned D-slate — D-057

Coverage: `io-kicad` flips `enforced = 85` at M1 close; **`fixtures` stays `pending = "M2"`** (deviation from the M0 listing, recorded: its real content lands with consumers; enforcing 85 on stubs is the test theater M0 itself rejected; the mini lives in the io-kicad test file per §6.2); `testkit` = `exempt = "dev-only test tooling"`. deps.toml: io-kicad internal {core}, external {thiserror} — no serde (the AST is spans), no run/log (§8); dev section for testkit/num-rational/astro-float (kernel D-051/D-052). Traceability: T-INGEST-MINI/T-ROUNDTRIP(partial)/T-INGEST-FUZZ flip to landed; `Implements:` tags throughout. Line budget: §6.2 ~900 is Python-calibrated; measure at close, D-entry if >+50%. No new hash-pins (byte fidelity is structurally asserted).

**D-046** Span-tree pass-through AST over immutable bytes; EditPlan splice emission (append insertion + §4.5-forced strip excisions); iterative parser; SEXPR_DEPTH_MAX = 64; consumed-token-only decoding. (§1)
**D-047** Ingest directed rounding = sanctioned narrow float→int construction, §6.2-licensed, distinct from §7.2 snap (checker-closure homing forced by the M0 crate graph); guard + directional rounding + exact post-verification; scoped LINT-ALLOW on the two named helpers; Law-3 review PASSED by the M1 judge. (§6)
**D-048** Outline: grid-hash + union-find clustering under exact dist², lexicographic-smallest representatives, degree-exactly-2 else InputError with coordinates, exact shoelace, all-pairs simplicity (Overlap/Cross/non-adjacent-Touch illegal); arcs polygonized at TOL_SAG_NM under the free-space-only-shrinks invariant; file bytes untouched. (§7)
**D-049** `core::decimal` exact mm↔nm codec (additive core module; shared by DSN/Gerber/Excellon); >6 fraction digits → InputError with quantize hint (round-half-even REJECTED: no safe direction); zero-length primitives dropped with counted warning; eps_r/loss_tangent → f64 at the float-side boundary; rratio exact rational. (§2)
**D-050** Format seams frozen: Dialect enum + module-fn convention + IngestBundle (no pass-through payload) + all four DSN/SES directions + sniff dispatch + `io-kicad::compose::write_board` reserved (D-026 board-of-record); netmap YAML deferred to M2 with the apply_netmap hook. (§10)
**D-053** Provenance = appended gr_text on Cmts.User (grammar-legal rendering of §6.2's "comment block") + CLI-written sidecar JSON; sidecar-only fallback pre-recorded pending the kicad-cli smoke test. (§9)
**D-054** Warnings-as-data in checker-visible io crates; the CLI is the sole logger via warn_degraded; structural Law-2 consequence. (§8)
**D-055** Pad model: dual polygons (circumscribed obstacle / inscribed terminal, 16-gon, guard-inflated, exact construction-time verification); rotation composition + y-down no-flip frame + concrete matrix pinned; real-KiCad cross-check inside M1 with Q20 procedure on mismatch. (§5–6)
**D-056** Version window 20221018..=20240108 held (§4.5 > §1.3 per §0.4; conflict reported); KiCad-9 widening = M8, gated on a validated golden sample; gr_circle Edge.Cuts → InputError (M8 candidate); copper pours ignored-but-preserved with warning; reopening hooks recorded. (§4)
**D-057** io-kicad coverage enforced=85; fixtures pending=M2 (anti-theater deviation recorded); testkit exempt; t_determinism retargets to mini until FEAS-1 exists; line-budget measurement with conditional D-entry. (§13)

## 14. Ordered build plan (after module-1 steps 0–3 of the kernel note)

4. Span parser + InputError shape → t_sexpr_depth, t_input_error_shape, fuzz G2/G3 (parser hardens before semantics).
5. `core::decimal` + version gate + layers/stackup/nets → t_decimal_exact, t_version_gate, t_stackup_defaults, t_netmap_absent.
6. Outline chaining → t_outline_chain; pads (dual polygons, rotation, guard) → t_pad_containment; keepouts → t_keepout_zone.
7. Centering → t_centering, t_coord_guard.
8. Mini fixture string + on-disk copy + meta-test → T-INGEST-MINI.
9. EditPlan emitter + provenance → T-ROUNDTRIP, t_emit_format, t_respect_existing, t_pour_preserved.
10. T-INGEST-FUZZ full (G1, G4); t_warnings_as_data; t_determinism retarget.
11. Records: api-map rows (parse/emit/BoardBundle deviations: bytes-in signature, warnings + typed provenance fields, pure emit_bytes + path wrapper) + api_freeze use-tests; tolerances table entries; traceability/coverage/deps updates; STATE/DECISIONS/GAPS mirrors; session note incl. the reported §1.3/§4.5 conflict and the Dave batch (D-053 contract-adjacent FYI, D-056 KiCad-9 stance).

## 15. DRIFT-WATCH and weakest points

- Tempted to pre-widen the version window for KiCad 9 "because pass-through makes it safe" — that is R6 drift; held §4.5, reported the conflict, gated the widening on a golden sample.
- Tempted to accept sub-nm digits with rounding to be customer-friendly — a rounding with no safe direction at the exactness wall; InputError with a quantize hint instead.
- Tempted to treat pours as obstacles to feel conservative — wrong-conservative (kills feasibility on every poured board); letter held, degradation surfaced.
- Weakest points: (1) D-047 remains the most attackable law call — mitigated by the recorded admissibility argument and the pre-recorded alternative homing (core-homed helper) if a future audit rejects it. (2) The pad-rotation convention is pinned from format knowledge, not yet from a live KiCad sample — the mandatory in-M1 cross-check + Q20 procedure is the tripwire, before M2 consumes pads. (3) gr_text provenance tolerance is unproven until the Part-IX kicad-cli smoke test — sidecar-only fallback pre-recorded. (4) T-ROUNDTRIP is landed-partial until the M6 checker exists — visible in the traceability matrix.
