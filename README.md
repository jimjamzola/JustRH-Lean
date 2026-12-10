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

The project pins Lean 4.37.0-rc2 and Mathlib revision 0c200c9b. The last command checks the type of Theorem 6.2 and the axioms of the proofs of all 13 numbered results. Each proof uses only `propext`, `Classical.choice` and `Quot.sound`. A successful check exits with status zero.

The preparation script reconstructs 293 modules and one extract from the [Alpöge–Claude archive at revision 40e56bab](https://github.com/leanprover-community/riemann-hypothesis/tree/40e56bab026552e089d7afcfeff08d2defb9c005). The proofs use the archive’s truncated explicit formula, zero counts, mean-square estimates for character sums and zero-free regions for Dirichlet characters. The script adjusts imports, heartbeat limits and proofs for this Mathlib version and checks the SHA-256 of every original and adapted file. If you already have the upstream sources, pass the directory containing Formalism to the script's --source option.

## Laptop-scale verification of Paper 1

Paper 1, *An Arithmetic Criterion for the Riemann Hypothesis*, refers to the Lean revision [`a2961ca`](https://github.com/jimjamzola/JustRH-Lean/tree/a2961ca27047a5af607afc42a85296b28f3496ce). On December 10, 2026, the author completed compilation and successfully ran `CheckPaper1.lean` at that revision on an Apple M3 Mac with 16 GiB of RAM. The standard `lake build` encountered a stack overflow; a two-worker direct-Lean workaround completed the existing incremental build.

- [Verification protocol](reproducibility/REPRODUCIBILITY.md)
- [Build observations and limitations](reproducibility/BUILD_NOTES.md)
- [Author's verification record](reproducibility/M3_VERIFICATION_2026-12-10.log)
- [Compilation transcript excerpt](reproducibility/M3_COMPILATION_2026-12-10.log)
- [Independent replication protocol](reproducibility/INDEPENDENT_VERIFICATION.md)

The alternative procedure is supplied as [`scripts/verify_laptop.py`](scripts/verify_laptop.py). It has succeeded as an incremental recovery method; a clean end-to-end build using only this script and an independent successful replication are not yet established. The final audit checks 15 declarations covering the 13 numbered results and two explicit signatures. The final RH implication assumes Hypothesis 6.1 (`JustRH.OneShiftArithmetic`); it is not an unconditional proof of RH.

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
