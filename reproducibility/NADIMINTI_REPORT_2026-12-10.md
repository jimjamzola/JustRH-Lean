# Independent reproducibility report: JustRH-Lean Paper 1 on Apple M1 (16 GB)

Prepared by Charan Nadiminti for Jimmie Adriazola · 10 December 2026 · all runs on the verifier's own Mac, no cloud compilation

## Summary

- **Paper 1's Lean verification was independently reproduced.** A clean run from a fresh clone compiled 336 of 336 modules, and `lake env lean CheckPaper1.lean` returned exit code 0 with no output. `git status --short` was empty.
- **The handoff script does not work on a fresh clone as written.** It stopped at `JustRHLean.Weights` (module 254 of 336) with `failed to synthesize instance ... Finite (AuxGal e →* ℂˣ)`. The cause is that `lake env lean -o` does not pass the `[leanOptions]` from `lakefile.toml`, in particular `maxSynthPendingDepth = 3`. Passing the four lakefile options by hand fixed it, in both a resumed run and a clean run.
- **Memory was not the limit.** The largest single process peaked at 3.56 GiB, with 0 swaps, on a 16 GiB machine.
- **The unmodified Lake route still fails here**, with a stack overflow in `JustRHLean/MeanSquareCutoff.lean`, as you saw on your M3. The direct-compile route passed that module.

Measured values come from `/usr/bin/time -l`, the script's own output and terminal records. Inferences are labelled as such.

## 1. Hardware, operating system and RAM (measured)

| Item | Value |
| --- | --- |
| Machine | MacBook Air, Apple M1, arm64, 8 cores |
| RAM | 17179869184 bytes (16 GiB), from `sysctl -n hw.memsize` |
| OS | macOS 26.6.2, build 25G83 |
| Disk | 460 GiB volume, 45 GiB available before the clean run |
| LEAN\_ environment variables | none set |

## 2. Revision and versions (measured)

| Item | Value |
| --- | --- |
| Repository | https://github.com/jimjamzola/JustRH-Lean |
| Commit | `a2961ca27047a5af607afc42a85296b28f3496ce` |
| Lean | 4.37.0-rc2, arm64-apple-darwin24.6.0, commit `97c12b4b3a30da846df0acb6ea9bedffa21428ea` |
| Mathlib | `0c200c9b54fe785fbaeea52be8f47c60245788bc` (confirmed with `git rev-parse` inside `.lake/packages/mathlib`) |
| elan | 4.5.0 |

## 3. Fresh or resumed, and which artifacts were reused

| Run | Directory | Start | Artifacts reused |
| --- | --- | --- | --- |
| A | `~/JustRH-Lean` (earlier clone, pinned commit) | Lake builds, 9 Dec | Lake built about 271 of 335 modules over several attempts |
| B1 | `~/JustRH-Independent-Verification` (fresh clone) | fresh | none |
| B2 | same clone as B1 | resumed | 255 `.olean` files from B1. 254 were reported as passed. The 255th is most likely the module that was in flight when B1 stopped (inference from the counts) |
| C | `~/JustRH-Clean-Run` (fresh clone) | fresh | none from the compile. The Mathlib cache is shared across clones on the machine (see item 4) |

The 255 files reused in B2 were produced without the lakefile options, so B2 is a resumed run and not a clean reproduction. Run C is the clean end-to-end reproduction and does not depend on them. `Weights.lean` has the same SHA-256 in the old and new clones (`54a8a9f8...3649fd`).

## 4. Dependency preparation (measured)

| Step | Run B (fresh clone) | Run C (fresh clone) |
| --- | --- | --- |
| `python3 scripts/prepare_upstream.py` | passed, "Verified 293 upstream modules and the smooth-weight extract", about 22 s | passed, same message, 26.7 s |
| `lake exe cache get` | passed, "No files to download", 9164 files decompressed, 1 min 6 s | passed, "No files to download", 9164 files decompressed, 1 min 7 s |

