"""Rebuild isolated sources, audit the public theorem, and run leanchecker."""
from pathlib import Path
import argparse, os, re, subprocess, sys, tempfile
from time import monotonic

root = Path(__file__).resolve().parent
ap = argparse.ArgumentParser()
ap.add_argument("--mathlib", type=Path, help="Prebuilt checkout at pinned revision")
ap.add_argument("--fresh", action="store_true", help="Replay transitive imports as well")
args = ap.parse_args()
wd = args.mathlib.resolve() if args.mathlib else root
package = wd if args.mathlib else wd / ".lake/packages/mathlib"
rev = subprocess.check_output(["git","rev-parse","HEAD"], cwd=package, text=True).strip()
if rev != "d13f23b723b8a846827a245b89c10fc7d3f11612":
    raise SystemExit("Incorrect mathlib revision")

def lake(*cmd):
    return subprocess.check_output(["lake","env",*cmd],cwd=wd,encoding="utf-8").strip()

tools = Path(lake("lean","--print-prefix")) / "bin"
version = lake("lean","--version")
if "version 4.34.1" not in version:
    raise SystemExit(version)
print(version, rev, flush=True)
paths = lake(sys.executable,"-c",'import os; print(os.environ["LEAN_PATH"])')
paths = os.pathsep.join(str((wd / part).resolve()) for part in paths.split(os.pathsep) if part)
modules = ['LocalCut','Reinsert']
assert set(m.stem for m in root.glob("*.lean")) == set(modules)
allowed = {"propext","Classical.choice","Quot.sound"}
import hashlib
with tempfile.TemporaryDirectory() as work:
    p = Path(work)
    # leanchecker uses Lean.findSysroot. Without LEAN_SYSROOT it invokes
    # "lean --print-prefix" in the temp directory, outside the elan project.
    # Pin its search root to the exact installation selected by Lake.
    env = dict(os.environ, LEAN_PATH=str(p)+os.pathsep+paths, LEAN_NUM_THREADS="3",
               LEAN_SYSROOT=str(tools.parent),
               PATH=str(tools)+os.pathsep+os.environ.get("PATH", ""))
    def run(*cmd):
        print("Running",*cmd,flush=True)
        start = monotonic()
        job = subprocess.run([str(tools/cmd[0])+(".exe" if os.name=="nt" else ""),*cmd[1:]],
            cwd=p, env=env, encoding="utf-8", errors="replace", stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT, creationflags=subprocess.BELOW_NORMAL_PRIORITY_CLASS if os.name=="nt" else 0)
        print(job.stdout.strip(),flush=True)
        if job.returncode:
            raise SystemExit("Failure in "+str(cmd))
        print("Completed in",round(monotonic()-start,1),"seconds",flush=True)
        return job.stdout
    def build(m):
        return run("lean","-j3","-DwarningAsError=true","-o",m+".olean",m+".lean")
    for m in modules:
        f = m+".lean"
        (p/f).write_bytes((root/f).read_bytes())
        src = (p/f).read_text(encoding="utf-8")
        if re.search(r"\b(sorry|axiom|admit|native_decide|unsafe|sorryAx)\b",src):
            raise SystemExit("Review prohibited token in "+f)
        print(hashlib.sha256((p/f).read_bytes()).hexdigest(),f,flush=True)
        out = build(m)
        theorem = {"LocalCut":"LocalCut.eliminate", "Reinsert":"Reinsert.comparison"}[m]
        expected = f"'{theorem}' depends on axioms: [propext, Classical.choice, Quot.sound]"
        if expected not in out or "sorryAx" in out:
            raise SystemExit("Unexpected axiom report for "+theorem)
        print("Axiom check passed for",theorem,flush=True)
    for m in modules:
        run("leanchecker", "-v", *(["--fresh"] if args.fresh else []), m)
    print("Kernel replay passed.",flush=True)
