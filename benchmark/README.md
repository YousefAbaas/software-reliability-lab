# Benchmark protocol

## Purpose
This benchmark compares the Software Reliability Lab prototype with Ruff and Bandit on a small, labelled, deterministic set of Python source cases.

It is a controlled micro-benchmark, not a representative sample of real-world repositories. Its purpose is to verify implemented rules against explicit positive and negative examples and make tool-coverage differences visible.

## Dataset
The runner generates 32 isolated Python files:
- 8 cases for mutable defaults (4 positive, 4 negative).
- 8 cases for bare exception handlers (4 positive, 4 negative).
- 8 cases for direct dynamic execution (4 positive, 4 negative).
- 8 cases for selected subprocess calls with shell=True (4 positive, 4 negative).

Each case contains one target pattern or negative control. Labels and source snippets are declared by the project author in run_benchmark.py and have not been independently adjudicated. The script prints a SHA-256 digest of the canonical case list and stores case-level labels and predictions in results.json.

## Compared tools and rule mapping
- Software Reliability Lab: SRL001-SRL004.
- Ruff 0.17.8: B006 (SRL001), E722 (SRL002), S102 and S307 (SRL003), and S602 (SRL004). The benchmark explicitly enables all mapped rules; omitting S102 would systematically miss the `exec` half of SRL003 and unfairly depress Ruff recall.
- Bandit 1.9.4: B102 (exec), B307 (eval), and B602 (shell-enabled subprocess). Bandit is marked not comparable for the other categories rather than treating missing rule coverage as a false negative.

These mappings are benchmark-specific; they do not imply identical tool scope or semantics. The local SRL003 and SRL004 implementations are syntactic checks and do not resolve symbol or import provenance.

## Reproduce
From the repository root:

    python -m pip install -r benchmark/requirements.txt
    python benchmark/run_benchmark.py

The script writes results.json and RESULTS.md beside itself. The CI evidence job uploads these files with the scan outputs as a run-specific artifact. The latest reproduced outputs and their run provenance are summarized in REPRODUCED_RESULTS.md.

## Metrics
For each comparable tool/rule pair, the runner reports TP, FP, FN, TN, precision, recall, and F1. Each category has only four positive and four negative examples, so metrics are descriptive and highly sensitive to individual cases. No confidence interval or generalisation claim is made.

## Validity and next study
Labels are hand-authored expected outcomes, not independent expert adjudications. Cases are small and synthetic, so they do not capture aliases, context, interprocedural flows, framework behaviour, or project-level configuration. A stronger follow-up should sample real repositories at pinned commit hashes, pre-register inclusion criteria, and have reviewers independently adjudicate findings before calculating project-corpus metrics.

## Exploratory scan of real repositories

The companion script scan_open_source.py checks out three public Python projects at immutable commits and scans them with the prototype, Ruff, and Bandit:

- psf/requests at 0829e2000fcdc6d2a9874b0d6810d597ae8aeae0 (Apache-2.0).
- pallets/flask at 49943b5a94413a530761350f04e896f76e8d620e (BSD-3-Clause).
- pallets/click at fb0a8e1a6283e5267478120a6cc0a01909fff3b0 (BSD-3-Clause).

Ruff is invoked with an explicit rule selection and `--isolated`, so repository-specific Ruff configuration does not silently change the comparison between projects. This makes the scan more consistent, although the rule mappings remain approximate and tool semantics are not identical.

Run it after installing the pinned requirements:

    python benchmark/scan_open_source.py

It writes OPEN_SOURCE_SCAN.json and OPEN_SOURCE_SCAN.md. The report includes exact commits, tool versions, per-rule finding counts, a small sample of findings, scan runtimes, and custom-analyser parse errors. Bandit categories without corresponding rules are marked N/A.

This scan is exploratory: no finding has yet been independently adjudicated as a true or false positive. Counts and runtimes are descriptive only; they do not establish precision, recall, superiority, or defect prevalence. The CI evidence job runs this scan and the AST-aware sample screen, then uploads their outputs with the controlled benchmark artifacts.


## Reproducible sample of unflagged files

The real-repository scanner also creates `UNFLAGGED_SAMPLE.json` and `UNFLAGGED_SAMPLE.md`. For each repository, it excludes files that produced at least one finding from the custom analyser, then stratifies the remaining parseable, non-empty Python files into production source (`src/`) and other Python locations. Within each stratum it orders files by SHA-256 of `repository@commit:path` and selects up to five from each. The manifest records eligible population sizes by stratum, selected paths, line counts, and source-file SHA-256 digests. The JSON and Markdown manifests now record exclusions by reason. This gives reviewers a reproducible, bounded queue for searching for missed in-scope patterns. A sampled file is not automatically a true negative: it must be inspected and any missed target instances recorded. Do not estimate recall until the sample has been reviewed and the sampling frame and review outcomes are documented.

This is a preliminary stratified file-level audit queue, not a statistically valid recall estimator. Files that contain any custom finding are excluded from this particular unflagged frame, so the sample cannot reveal additional missed instances inside already-flagged files. The frame is not rule-specific and must not be used to estimate recall. Parse-error, unreadable, non-UTF-8, empty, and excluded-directory counts are recorded separately in the manifest. A proper recall study must define rule-specific sampling units (for example, functions or independently reviewed code regions), inspect both flagged and unflagged units, and preserve the inclusion probabilities.
