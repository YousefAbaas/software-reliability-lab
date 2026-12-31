# Latest full verification record — 31 December 2026

This entry records the latest completed full CI run for the source, test matrix, reproducibility pipeline, and independent-review package immediately before this report-only refresh. The documentation-only update is checked by the subsequent GitHub Actions run.

- **GitHub Actions run:** [verification run 18](https://github.com/YousefAbaas/software-reliability-lab/actions/runs/52982326921)
- **Run ID:** `52982326921`
- **Verified source commit:** `e4941c8174a8e6beea8d211408dd674017e46fc4`
- **Evidence artifact ID:** `18336562229`
- **Artifact name:** `software-reliability-lab-evidence-52982326921`
- **Artifact digest (SHA-256):** `3ea5f982b2cfbb98e5e5a5a8da5726c0a37bf73e5f6d4551b0dafeb29d16fc06`
- **Environment:** Python 3.11.18, Linux x86_64
- **Comparison tools:** Ruff 0.17.8; Bandit 1.9.4
- **Controlled corpus:** 32 author-labelled cases; SHA-256 `2a14bf3cfb4e49a4672188b57b64dddcc5afa34705a08f0cde121b25ec2f27b2`

### Verification outcomes

| Gate | Result |
|---|---|
| Compile Python files | Passed |
| Unit/CLI test matrix — Python 3.11 | Passed |
| Unit/CLI test matrix — Python 3.12 | Passed |
| Unit/CLI test matrix — Python 3.13 | Passed |
| Ruff lint of analyser and tests | Passed |
| Controlled 32-case benchmark | Passed |
| Pinned public-repository scan | Passed |
| AST-aware screen of generated unflagged sample | Passed |
| Upload of JSON/Markdown evidence artifact | Passed |

The expanded unit/CLI suite contains **22 tests**. The successful CI workflow ran the test matrix and reproducibility evidence job, then retained the generated machine-readable reports in the linked run artifact.

### Current controlled benchmark

The CI rerun reproduced the previously documented per-rule results: the prototype and Ruff scored F1 = 1.000 on each rule's four positive and four negative author-labelled examples. Bandit scored F1 = 1.000 on the two comparable rule categories (SRL003 and SRL004); SRL001 and SRL002 remain N/A because the benchmark contains no corresponding Bandit checks. These scores only describe the 32 selected synthetic cases.

### Current exploratory repository scan

| Pinned repository | Prototype findings | Ruff findings | Bandit findings |
|---|---:|---:|---:|
| `psf/requests` | 0 | 0 | 0 |
| `pallets/flask` | 3 | 2 | 2 |
| `pallets/click` | 0 | 0 | 0 |

The three Flask outputs remain candidate syntax matches, not confirmed defects or vulnerabilities. The scan recorded zero analyser parse errors for all three repositories. The corpus is a small convenience selection, not a probability sample.

### Current bounded AST audit queue

| Repository | Eligible unflagged files | Selected files | AST candidates | Parse errors |
|---|---:|---:|---:|---:|
| `psf/requests` | 36 | 10 | 0 | 0 |
| `pallets/flask` | 77 | 10 | 0 | 0 |
| `pallets/click` | 125 | 10 | 0 | 0 |
| **Total** | **238** | **30** | **0** | **0** |

The manifest records source hashes and exclusion counts. This frame contains only files with no finding from any prototype rule; it is not a rule-specific probability sample. The AST screen is an automated candidate-discovery aid, not an independent human review. It must not be used to estimate recall or to claim the absence of false negatives.

**Independent review remains pending:** 120 file-by-rule review units and three Flask candidates are prepared for a second reviewer. No independent labels, inter-rater agreement, or adjudicated real-repository ground truth are claimed.

---

## Earlier reproduction record and detailed baseline

## Run provenance

- GitHub Actions workflow: [run 42](https://github.com/YousefAbaas/YousefAbaas/actions/runs/52362935598)
- Run ID: `52362935598`
- Scanned source commit: `889408a8feada3e0ef4aa59d1e256af175447783`
- Artifact ID: `18077688006`
- Artifact SHA-256: `2dd4634f786f4f8acd03eecd07d4f0e474901fbdcb58dd90b0a6923793de8670`
- Environment: Python 3.11.18, Ruff 0.17.8, Bandit 1.9.4
- Controlled corpus: 32 cases; dataset SHA-256 `2a14bf3cfb4e49a4672188b57b64dddcc5afa34705a08f0cde121b25ec2f27b2`

## Controlled micro-benchmark

| Tool | Rule | TP | FP | FN | TN | Precision | Recall | F1 |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Software Reliability Lab | SRL001 | 4 | 0 | 0 | 4 | 1.000 | 1.000 | 1.000 |
| Software Reliability Lab | SRL002 | 4 | 0 | 0 | 4 | 1.000 | 1.000 | 1.000 |
| Software Reliability Lab | SRL003 | 4 | 0 | 0 | 4 | 1.000 | 1.000 | 1.000 |
| Software Reliability Lab | SRL004 | 4 | 0 | 0 | 4 | 1.000 | 1.000 | 1.000 |
| Ruff | SRL001 | 4 | 0 | 0 | 4 | 1.000 | 1.000 | 1.000 |
| Ruff | SRL002 | 4 | 0 | 0 | 4 | 1.000 | 1.000 | 1.000 |
| Ruff | SRL003 | 4 | 0 | 0 | 4 | 1.000 | 1.000 | 1.000 |
| Ruff | SRL004 | 4 | 0 | 0 | 4 | 1.000 | 1.000 | 1.000 |
| Bandit | SRL003 | 4 | 0 | 0 | 4 | 1.000 | 1.000 | 1.000 |
| Bandit | SRL004 | 4 | 0 | 0 | 4 | 1.000 | 1.000 | 1.000 |

Bandit is not comparable for SRL001 and SRL002 because the benchmark does not include directly corresponding Bandit checks. The benchmark command now enables Ruff S102 (exec) as well as S307 (eval). An earlier run omitted S102 and produced an artificially lower SRL003 recall for Ruff; run 42 is the corrected run.

These perfect scores apply only to eight hand-authored examples per rule (four positive and four negative). They are not estimates of accuracy on arbitrary codebases and are not evidence of superiority.

## Exploratory scan of pinned real repositories

| Repository | Tool | SRL001 | SRL002 | SRL003 | SRL004 | Runtime (s) |
|---|---|---:|---:|---:|---:|---:|
| psf/requests | Software Reliability Lab | 0 | 0 | 0 | 0 | 0.094 |
| psf/requests | Ruff | 0 | 0 | 0 | 0 | 0.012 |
| psf/requests | Bandit | N/A | N/A | 0 | 0 | 0.550 |
| pallets/flask | Software Reliability Lab | 0 | 1 | 2 | 0 | 0.127 |
| pallets/flask | Ruff | 0 | 0 | 2 | 0 | 0.012 |
| pallets/flask | Bandit | N/A | N/A | 2 | 0 | 0.671 |
| pallets/click | Software Reliability Lab | 0 | 0 | 0 | 0 | 0.223 |
| pallets/click | Ruff | 0 | 0 | 0 | 0 | 0.015 |
| pallets/click | Bandit | N/A | N/A | 0 | 0 | 1.217 |

Pinned commits:
- `psf/requests`: `0829e2000fcdc6d2a9874b0d6810d597ae8aeae0`
- `pallets/flask`: `49943b5a94413a530761350f04e896f76e8d620e`
- `pallets/click`: `fb0a8e1a6283e5267478120a6cc0a01909fff3b0`

The three Flask candidates are documented in `../adjudication/flask_findings.csv`. The two dynamic-execution locations are also reported by Ruff and Bandit. The bare-except finding is reported only by the prototype under the selected mapping. These are candidate findings, not adjudicated defects or vulnerabilities.

## Unflagged-file audit queue

The same run generated a reproducible, stratified file sample:
- `psf/requests`: 36 eligible unflagged files; 10 selected.
- `pallets/flask`: 77 eligible unflagged files; 10 selected.
- `pallets/click`: 125 eligible unflagged files; 10 selected.

Each sample contains up to five files from `src/` and up to five from tests/docs/examples. The manifest includes source hashes and line counts. A first-pass literal-pattern screen found no obvious direct textual matches in the 30 selected files, but this is not an AST/context adjudication and no true-negative labels have been assigned. See `../adjudication/UNFLAGGED_SAMPLE_SCREENING.md`.

## Interpretation

The study now has a reproducible controlled comparison, a pinned real-repository scan, and a traceable manual-review queue. It still does **not** have independently adjudicated real-repository ground truth. Real-world precision, recall, F1, false-positive rate, and claims of comparative superiority must remain unreported until independent review and a defensible rule-specific sampling design are completed.


## Additional local reproduction record

A Windows PowerShell rerun of the unit tests, fixture smoke test, controlled benchmark, pinned repository scan, and AST sample screen is documented separately. See [LOCAL_REPRODUCTION_2026-12-28.md](LOCAL_REPRODUCTION_2026-12-28.md) for environment details, local outputs, scope limitations, and the pending independent-review status.
