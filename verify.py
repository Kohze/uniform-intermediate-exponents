from pathlib import Path
import hashlib

root = Path(__file__).resolve().parent
def check(condition, message):
    if not condition:
        raise SystemExit(message)

seen = set()
for line in (root / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines():
    digest, filename = line.split("  ", 1)
    check(root in (root/filename).resolve().parents and filename not in seen, filename)
    check(hashlib.sha256((root/filename).read_bytes()).hexdigest()==digest, "Hash mismatch: "+filename)
    seen.add(filename)
stem = "Gounder-Schmidt-2026-Uniform-Intermediate-Exponents"
pdf = "output/pdf/"+stem+".pdf"
check({pdf,stem+".tex","lean/verification.txt","local_test.py","README.md","CITATION.cff","lean/replay.py",
       "lean/lakefile.toml","lean/lean-toolchain","spectrum.py","check.py","check_local.py",
       "check_trace.py","checks.txt","build.py","requirements.txt","verify.py",".gitattributes",
       ".github/workflows/verify.yml"}<=seen,"Incomplete manifest")
check((root/pdf).read_bytes().startswith(b"%PDF-"),"Invalid PDF header")
report=(root/"lean/verification.txt").read_text(encoding="utf-8-sig")
for m in ("LocalCut","Reinsert"):
    name="lean/"+m+".lean"
    check(name in seen and hashlib.sha256((root/name).read_bytes()).hexdigest() in report,"Unverified source "+m)
    check("Running leanchecker -v --fresh "+m in report, "Missing replay for "+m)
check("Kernel replay passed." in report, "Incomplete replay")
print("Verified",len(seen),"distributed files and both Lean source hashes.")
