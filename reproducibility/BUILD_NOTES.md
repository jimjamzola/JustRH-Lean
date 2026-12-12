# Build notes: Apple Silicon, December 10, 2026

## Observed sequence

1. A fresh Git clone was checked out at `a2961ca27047a5af607afc42a85296b28f3496ce`. The upstream preparation script verified 293 modules and the smooth-weight extract; Mathlib cache preparation succeeded.
2. The standard Lake build compiled many project modules but aborted with `Stack overflow detected. Aborting.` A single-target Lake attempt for `JustRHLean/MeanSquareCutoff.lean` also aborted.
3. Increasing the Lean stack-size environment variable (`LEAN_STACK_SIZE_KB=2097152`) was attempted; the build was interrupted after severe memory pressure. The final audit record does not capture that variable's value; the transcript shows an export in the same session. Its necessity was not tested. Do not treat this setting as a recommended default.
4. Direct `lake env lean JustRHLean/MeanSquareCutoff.lean` succeeded. Direct compilation with `-o` generated the corresponding `.olean` file. A recursive missing-import recovery procedure compiled further dependencies before the two-worker procedure was adopted.
5. The two-worker dependency scheduler compiled all 53 remaining project modules, including `JustRHLean`, without reported errors. See the [transcript excerpt](M3_COMPILATION_2026-12-10.log).
6. The final unmodified `CheckPaper1.lean` audit was executed separately and returned exit code 0. The recorded Git working tree was clean. See the [verification record](M3_VERIFICATION_2026-12-10.log).

## Interpretation and limitations

- The result establishes a successful **incremental** author-side source compilation and audit at the pinned revision with cached Mathlib. It does not establish a clean alternative-script-only build or a complete ordinary Lake build.
- The direct compiler succeeded where Lake orchestration failed in this run. The exact cause of the stack overflow is not established. Do not attribute it definitively to Lake, warning accumulation, a specific module, or insufficient RAM without further diagnostics.
- The reference script has a simplified import parser, skips existing `.olean` files without validating their freshness or integrity, and does not produce all native Lake build artifacts. Run it only on a known pinned checkout with known-good outputs, or test it from a fresh checkout. It is a research prototype, not a production-tested general build tool.
- No reliable total elapsed time, peak RAM or swap measurement was captured in the final audit record. A 16 GiB machine is a demonstrated configuration, not a measured minimum. Other operating systems and hardware are untested by this record.
- The standard Mathlib cache was used. This was not an independent replay of Mathlib from its source, nor an independent Lean kernel implementation.
- The final guards cover 13 numbered results via 15 declarations; Hypothesis 6.1 is explicitly assumed in the final RH implication. The audit does not establish unconditional RH.

## Next experiment

Run the alternative script from a fresh pinned clone after dependency preparation, without first compiling project modules through Lake. Record environment overrides, total and per-stage runtime, memory, swap, any artifact reuse, final exit code and Git status. Publish the outcome even if unsuccessful. Independently reproduce on another machine before claiming independent replication. Keep mathematical sources and the original checker unchanged.

## Update: independent clean build

Charan Nadiminti carried out this experiment on December 10, 2026, on a MacBook Air with an Apple M1 chip and 16 GiB of memory. The original script failed on a fresh clone at `JustRHLean.Weights` (module 254 of 336), because `lake env lean -o` does not apply the `[leanOptions]` of `lakefile.toml`, and `Weights.lean` needs `maxSynthPendingDepth = 3`. With the four options passed as `-D` flags, a clean run from a second fresh clone compiled 336 of 336 modules in 1753.6 s, the largest process peaked at 3.56 GiB with no swapping, and the audit returned exit code 0 with a clean working tree. See his [report](NADIMINTI_REPORT_2026-12-10.md) and [clean-run record](NADIMINTI_VERIFICATION_CLEAN_2026-12-10.log). `scripts/verify_laptop.py` now reads these options from `lakefile.toml`.
