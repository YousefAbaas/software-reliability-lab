# Software Reliability Lab

[![Tests](https://github.com/YousefAbaas/software-reliability-lab/actions/workflows/tests.yml/badge.svg)](https://github.com/YousefAbaas/software-reliability-lab/actions/workflows/tests.yml)

**An explainable static-analysis prototype for Python source code**  
*A student-led software-engineering study by Yousef Abbas*

<p align="left">
  <a href="COMMITTEE_BRIEF.md">Committee brief (English)</a> ·
  <a href="COMMITTEE_BRIEF_RU.md">Краткая справка (русский)</a> ·
  <a href="DEFENCE_NOTES.md">Presentation notes</a>
</p>

| Project profile | Details |
|---|---|
| Field | Software Engineering · Static Analysis · Secure Coding · Testing |
| Project type | Personal engineering study and research-stage prototype |
| Implementation | Python · standard-library AST · unittest |
| Comparison tools | Ruff 0.17.8 · Bandit 1.9.4 |
| Current evidence | 22 unit/CLI tests in the suite; 32 author-labelled synthetic cases; three pinned exploratory repositories; a 30-file bounded AST audit queue |
| Validation status | Reproducible runs recorded; independent second-review and real-world accuracy estimates remain pending |

> **Scope statement.** This project is a transparent engineering prototype, not a production security scanner or a peer-reviewed paper. Its rules identify selected syntax patterns for human review; a finding is not proof of a defect or vulnerability.

## 1. Research question

How far can a small, explainable Python AST analyser identify selected reliability- and security-relevant coding patterns without executing the inspected source files?

The project deliberately studies four narrow rules rather than claiming broad security coverage.

## 2. What the prototype checks

| Rule | Pattern detected | Why it matters |
|---|---|---|
| **SRL001** | Mutable list, dictionary, or set function defaults | A shared default object can preserve state across calls |
| **SRL002** | Bare `except:` handlers | Broad exception handling can hide unexpected failures |
| **SRL003** | Calls written with the bare callee name `eval` or `exec` | Name binding is not resolved; shadowed names may match and aliases are outside scope |
| **SRL004** | Selected calls written as `subprocess.<method>(..., shell=True)` | Import provenance is not resolved; the rule checks syntax, not whether the name is the standard-library module |

The analyser parses source with Python's standard-library `ast` module. It does not import or execute inspected project files. The rules are syntax-level heuristics; aliases, wrappers, control/data flow, and interprocedural behaviour are not comprehensively analysed.

## 3. Evaluation evidence

### Controlled, labelled micro-benchmark

The benchmark contains **32 hand-authored cases**: four positive examples and four negative controls for each rule. The same dataset was reproduced locally and in GitHub Actions; its SHA-256 digest is recorded in the results file.

| Rule | Prototype F1 | Ruff F1 | Bandit F1 |
|---|---:|---:|---:|
| SRL001 — mutable defaults | 1.000 | 1.000 | N/A |
| SRL002 — bare except | 1.000 | 1.000 | N/A |
| SRL003 — dynamic execution | 1.000 | 1.000 | 1.000 |
| SRL004 — shell-enabled subprocess | 1.000 | 1.000 | 1.000 |

**Interpretation:** these are results on a small, synthetic, author-labelled micro-benchmark. They verify behaviour on the selected examples; they are not estimates of accuracy on arbitrary repositories and do not show that the prototype is superior to Ruff or Bandit. Bandit is marked N/A where the benchmark has no directly corresponding check.

### Exploratory scan of pinned open-source repositories

The prototype, Ruff, and Bandit were run against fixed commits of three public Python repositories.

| Repository | Prototype findings | Ruff findings | Bandit findings |
|---|---:|---:|---:|
| `psf/requests` | 0 | 0 | 0 |
| `pallets/flask` | 3 | 2 | 2 |
| `pallets/click` | 0 | 0 | 0 |

The three Flask results are **candidate rule matches**, not established defects or vulnerabilities. The two dynamic-execution locations are also reported by Ruff and Bandit. The additional bare-except match is reported by the prototype under the selected rule mapping. Context notes are documented separately; independent adjudication is still pending.

### Bounded AST audit of unflagged files

A deterministic sample of **30 unflagged Python files** (10 from each repository) was parsed and screened. The recorded run reported zero in-scope AST candidates and zero parse errors. The second-pass script resolves only selected simple imports and module-level aliases. The sample contains only files with no finding from any prototype rule; it is not a rule-specific probability sample. The screen does **not** establish that the repositories contain no false negatives and must not be presented as a recall estimate.

## 4. Reproducibility and engineering checks

- The expanded suite contains **22 unit/CLI tests**; the current CI workflow runs them on Python 3.11, 3.12, and 3.13.
- The fixture smoke test produced the four expected rule findings and zero analysis errors.
- The CI evidence job runs the controlled benchmark, pinned repository scan, and bounded AST screen, then uploads JSON/Markdown results as a run-specific artifact.
- The pinned repository scan and AST sample audit have documented scripts and source revisions.
- [historical source-repository GitHub Actions run 61](https://github.com/YousefAbaas/YousefAbaas/actions/runs/52374435101) completed successfully on 28 December 2026, before this standalone export.
- The standalone repository's [latest recorded verification run (run 8)](https://github.com/YousefAbaas/software-reliability-lab/actions/runs/52852788991) passed on Python 3.11, 3.12, and 3.13 and completed the reproducibility-evidence job; see [the verification record](benchmark/REPRODUCED_RESULTS.md) for the run-specific artifact and results.

Run these commands from the standalone repository root:

```powershell
python -m unittest discover -s tests -v
python analyzer.py fixtures
python -m pip install -r benchmark/requirements.txt
python benchmark/run_benchmark.py
python benchmark/scan_open_source.py
python benchmark/ast_review_sample.py
```

The fixture command intentionally reports findings and returns exit code 1 when those findings are present; the expected output is four findings and zero analysis errors.

## 5. What this project demonstrates

- Translating narrowly defined software-quality concerns into explainable AST rules.
- Designing positive examples and negative controls for rule-level testing.
- Comparing a prototype with established tools using explicit rule mappings.
- Reproducing results against pinned source revisions and recorded tool versions.
- Separating syntactic rule matches from contextual judgements about actual risk.
- Reporting limitations instead of turning small-sample measurements into broad claims.

## 6. Current limitations and next validation step

The next research step is a blinded second-person review of the prepared file-rule sample and the three Flask candidates. Only after the review files are returned should raw agreement and Cohen's kappa be calculated; disagreements must be retained and adjudicated transparently. A defensible real-world precision/recall study would also need a rule-specific sampling frame that examines both flagged and unflagged code regions.

Until then, the project makes **no claim of independently validated real-world precision, recall, F1, or comparative superiority**.

## 7. Research materials

- [Committee brief — English](COMMITTEE_BRIEF.md)
- [Committee brief — Russian](COMMITTEE_BRIEF_RU.md)
- [Study note](STUDY.md) · [Research protocol and evidence boundaries](RESEARCH_PROTOCOL.md) · [Code review and quality audit](CODE_REVIEW.md)
- [Benchmark protocol](benchmark/README.md) · [Technical presentation notes](DEFENCE_NOTES.md)
- [Russian slide-by-slide presentation script](PRESENTATION_SCRIPT_RU.md)
- [Reproduced results and provenance](benchmark/REPRODUCED_RESULTS.md)
- [Citation metadata](CITATION.cff)
- [Local Windows reproduction record](benchmark/LOCAL_REPRODUCTION_2026-12-28.md)
- [Independent review package](adjudication/README.md) — reviewer instructions, blinded CSV templates, and pinned source-hash manifest.
- [Flask contextual review notes](adjudication/FLASK_CONTEXT_REVIEW.md)
- [Second-review form and instructions](adjudication/SECOND_REVIEW_FORM.md)

## 8. Development transparency

This is a personal engineering study. AI-assisted tools supported selected implementation and editorial tasks. The applicant ran and checked the documented local workflows and should be prepared to explain the code, test design, benchmark mappings, results, and limitations. This project is not represented as a peer-reviewed publication.
