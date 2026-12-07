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
