# JustRH-Lean

Jimmie Adriazola's [*An Arithmetic Criterion for the Riemann Hypothesis*](https://github.com/jimjamzola/RH-Alpoge-Reconstruction/blob/main/Paper_1_Arithmetic_Criterion/Paper_1_Arithmetic_Criterion.pdf) specializes the argument of Levent Alpöge and Claude to the Riemann zeta function. Theorem 6.2 proves that Hypothesis 6.1 implies the Riemann hypothesis. The [Lean statement and proof](JustRHLean/ArithmeticBound.lean) are

~~~lean
JustRH.arithmetic_rh : JustRH.OneShiftArithmetic → RiemannHypothesis
~~~

At each point of a sparse mesh, the hypothesis requires an upper bound on the arithmetic excess for one shift. It also requires the two character estimates for the same pair of primes on the window.

## Check Paper 1

Install [elan](https://github.com/leanprover/elan), Git and Python 3. From the repository root, run

~~~sh
python3 scripts/prepare_upstream.py
lake exe cache get
lake build
lake env lean CheckPaper1.lean
~~~

On a laptop with 16 GiB of memory, use the procedure in the next section in place of `lake build`.

The project pins Lean 4.37.0-rc2 and Mathlib revision 0c200c9b. The last command checks the type of Theorem 6.2 and the axioms of the proofs of all 13 numbered results. Each proof uses only `propext`, `Classical.choice` and `Quot.sound`. A successful check exits with status zero.

The preparation script reconstructs 293 modules and one extract from the [Alpöge–Claude archive at revision 40e56bab](https://github.com/leanprover-community/riemann-hypothesis/tree/40e56bab026552e089d7afcfeff08d2defb9c005). The proofs use the archive’s truncated explicit formula, zero counts, mean-square estimates for character sums and zero-free regions for Dirichlet characters. The script adjusts imports, heartbeat limits and proofs for this Mathlib version and checks the SHA-256 of every original and adapted file. If you already have the upstream sources, pass the directory containing Formalism to the script's --source option.

## Laptop-scale verification of Paper 1

Paper 1 refers to the Lean revision [`a2961ca`](https://github.com/jimjamzola/JustRH-Lean/tree/a2961ca27047a5af607afc42a85296b28f3496ce). On December 10, 2026, Charan Nadiminti reproduced the verification independently from a fresh clone of that revision on a MacBook Air with an Apple M1 chip and 16 GiB of memory. All 336 modules compiled in about 29 minutes with two workers, the largest Lean process used about 3.6 GiB without swapping, and `lake env lean CheckPaper1.lean` returned exit code 0 with a clean working tree. The author had earlier completed an incremental build on an Apple M3 Mac with 16 GiB.

On these machines, plain `lake build` stops with a stack overflow in `JustRHLean/MeanSquareCutoff.lean`, so we compile the modules directly with [`scripts/verify_laptop.py`](scripts/verify_laptop.py). The script passes the `[leanOptions]` of `lakefile.toml` to Lean as `-D` flags, because `lake env lean` does not apply them and `JustRHLean.Weights` needs `maxSynthPendingDepth = 3`. Charan Nadiminti found this problem and its fix. From a fresh clone at the pinned revision, run

~~~sh
python3 scripts/prepare_upstream.py
lake exe cache get
python3 scripts/verify_laptop.py
echo $?
~~~

Allow about 30 minutes, 4 GiB of memory per Lean process and 30 to 40 GB of free disk. The script ends with the audit in `CheckPaper1.lean`, which prints nothing on success, so check that the exit status is 0. The script treats any existing `.olean` file as finished. After a failed or interrupted run, delete the `.olean` files of the failing module and of the modules that import it, or start again from a fresh clone. If you use Lake, run `lake build --log-level=error`, since the default log repeats warnings until it reaches several gigabytes. The tested runs passed the four options explicitly, and the script now reads the same four options from `lakefile.toml`.

- [Independent reproduction report](reproducibility/NADIMINTI_REPORT_2026-12-10.md) and its [clean-run record](reproducibility/NADIMINTI_VERIFICATION_CLEAN_2026-12-10.log)
- [Verification protocol](reproducibility/REPRODUCIBILITY.md) and [build notes](reproducibility/BUILD_NOTES.md)
- [Author's verification record](reproducibility/M3_VERIFICATION_2026-12-10.log)

The final audit checks 15 declarations covering the 13 numbered results and two explicit signatures. The final RH implication assumes Hypothesis 6.1 (`JustRH.OneShiftArithmetic`); it is not an unconditional proof of RH.

## Manuscript results

| Result | Lean file |
| --- | --- |
| §2. Auxiliary lemmas and sampling at perfect powers | [ExponentialTails.lean](JustRHLean/ExponentialTails.lean), [CosineBlocks.lean](JustRHLean/CosineBlocks.lean), [NearestPoles.lean](JustRHLean/NearestPoles.lean), [PowerSampling.lean](JustRHLean/PowerSampling.lean) |
| §2. Window criterion and sparse sampling | [Criterion.lean](JustRHLean/Criterion.lean) |
| §3. Accounting inequality | [Accounting.lean](JustRHLean/Accounting.lean) |
| §4. Auxiliary field | [AuxiliaryField.lean](JustRHLean/AuxiliaryField.lean) |
| §4. One pair of primes for the whole window (Proposition 4.2) | [FieldWindow.lean](JustRHLean/FieldWindow.lean) |
| §§4–5. Four-character identity and counts on translates | [Weights.lean](JustRHLean/Weights.lean), [WeightCountAt.lean](JustRHLean/WeightCountAt.lean) |
| §5. Excess at one shift | [OneShift.lean](JustRHLean/OneShift.lean) |
| §6. One-shift arithmetic hypothesis and the deduction of RH | [ArithmeticBound.lean](JustRHLean/ArithmeticBound.lean) |

Hypothesis 6.1 requires the arithmetic excess bound for the same primes that satisfy the two window estimates. Theorem 6.2 takes Hypothesis 6.1 as its sole premise. In Paper 2 we aim to prove Hypothesis 6.1 by completing the arithmetic construction we began in [Part II of *On Alpöge’s Proof of the Riemann Hypothesis*](https://github.com/jimjamzola/RH-Alpoge-Reconstruction/blob/main/JustRH/main.pdf).