The Mathlib cache had already been downloaded by an earlier clone, so "No files to download" means these timings do not include a cold download. Mathlib and its dependencies were re-materialised in the new clone from the local cache.

## 5. Compilation outcome

| Run | Procedure | Result |
| --- | --- | --- |
| A | plain `lake build` | Warnings were replayed repeatedly and a log grew to 8.3 GB. `lake build JustRHLean/MeanSquareCutoff.lean` aborted with "Stack overflow detected. Aborting." twice, after about 72 and 74 s, at about 5.5 GB resident. A full `lake --log-level=error build` was killed abnormally after 334 s |
| B1 | handoff script, two workers | **Failed** at `JustRHLean.Weights`, after 254 of 336 modules. Exit code 1. The final audit did not run |
| B2 | handoff script with the four lakefile options added, resumed | 81 of 81 remaining modules passed, then the audit ran. Audit exit code 0 |
| C | same patched script, fresh clone, from module 1 | **336 of 336 passed.** Audit exit code 0 |

B1 error text, the last lines before `FAILED: JustRHLean.Weights`:

```
JustRHLean/Weights.lean:589:37: error(lean.synthInstanceFailed): failed to synthesize instance of type class
  Finite (AuxGal e →* ℂˣ)
JustRHLean/Weights.lean:621:80: error: unsolved goals
... ⊢ h = 1 * h
FAILED: JustRHLean.Weights
```

**Cause (supported by the tests, but not proven in full):** `lakefile.toml` contains

```
[leanOptions]
pp.unicode.fun = true
relaxedAutoImplicit = false
weak.linter.mathlibStandardSet = true
maxSynthPendingDepth = 3
```

`lake build` passes these to Lean. `lake env lean -o` does not. Line 589 is `have : Fintype (AuxGal e →* ℂˣ) := Fintype.ofFinite _`, which needs a `Finite` instance at a search depth beyond Lean's default. With the four options passed as `-D` flags, `Weights` compiled in B2 and C. Your handoff notes that your run was incremental after earlier Lake attempts. A likely explanation, which I cannot confirm, is that modules such as `Weights` had already been built by Lake with the options before you switched to the script.

## 6. Elapsed time (measured, `/usr/bin/time -l` real time)

| Stage | Run B | Run C |
| --- | --- | --- |
| `prepare_upstream.py` | about 22 s | 26.7 s |
| `lake exe cache get` | 1 min 6 s | 1 min 7 s |
| Compile, as run | B1: 1218.3 s (20 min 18 s, ended in failure). B2: 493.4 s (8 min 13 s) | 1753.6 s (29 min 14 s) |
| Final audit | silent, exit 0 | silent, exit 0 |

Run C CPU time was 2143.9 s user and 991.8 s system. Setup plus compile for run C was about 31.8 minutes. B1 plus B2 compile time is about 28.5 minutes, which is the same order, but that figure is the sum of two runs. It is not a single measurement. I did not time individual modules beyond the per-module logs.

## 7. Peak memory and swap (measured)

- **Method:** `/usr/bin/time -l`. Its "maximum resident set size" is the largest value for any single process in the run, not the sum of the two workers.
- **Run C:** 3823730688 bytes (3.56 GiB, or 3.82 GB in decimal units). **Swaps:** 0.
- **Run B1:** 3822682112 bytes. **Run B2:** 3846160384 bytes (3.58 GiB). Swaps: 0.
- **Sampling:** during B1 I sampled `vm.swapusage` and `memory_pressure` every 30 s. System-wide memory free was about 70%, and the 2 GiB swap file was about half used by other applications before and during the run. I did not run a sampler during run C.
- The "peak memory footprint" line in the `time -l` output is for the Python parent process only (about 11 MB) and says nothing about the Lean processes.

## 8. Final audit (measured)

