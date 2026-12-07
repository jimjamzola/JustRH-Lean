"""Reproduce the pinned upstream Lean sources used for Paper 1."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
REPO = "https://github.com/leanprover-community/riemann-hypothesis.git"
REV = "40e56bab026552e089d7afcfeff08d2defb9c005"
OUTPUT = ROOT / "JustRHLean/Upstream"
MANIFEST = Path(__file__).with_name("upstream.json")


def adapt(source, changes):
    lines = source.decode("utf-8").split("\n")
    last_import = -1
    for i, line in enumerate(lines):
        if re.match(r"\s*import\s", line):
            last_import = i
            lines[i] = re.sub(r"^(\s*import\s+)(Formalism\.)", r"\1JustRHLean.Upstream.\2", line)
    lines.insert(last_import + 1, "\nset_option maxHeartbeats 4000000")
    lines = "\n".join(lines).splitlines(keepends=True)
    # Each edit uses line numbers in the mechanically adapted source.
    for start, count, replacement in reversed(changes):
        lines[start:start + count] = replacement
    return "".join(lines).encode("utf-8")


EXTRACT = "Extract/SmoothWeightGeneral.lean"
EXTRACT_HASH = "3e6b5c4bc5fb829f53256a182f0eb539ce0ea5ef3fe3e10b026776c4e7040598"
# Inclusive, one-based line ranges in the pinned upstream sources.
EXTRACT_PARTS = [
    ("Formalism/SizeWindowBrackets/SmoothedRemainderRealIntegralFormula.lean",
     "7d0c3b935d5d913fd96cf30110dbc7b9b0b7dfe628074e76c220c9efc57b4e7d",
     [("defs", 19, 23), ("sg", 316, 321)]),
    ("Formalism/SizeWindowBrackets/ChainSlopeWindows/PrimeCongruenceConditions.lean",
     "95826b21919f90f94b16aef09d3d632c5e3cf590b6e2b8a84efae13524c3e915",
     [("g", 762, 765), ("t", 767, 865)]),
]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, help="local upstream src directory containing Formalism")
    args = parser.parse_args()
    modules = json.loads(MANIFEST.read_text())
    hashes = {name: record["result"] for name, record in modules.items()}
    hashes[EXTRACT] = EXTRACT_HASH
    pending = []
    for name, digest in hashes.items():
        path = OUTPUT / name
        if path.is_file() and hashlib.sha256(path.read_bytes()).hexdigest() == digest:
            continue
        if path.exists():
            parser.exit(1, f"Local changes in {path}. Move the file aside before rebuilding it.\n")
        pending.append(name)
    if pending:
        with tempfile.TemporaryDirectory() as temp:
            if args.source is None:
                subprocess.run(["git", "init", "--bare", "--quiet", temp], check=True)
                subprocess.run(["git", "-C", temp, "fetch", "--quiet", "--depth=1", REPO, REV], check=True)

            def read_source(name, digest):
                if args.source is None:
                    data = subprocess.check_output(["git", "-C", temp, "show", f"{REV}:src/{name}"])
                else:
                    data = (args.source / name).read_bytes()
                if hashlib.sha256(data).hexdigest() != digest:
                    parser.exit(1, f"Unexpected upstream source for {name}.\n")
                return data

            for name in pending:
                if name == EXTRACT:
                    template = MANIFEST.with_name("SmoothWeightGeneral.lean.in").read_text()
                    for source_name, digest, ranges in EXTRACT_PARTS:
                        lines = read_source(source_name, digest).decode().splitlines()
                        for key, first, last in ranges:
                            template = template.replace("{" + key + "}", "\n".join(lines[first-1:last]))
                    data = template.encode()
                else:
                    record = modules[name]
                    data = adapt(read_source(name, record["source"]), record.get("edits", []))
                if hashlib.sha256(data).hexdigest() != hashes[name]:
                    parser.exit(1, f"Adapted source differs from the checked file for {name}.\n")
                path = OUTPUT / name
                path.parent.mkdir(parents=True, exist_ok=True)
                with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as output:
                    output.write(data)
                Path(output.name).replace(path)
    print(f"Verified {len(modules)} upstream modules and the smooth-weight extract.")


if __name__ == "__main__":
    main()
