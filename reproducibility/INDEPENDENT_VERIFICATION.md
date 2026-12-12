# JustRH-Lean: Independent Laptop Reproducibility

**Protocol for an independent investigator and their coding agent**  
**Reference verification:** December 10, 2026

> **Completed.** Charan Nadiminti carried out this protocol on December 10, 2026 ([report](NADIMINTI_REPORT_2026-12-10.md)). The inline script below omits the `[leanOptions]` of `lakefile.toml` and fails on a fresh clone at `JustRHLean.Weights`. Use [`scripts/verify_laptop.py`](../scripts/verify_laptop.py), which passes them.

## Objective

Independently reproduce the formal verification of Paper 1, *An Arithmetic Criterion for the Riemann Hypothesis*, on ordinary consumer hardware (for example, an Apple M1 Mac with 16 GB RAM). This is a reproducibility task, not a mathematical proof-development task.

## Pinned versions

- Repository: https://github.com/jimjamzola/JustRH-Lean.git
- Exact commit: `a2961ca27047a5af607afc42a85296b28f3496ce`
- Lean: `4.37.0-rc2`
- Mathlib: `0c200c9b54fe785fbaeea52be8f47c60245788bc`

## Previous findings

The original Lake build encountered a stack overflow on both an independently reported M1 and the author's M3. On December 10, 2026, the author successfully completed compilation and the final audit on an M3 Mac with 16 GiB RAM. The successful workaround bypassed Lake's build orchestration by directly compiling Lean modules in dependency order with two parallel workers. The final command `lake env lean CheckPaper1.lean` returned exit code 0.

The workaround completed an incremental build after previous Lake and direct Lean compilation attempts. A clean end-to-end run using only the alternative compiler script has not yet been established. The precise cause of the Lake stack overflow has not been established.

The author's verification record was:

```text
Thu Dec 10 09:46:00 MST 2026
a2961ca27047a5af607afc42a85296b28f3496ce
Lean (version 4.37.0-rc2, arm64-apple-darwin24.6.0, commit 97c12b4b3a30da846df0acb6ea9bedffa21428ea, Release)
17179869184
Audit exit code: 0
```

The author's `git status --short` printed nothing (clean tracked working tree, with no reported untracked files).

## Strict requirements

- Do not modify any mathematical source files or `CheckPaper1.lean`.
- Do not introduce axioms or `sorry` statements.
- Do not change the pinned Lean or Mathlib versions.
- Do not use cloud compilation.
- Preserve logs and report failures transparently.
- Limit compilation to two parallel workers initially. Monitor memory pressure; use one worker if necessary and record the deviation.
- Do not delete successfully compiled artifacts unnecessarily. Do not reuse artifacts from different revisions or interrupted/failed compilations unless their validity has been established.
- Do not commit or push changes to the public repository.

## Step 1: Prepare repository

Prefer a fresh verification clone if resources permit. Alternatively, resume the existing failed build if it uses the exact pinned commit. Record which approach was used. A successful resumed build is valuable, but it is not a clean end-to-end reproduction of the alternative procedure.

For a fresh clone:

```bash
git clone https://github.com/jimjamzola/JustRH-Lean.git JustRH-Independent-Verification
cd JustRH-Independent-Verification
git checkout a2961ca27047a5af607afc42a85296b28f3496ce
```

Record the environment from the repository root:

```bash
date
git rev-parse HEAD
git status --short
lean --version
uname -m
sw_vers
sysctl -n hw.memsize
df -h .
env | grep '^LEAN_' || true
```

Record any existing Lean environment overrides, especially stack size and thread settings. The author's session previously experimented with `LEAN_STACK_SIZE_KB=2097152`; its value was not captured in the final verification record. Do not assume that setting is necessary. Start with the standard environment if possible, and report any changes.

## Step 2: Prepare dependencies

```bash
python3 scripts/prepare_upstream.py
lake exe cache get
```

The preparation script should verify 293 upstream modules and the smooth-weight extract. Stop and investigate if either preparation command fails. There is no need to deliberately reproduce the original Lake stack overflow again.

## Step 3: Alternative compilation procedure

Run the following from the repository root. This is the exact two-worker workaround used to finish the author's build (formatting only). It schedules project modules according to their imports and calls `lake env lean -o` rather than `lake build`. Save the terminal output, for example by running the command in a recorded terminal session. The module logs are written under `/tmp/justrh-parallel`; copy them to a persistent report directory afterward.

