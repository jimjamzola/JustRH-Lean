#!/usr/bin/env python3
# Reference two-worker workaround used for the 2026-12-10 incremental build.
# Run from the pinned repository root; see reproducibility/REPRODUCIBILITY.md.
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
