#!/usr/bin/env python3
"""Direct-compile driver for JustRH-Lean (alternative to `lake build`).

Charan Nadiminti wrote this version on December 10, 2026, after his independent
reproduction of Paper 1 on an Apple M1 laptop with 16 GiB of memory. See
reproducibility/NADIMINTI_REPORT_2026-12-10.md. His tested runs passed the same
four [leanOptions] explicitly; this file reads them from lakefile.toml.

Run from the repository root:

    python3 scripts/verify_laptop.py            # two workers (default)
    python3 scripts/verify_laptop.py --workers 1

What it does
  * schedules every module under JustRHLean/ (plus JustRHLean.lean) in
    import-dependency order and runs `lake env lean -o <olean> <source>`;
  * passes the [leanOptions] from lakefile.toml to Lean as -D flags.
    `lake env lean` does NOT apply them on its own, and modules such as
    JustRHLean.Weights need maxSynthPendingDepth = 3 to elaborate;
  * writes one log per module to /tmp/justrh-parallel (override with --logs);
  * finishes with the final audit: `lake env lean CheckPaper1.lean`.

Differences from the original handoff script
  * reads and applies the lakefile options (the only change to compile logic);
  * --workers and --logs command-line options;
  * prints the options it will use and refuses to start if none are found.

It still treats an existing .olean as finished and does not check freshness.
After a failed or interrupted run, delete the .olean of the failing module and
of anything that imports it, or start from a fresh clone.
"""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, wait, FIRST_COMPLETED
import argparse
import re
import subprocess
import sys


def lake_options(lakefile: Path) -> list[str]:
    """Return ["-Dname=value", ...] for every key under [leanOptions]."""
    flags = []
    in_section = False
    for raw in lakefile.read_text().splitlines():
        line = raw.split("#")[0].strip()
        if not line:
            continue
        if line.startswith("["):
            in_section = line == "[leanOptions]"
            continue
        if in_section and "=" in line:
            key, value = (part.strip() for part in line.split("=", 1))
            flags.append(f"-D{key}={value.strip(chr(34))}")
    return flags


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--logs", default="/tmp/justrh-parallel")
    args = ap.parse_args()

    lakefile = Path("lakefile.toml")
    if not lakefile.exists():
        sys.exit("Run this from the repository root (lakefile.toml not found).")
    options = lake_options(lakefile)
    if not options:
        sys.exit("No [leanOptions] found in lakefile.toml; refusing to start.")
    print("Lean options from lakefile.toml:", " ".join(options), flush=True)

    base = Path(".lake/build/lib/lean")
    logs = Path(args.logs)
    logs.mkdir(parents=True, exist_ok=True)

    files = list(Path("JustRHLean").rglob("*.lean"))
    files.append(Path("JustRHLean.lean"))
    sources = {".".join(p.with_suffix("").parts): p for p in files}

    def output(m):
        return base / sources[m].with_suffix(".olean")

    deps = {}
    for m, p in sources.items():
        imports = re.findall(
            r"(?m)^\s*(?:(?:public|private|meta)\s+)*import\s+([^\n]+)",
            p.read_text(),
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
                ["lake", "env", "lean", *options, "-o", str(out), str(sources[m])],
                stdout=f, stderr=subprocess.STDOUT,
            )
        return m, r.returncode, log

    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        active = set()
        while pending or active:
            ready = sorted(m for m in pending if deps[m] <= done)
            for m in ready[: args.workers - len(active)]:
                pending.remove(m)
                active.add(pool.submit(build, m))
            if not active:
                sys.exit("Unresolved dependencies")
            finished, active = wait(active, return_when=FIRST_COMPLETED)
            for job in finished:
                m, code, log = job.result()
                if code:
                    print(log.read_text()[-4000:])
                    sys.exit(f"FAILED: {m}")
                done.add(m)
                left = len(pending) + len(active)
                print(f"PASS [{total - left}/{total}]: {m}", flush=True)

    print("BUILD COMPLETE. AUDITING PAPER 1.")
    return subprocess.call(["lake", "env", "lean", "CheckPaper1.lean"])


if __name__ == "__main__":
    sys.exit(main())
