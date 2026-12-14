from pathlib import Path
import hashlib

root = Path(__file__).resolve().parent


def check(condition, message):
    if not condition:
        raise SystemExit(message)


seen = set()
for line in (root / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines():
    digest, filename = line.split("  ", 1)
    check(
        root in (root / filename).resolve().parents and filename not in seen, filename
    )
    check(
        hashlib.sha256((root / filename).read_bytes()).hexdigest() == digest,
        "Hash mismatch: " + filename,
    )
    seen.add(filename)
stem = "Gounder-Schmidt-2026-Uniform-Intermediate-Exponents"
pdf = "output/pdf/" + stem + ".pdf"
check(
    {
        pdf,
        stem + ".tex",
        "lean/verification.txt",
        "local_test.py",
        "README.md",
        "CITATION.cff",
        "lean/replay.py",
        "lean/lakefile.toml",
        "lean/lean-toolchain",
        "spectrum.py",
        "check.py",
        "check_local.py",
        "check_trace.py",
        "checks.txt",
        "build.py",
        "requirements.txt",
        "verify.py",
        ".gitattributes",
        "check_vertices.py",
        ".github/workflows/verify.yml",
    }
    <= seen,
    "Incomplete manifest",
)
check((root / pdf).read_bytes().startswith(b"%PDF-"), "Invalid PDF header")
report = (root / "lean/verification.txt").read_text(encoding="utf-8-sig").splitlines()
toolchain = (root / "lean/lean-toolchain").read_text(encoding="utf-8").strip()
version = toolchain.split(":v")[-1]
pins = [
    line.split('"')[1]
    for line in (root / "lean/lakefile.toml").read_text(encoding="utf-8").splitlines()
    if line.startswith("rev = ")
]
check(len(pins) == 1 and len(pins[0]) == 40, "Expected one Mathlib revision")
check(
    report
    and report[0].startswith(f"Lean (version {version},")
    and report[0].endswith(" " + pins[0]),
    "Wrong Lean or Mathlib version in log",
)
for module, theorem in [("LocalCut", "eliminate"), ("Reinsert", "comparison")]:
    name = "lean/" + module + ".lean"
    digest = hashlib.sha256((root / name).read_bytes()).hexdigest()
    check(
        name in seen and f"{digest} {module}.lean" in report,
        "Unverified source " + module,
    )
    decl = f"{module}.{theorem}"
    check(
        f"'{decl}' depends on axioms: [propext, Classical.choice, Quot.sound]" in report
        and "Axiom check passed for " + decl in report,
        "Missing axiom audit for " + decl,
    )
    check(
        "Running leanchecker -v --fresh " + module in report
        and "replaying " + module + " with --fresh" in report,
        "Missing replay for " + module,
    )
check(report[-1] == "Kernel replay passed.", "Incomplete replay")
print(
    "Verified",
    len(seen),
    "distributed files and both Lean source hashes against the recorded log.",
)
