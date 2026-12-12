# Reproducing the Paper 1 formal audit

**Reference experiment:** December 10, 2026. **Status:** author-verified incremental recovery, then an independent clean build from a fresh clone by Charan Nadiminti on an Apple M1 with 16 GiB ([report](NADIMINTI_REPORT_2026-12-10.md)).

## Pinned artifact and scope

| Item | Value |
| --- | --- |
| Paper | An Arithmetic Criterion for the Riemann Hypothesis |
| Repository | https://github.com/jimjamzola/JustRH-Lean.git |
| Source commit | `a2961ca27047a5af607afc42a85296b28f3496ce` |
| Lean | `4.37.0-rc2` |
| Mathlib | `0c200c9b54fe785fbaeea52be8f47c60245788bc` |
| Reference hardware | Apple M3, 16 GiB RAM |

The script is supplied in a separate documentation revision/package. It is not part of the pinned mathematical commit. Run it **from the root of the pinned checkout**, using its absolute path from the documentation package. Do not replace the pinned checker or mathematical source.

## 1. Prepare a new checkout

Install Git, Python 3 and Lean via [elan](https://github.com/leanprover/elan), following their installation instructions. Ensure `lean` and `lake` are available on PATH. No minimum RAM, disk or runtime has been measured; 16 GiB is the reference hardware, not a guaranteed minimum. Keep sufficient free disk space for Mathlib and swap.

In the commands below, replace `/absolute/path/to/package` with the location of the documentation package (or a separate checkout of the documentation revision).

```sh
VERIFY_SCRIPT=/absolute/path/to/package/scripts/verify_laptop.py
git clone https://github.com/jimjamzola/JustRH-Lean.git JustRH-Verification
cd JustRH-Verification
git checkout --detach a2961ca27047a5af607afc42a85296b28f3496ce
git rev-parse HEAD
git status --short
lean --version
cat lean-toolchain
uname -m
sw_vers
sysctl -n hw.memsize
df -h .
env | grep '^LEAN_' || true
```

The `sw_vers` and `sysctl` commands above are for macOS. Record equivalent system information on other platforms. Keep logs outside the verification checkout. Use a fresh checkout when testing the alternative procedure end-to-end; an existing failed build at the exact same revision may instead be used for a recovery experiment. Do not reuse compiled project artifacts from another revision. Record which experiment you performed.

## 2. Prepare upstream and Mathlib

```sh
python3 scripts/prepare_upstream.py
lake exe cache get
```

Stop if either command fails. At the reference revision, the preparation script reported `Verified 293 upstream modules and the smooth-weight extract.` Confirm the Mathlib revision:

```sh
git -C .lake/packages/mathlib rev-parse HEAD
```

The expected value is `0c200c9b54fe785fbaeea52be8f47c60245788bc`. The original reference run used the Mathlib cache, not a from-source build of Mathlib.

## 3. Compile project modules

The conventional `lake build` can be attempted, but the reference run encountered a stack overflow. There is no need to deliberately reproduce that failure. To test a clean alternative build, go directly to the command below after preparation. To recover from a failed Lake build, preserve known-good outputs and ensure no prior build is still running.

```sh
python3 "$VERIFY_SCRIPT"
echo "Script exit code: $?"
```

The script constructs a project-module import graph using a simple parser, schedules ready modules with two workers and invokes `lake env lean -o` per module, passing the `[leanOptions]` of `lakefile.toml` as `-D` flags. It skips existing `.olean` files and saves individual module logs under `/tmp/justrh-parallel`. Preserve those logs before retrying or rebooting. Run only one instance at a time. If memory pressure is severe, stop and document the failure; a one-worker adaptation is a reasonable experiment but was not the final reference run.

The script is the reference prototype extracted from the successful transcript (with a shebang and explanatory comments). It is not a general replacement for Lake, does not build every Lake artifact type, and is not a validated cache-integrity checker. The script's import parsing and existence-only artifact reuse are limitations. If a run was interrupted, do not blindly trust partial outputs; use a clean checkout or recompile uncertain artifacts and affected dependents. Charan Nadiminti demonstrated a clean alternative build from a fresh clone on December 10, 2026, after adding the lakefile options ([report](NADIMINTI_REPORT_2026-12-10.md)). See [build notes](BUILD_NOTES.md).

## 4. Audit the pinned statements and axioms

The reference script invokes the audit automatically. Run it separately as well:

```sh
lake env lean CheckPaper1.lean
echo "Audit exit code: $?"
```

Expected exit code: `0`. Successful guarded checks are silent. The unmodified checker uses 15 `#guard_msgs` / `#print axioms` pairs for 13 numbered results and two explicit signature checks. Every guarded declaration must report exactly `[propext, Classical.choice, Quot.sound]`. A dependency on `sorryAx` or another unexpected axiom would fail the corresponding guard. This audit is scoped to the declarations it checks; it does not certify every declaration in the repository, or by itself establish equivalence to the prose manuscript.

The checked final theorem has type `JustRH.OneShiftArithmetic → RiemannHypothesis`. Hypothesis 6.1 remains explicit; the result is conditional. The other explicit signature checks the uniform field window.

## 5. Record evidence

```sh
{
  date
  git rev-parse HEAD
  git status --short
  lean --version
  uname -m
  sw_vers
  sysctl -n hw.memsize
  env | grep '^LEAN_' || true
  git -C .lake/packages/mathlib rev-parse HEAD
  lake env lean CheckPaper1.lean
  echo "Audit exit code: $?"
} 2>&1 | tee "$HOME/Desktop/Paper1-Verification.log"
```

Inspect the printed audit exit code; the pipeline exit code alone is not sufficient. Record wall time by stage, hardware, peak memory/swap if measured, starting artifact state, worker count, environment overrides, failures and workarounds. Preserve raw logs privately and publish only relevant, privacy-reviewed excerpts. The supplied [reference record](M3_VERIFICATION_2026-12-10.log) is a transcription of the author-provided output, not a newly executed experiment. See [independent verification](INDEPENDENT_VERIFICATION.md) for reporting requirements.