`lake env lean CheckPaper1.lean` printed nothing and returned **exit code 0** in the resumed clone (14:16 and 14:17 MST) and in the clean clone (15:00 MST). The script's own audit at the end of each run was also silent. This verifies the formalised results of Paper 1. It does not establish the unconditional Riemann hypothesis, because the final theorem assumes Hypothesis 6.1. I read the audit's output as the checker's silence and did not inspect `CheckPaper1.lean` beyond that.

## 9. Final `git status --short`

Empty (clean tracked tree, no untracked files reported) in the resumed clone and in the clean clone. I did not modify any source file or `CheckPaper1.lean`, add axioms or `sorry`, change pinned versions, commit or push.

## 10. Deviations from the handoff

1. **Four `-D` options added** to the Lean command in the script: `-DmaxSynthPendingDepth=3 -Dpp.unicode.fun=true -DrelaxedAutoImplicit=false -Dweak.linter.mathlibStandardSet=true`. These are the values in `lakefile.toml`. This is the only change to the compile logic. It was needed for runs B2 and C.
2. **Script saved to a file** and run as `python3 -I script.py` instead of a heredoc. Contents are otherwise your script, verbatim.
3. **Wrappers:** `caffeinate -i`, `/usr/bin/time -l` and `tee` around the script.
4. **Two workers throughout.** No one-worker fallback was needed. No `LEAN_` environment variables were set, and the standard environment was used.
5. **Output of `lake --log-level=error`** was used for the early Lake attempts in run A only.
6. **Shared Mathlib cache:** the cache download was not exercised from cold.
7. **Per-module logs** in `/tmp/justrh-parallel` were moved aside between runs and copied to the report folders.

## 11. Logs

| File (on the verifier's Mac) | Contents |
| --- | --- |
| `~/justrh-run1-logs/` | run A Lake logs and notes (not in the zip: it holds a log of about 8 GB) |
| `~/justrh-report/00-environment.txt`, `01-prepare.log`, `02-cache.log` | run B setup |
| `~/justrh-report/03-compile-terminal.log`, `04-weights-failure.log`, `module-logs/` | run B1, including the full `Weights` failure |
| `~/justrh-report/06-compile-resume-terminal.log`, `module-logs-resume/` | run B2 |
| `~/justrh-report/memory-samples.log` | memory samples during B1 |
| `~/justrh-clean-report/01-prepare.log`, `02-cache.log`, `03-compile-terminal.log`, `module-logs/` | run C |
| `~/Desktop/Paper1-Independent-Verification-resumed.log`, `...-clean.log` | final verification records |

## 12. Recommended README instructions

1. State the hardware limits found here: plain `lake build` stack-overflows in `MeanSquareCutoff` on 16 GiB Apple silicon (M1 and M3), and with default log settings it replays warnings until the log reaches gigabytes.
2. Replace the build step with a direct-compile script that reads `[leanOptions]` from `lakefile.toml` and passes them as `-D` flags (the improved script accompanies this report).
3. Suggested sequence:

```
python3 scripts/prepare_upstream.py
lake exe cache get
python3 scripts/compile_parallel.py
lake env lean CheckPaper1.lean
```

4. State expected timing on a 16 GiB M1: about 30 minutes for the compile, about 4 GiB peak per process, and 30 to 40 GB of free disk. The audit is silent on success, so ask readers to check `echo $?` for 0.
5. Note that the script treats any existing `.olean` as finished. After a failure or an interrupted run, readers should delete the `.olean` files for the failing module and anything depending on it, or start from a fresh clone.
6. If `lake build` is kept as an option, use `lake build --log-level=error`.

## Limitations

- One machine, one macOS version, one run of the clean build. I have no repeat to show run-to-run variation.
- The Mathlib cache was already local, so cold-download time and network behaviour were not tested.
- I searched all module logs for "sorry" (the three module-log folders: run B1, run B2 and run C) and found no matches. The audit's `sorryAx` check remains the main safeguard.
- The cause of the Lake stack overflow itself is still open. I did not test `LEAN_STACK_SIZE_KB`.
