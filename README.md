# The joint spectrum of uniform intermediate exponents

**Robin Gounder** (Vaionex Corporation) and **Samuel Schmidt** (Vaionex Corporation and Cornell University)  
Preprint dated 14 December 2026 · [Read the paper](output/pdf/Gounder-Schmidt-2026-Uniform-Intermediate-Exponents.pdf) · [LaTeX source](Gounder-Schmidt-2026-Uniform-Intermediate-Exponents.tex) · [Release v1.0.0](https://github.com/Kohze/uniform-intermediate-exponents/releases/tag/v1.0.0)

The paper gives a criterion for simultaneous realization of the uniform intermediate Diophantine exponents in arbitrary dimension. It also determines how many ordinary exponents can be infinite for each feasible uniform tuple. The finite values of the ordinary exponents remain a separate problem.

This AI-assisted preprint is open for independent mathematical review. Lean checks the finite comparison and scalar elimination described in the appendix. The full spectrum theorem relies on the written proof.

For correspondence contact [Robin Gounder](mailto:robin@vaionex.com). Please cite Gounder and Schmidt (2026), *The joint spectrum of uniform intermediate exponents*, v1.0.0.

## Verify the downloads

The release includes a named PDF and a ZIP containing the same PDF together with the sources at the release tag. Compare each download's SHA-256 with the release asset `SHA256SUMS.txt`. Extract the ZIP and run `python verify.py` from its top-level folder. The manifest inside the ZIP covers the individual files, including the Lean sources and their recorded kernel replay log.

### Replaying the original release

The paper and the two Lean theorem statements are unchanged on `main`. The [first GitHub run](https://github.com/Kohze/uniform-intermediate-exponents/actions/runs/49348814479) compiled both declarations and then stopped when Lean's checker could not locate the toolchain outside the project. On `main`, the replay script sets the Lean installation directory explicitly. The source comment in `Reinsert.lean` now refers to Lemma 3. The witness program also computes prefix sums in one pass.

To replay the **original v1.0.0 ZIP** without changing any file covered by its manifest, follow the Lean dependency setup below. From its `lean` directory use `lake env python replay.py --fresh` for the final command. This passes the project toolchain to the checker even when elan has no global default.

With the GitHub CLI you can also verify GitHub's signed release attestation and compare the PDF against it. Run these commands from the extracted bundle root.

```text
gh release verify v1.0.0 --repo Kohze/uniform-intermediate-exponents
gh release verify-asset v1.0.0 output/pdf/Gounder-Schmidt-2026-Uniform-Intermediate-Exponents.pdf --repo Kohze/uniform-intermediate-exponents
```

## Exact membership calculator

Use Python 3.10 or later. No third-party packages are needed for the decision program. Supply uniform exponents from simultaneous through dual, using fractions or "inf".

```text
python local_test.py 3/5 8/3 10
python local_test.py 3/5 5/2 10
python local_test.py 3/5 9/4 10
python local_test.py 1/2 2 inf
```

The first tuple fails cut 3. The possible counts of infinite ordinary exponents for the next three examples are 1–3, 0–3 and 2–3 respectively. If the count is m, the last m ordinary exponents are infinite. The program does not prescribe the values of the other ordinary exponents. The criterion takes linearly many arithmetic operations. The cost of exact rational arithmetic depends on the lengths of its inputs.

For explicit uniform witnesses use the separate quadratic control program.

```text
python spectrum.py 3/5 9/4 10
```

Each row supplies a separate witness in increasing prefix order. A displayed witness having zero entries does not rule out a different positive witness.

## Tests

For the full set of tests, run the following from the bundle root in a Python 3.11 virtual environment. The recorded runs used Python 3.11.5 with NumPy 1.26.4 and SciPy 1.11.1 for linear programming. The trace tests use the Python standard library alone.

```text
python -m pip install -r requirements.txt
python check.py
python check_local.py
python check_trace.py
python check_vertices.py
```

The recorded output is in checks.txt. The three-dimensional grid appears twice because two implementations use it. It is the same grid. The linear programs are floating-point controls. The other finite tests use rational arithmetic. The trace simulation follows Proposition 9 and tests Corollary 10. None of these simulations proves convergence or supplies a formal proof of a spectrum theorem.

The [GitHub Actions workflow](.github/workflows/verify.yml) runs the Python suites and the two Lean checks in separate jobs on pushes to `main`. See [workflow runs](https://github.com/Kohze/uniform-intermediate-exponents/actions/workflows/verify.yml) for results by commit.

The additional vertex test on `main` enumerates contact faces of the ordered simplex in dimensions 2 through 4 with integer determinants. It independently checks membership and the minimum count under the witness criterion on 4,922 distinct profiles. This test is absent from the original release ZIP.

## Lean

| Checked declaration | What the proof covers |
| --- | --- |
| [Reinsert.comparison](lean/Reinsert.lean) | The endpoint inequalities for a finite sequence of exchanges in the argument for Lemma 3 |
| [LocalCut.eliminate](lean/LocalCut.lean) | The scalar feasibility equivalence used in Lemma 5 |

[Kernel replay log](lean/verification.txt) · [Verification script](lean/replay.py)

The realization construction, passage to limits and deduction of Theorem 1 are given in the paper. Neither Lean declaration asserts Theorem 1.

The recorded check used Lean 4.34.1 and Mathlib at commit `d13f23b723b8a846827a245b89c10fc7d3f11612`. The appendix specifies the scope of each checked inequality. The replay script checks the pinned Mathlib revision and Lean version, works in an isolated temporary directory and audits the axioms before kernel replay. With a prebuilt Mathlib checkout at the pinned revision, replace PATH_TO_MATHLIB in this command.

```text
python lean/replay.py --mathlib PATH_TO_MATHLIB --fresh
```

Alternatively run these commands from the lean folder with elan, git, Python and network access. The cache step can require substantial disk space.

```text
lake update
lake exe cache get Mathlib.Basic.Real.Basic Mathlib.Algebra.Order.Field.Basic Mathlib.Algebra.BigOperators.Group.List.Lemmas Mathlib.Tactic.Linarith
python replay.py --fresh
```

The distributed verification log contains the SHA-256 of both Lean sources. The full construction, its application to real vectors and the limit arguments are outside these files.

## PDF build

Use XeLaTeX with Times New Roman and the packages listed in the LaTeX source. Run from the bundle root.

```text
python build.py
```

The build script checks the final log on the third pass. Verify the distributed checksums before rebuilding, since a local build may change PDF metadata.