```bash
python3 - <<'PY'
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, wait, FIRST_COMPLETED
import subprocess
import re

base = Path(".lake/build/lib/lean")
logs = Path("/tmp/justrh-parallel")
logs.mkdir(exist_ok=True)

files = list(Path("JustRHLean").rglob("*.lean"))
files.append(Path("JustRHLean.lean"))
sources = {".".join(p.with_suffix("").parts): p for p in files}

def output(m):
    return base / sources[m].with_suffix(".olean")

deps = {}
for m, p in sources.items():
    imports = re.findall(
        r"(?m)^\s*(?:(?:public|private|meta)\s+)*import\s+([^\n]+)",
        p.read_text()
    )
    deps[m] = {
        d for line in imports
        for d in line.split("--")[0].split()
        if d in sources
    }

done = {m for m in sources if output(m).exists()}
pending = set(sources) - done
total = len(pending)

def build(m):
    out = output(m)
    out.parent.mkdir(parents=True, exist_ok=True)
    log = logs / (m + ".log")
    print("Checking:", m, flush=True)
    with log.open("w") as f:
        r = subprocess.run(
            ["lake", "env", "lean", "-o", str(out), str(sources[m])],
            stdout=f, stderr=subprocess.STDOUT
        )
    return m, r.returncode, log

with ThreadPoolExecutor(max_workers=2) as pool:
    active = set()
    while pending or active:
        ready = sorted(m for m in pending if deps[m] <= done)
        for m in ready[:2-len(active)]:
            pending.remove(m)
            active.add(pool.submit(build, m))
        if not active:
            raise SystemExit("Unresolved dependencies")
        finished, active = wait(active, return_when=FIRST_COMPLETED)
        for job in finished:
            m, code, log = job.result()
            if code:
                print(log.read_text()[-4000:])
                raise SystemExit(f"FAILED: {m}")
            done.add(m)
            left = len(pending) + len(active)
            print(f"PASS [{total-left}/{total}]: {m}", flush=True)

print("BUILD COMPLETE. AUDITING PAPER 1.")
raise SystemExit(subprocess.call(
    ["lake", "env", "lean", "CheckPaper1.lean"]
))
PY
```

Immediately record the exit code (`echo $?`). This script successfully compiled the author's remaining 53 modules, including the root module. The number of remaining modules on your machine may differ.

### Limitations and troubleshooting

The script uses a simple import parser and treats existing `.olean` files as compiled artifacts; it does not validate freshness or integrity. It is a prototype, not a general replacement for Lake, and does not produce all of Lake's native compilation artifacts. On a fresh clone it may encounter dependencies or settings not exercised by the incremental run. If a dependency or artifact problem occurs, diagnose it without modifying mathematical source code. Preserve failure logs before retrying. If an interrupted compilation leaves an uncertain output, recompile that module and affected dependents rather than trusting the output's existence alone. If changes to orchestration are needed, return the improved script separately and describe the changes.

## Step 4: Final audit

Run from the repository root:

```bash
lake env lean CheckPaper1.lean
echo "Audit exit code: $?"
```

Expected exit code: `0`.

`CheckPaper1.lean` contains 15 guarded axiom checks covering 13 numbered results, plus two explicit theorem-signature checks (the uniform field window and the conditional RH implication). Each guarded result must depend exclusively on:

```lean
[propext, Classical.choice, Quot.sound]
```

No `sorryAx` or unexpected axioms are permitted in the audited results. A successful audit is silent because `#guard_msgs` checks the expected output internally. Inspect the unmodified checker to confirm its scope.

This verifies Paper 1's formalized results; it does not establish the unconditional Riemann hypothesis. The final theorem assumes Hypothesis 6.1 (`JustRH.OneShiftArithmetic`).

Save a final verification record:

```bash
{
  date
  git rev-parse HEAD
  git status --short
  lean --version
  uname -m
  sw_vers
  sysctl -n hw.memsize
  env | grep '^LEAN_' || true
  lake env lean CheckPaper1.lean
  echo "Audit exit code: $?"
} 2>&1 | tee "$HOME/Desktop/Paper1-Independent-Verification.log"
```

The explicitly printed audit exit code, not the pipeline's exit code, is the relevant result.

## Step 5: Deliverables

Return an independent reproducibility report containing:

1. Hardware, operating system and RAM.
2. Exact Git revision and Lean version.
3. Whether the build started fresh or resumed, and which compiled artifacts were reused.
4. Dependency preparation results.
5. Compilation success or failure.
6. Total elapsed time and per-stage runtimes.
7. Peak memory and swap usage, if measurable; identify how these were measured.
8. Final audit output and exit code.
9. Final `git status --short`.
10. Any deviations from this procedure, including environment variables and worker counts.
11. Complete compilation and audit logs, including relevant failures (exclude unrelated personal information).
12. Recommended README instructions.

Clearly distinguish measured values from estimates. If the clean build fails but the resumed build succeeds, report both outcomes accurately. If changes to build orchestration are necessary, return the improved script separately. Do not commit or push changes to the public repository.

The scientific objective is to establish that Paper 1 can be independently reproduced on ordinary consumer hardware.
