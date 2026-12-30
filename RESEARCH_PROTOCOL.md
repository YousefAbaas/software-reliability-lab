# Research Protocol and Evidence Boundaries

**Project:** Software Reliability Lab  
**Study status:** exploratory engineering study. This document does not claim preregistration, peer review, or independent empirical validation.

## 1. Research question and scope

**Question:** Can a small, explainable Python AST prototype identify four explicitly defined syntax patterns, without importing or executing the files under inspection?

The unit of analysis is a Python source file. A finding is a rule match at a source location. A finding is not automatically a defect, exploit, or vulnerability.

The implementation uses Python's ast.parse and an ast.NodeVisitor. It does not import, execute, or evaluate the inspected source. This reduces execution risk but is not a sandbox or a defence against resource-exhaustion inputs.

## 2. Operational rule definitions

These definitions describe what the current implementation matches, not the full conceptual risk category.

| Rule | Current operational definition | Important boundary |
|---|---|---|
| **SRL001 — Mutable defaults** | A positional, positional-only, or keyword-only function default whose AST node is a list/dict/set literal or a direct call written as list(), dict(), or set(). Both synchronous and asynchronous functions are visited. | Does not resolve names bound to mutable objects, aliases, factory wrappers, or arbitrary expressions. |
| **SRL002 — Bare exception handler** | An ast.ExceptHandler whose type is None, corresponding to bare except:. | Does not judge whether the handler is intentional, immediately re-raises, or causes an actual reliability defect. |
| **SRL003 — Dynamic execution spelling** | A call whose callee is a bare AST name spelled eval or exec. | Name binding is not resolved. A locally shadowed name can still match; aliases and module-qualified forms such as builtins.eval are not covered by the core analyser. |
| **SRL004 — Shell-enabled subprocess spelling** | A call whose callee is an attribute of a bare name spelled subprocess, whose attribute is one of run, Popen, call, check_call, or check_output, and which contains the literal keyword shell=True. | Import provenance is not resolved. Module aliases, imported function aliases, wrappers, non-literal truth values, and data flow are outside the core rule. |

Every emitted finding has a relative path, line, rule ID, warning severity, and a human-readable message. All current rules emit warnings; severity is not a risk score.

## 3. Verification layers

### 3.1 Unit and CLI tests

The test suite is designed to verify implementation behaviour, not the quality of the rule definitions as a security standard. It covers:

- positive and negative examples for all four rules;
- positional-only, multiple, keyword-only, nested, and asynchronous defaults;
- supported subprocess method spellings and the literal shell=True boundary;
- syntax errors, partial directory results, and excluded cache directories;
- JSON output and CLI exit codes; and
- the non-execution property for inspected source files.

The test suite does not replace independent review, mutation testing, or real-world validation.

### 3.2 Controlled labelled micro-benchmark

The benchmark contains 32 hand-authored snippets: four positive cases and four negative controls for each rule. Labels are authored with the cases and are not blind or independently adjudicated. The corpus is therefore suitable for checking whether the implementation matches its own stated examples; it is not a representative sample of Python code.

The runner records a dataset SHA-256, Python/platform/tool versions, aggregate confusion counts and metrics, and case-level predictions. The exact case definitions live in benchmark/run_benchmark.py.

Comparator mappings are deliberately limited:

| Local rule | Ruff check(s) used | Bandit check(s) used |
|---|---|---|
| SRL001 | B006 | Not compared |
| SRL002 | E722 | Not compared |
| SRL003 | S102 and S307 | B102 and B307 |
| SRL004 | S602 | B602 |

These are the closest selected checks used by this experiment, not a claim that the tools implement identical semantics or scopes. Bandit is marked not comparable for SRL001 and SRL002 because no corresponding Bandit check is included in this benchmark. Tool-level metrics apply only to the curated cases and mappings above.

### 3.3 Exploratory pinned-repository scan

The current exploratory corpus comprises three public repositories at immutable commits:

| Repository | Pinned commit | Recorded licence identifier |
|---|---|---|
| psf/requests | 0829e2000fcdc6d2a9874b0d6810d597ae8aeae0 | Apache-2.0 |
| pallets/flask | 49943b5a94413a530761350f04e896f76e8d620e | BSD-3-Clause |
| pallets/click | fb0a8e1a6283e5267478120a6cc0a01909fff3b0 | BSD-3-Clause |

This is a small convenience corpus used to exercise the end-to-end workflow. It is not a probability sample, not representative of Python projects, and not a basis for population-level inference. The scanner records tool versions, runtimes, per-rule counts, candidate examples, and analysis errors. Findings from the scan are not ground truth.

### 3.4 Bounded audit queue of completely unflagged files

For each repository, the scan script constructs a reproducible queue from parseable, non-empty UTF-8 Python files that have no finding from any of the four prototype rules. A SHA-256 ordering of repository@commit:path selects up to five files under src/ and up to five from other Python locations. The manifest records selected file hashes and counts excluded by reason.

This queue is deliberately described as a bounded audit exercise. It is not a rule-specific probability sample: a file with a finding for one rule is excluded even if it might contain a missed instance of another rule. It therefore cannot support a recall estimate or population-level false-negative rate. The AST-aware second pass is a candidate-discovery aid, not human adjudication.

## 4. Independent-review protocol

The review package in adjudication/ contains 120 file-by-rule review units (30 files × four rules), three Flask candidate records, blank reviewer CSV templates, guidance, and an agreement calculator.

The intended process is:

1. Keep the author's provisional notes hidden from the independent reviewer.
2. Verify each selected file's pinned commit and SHA-256.
3. Apply the rule definitions in Section 2 without silently broadening them.
4. Record rule-match validity separately from contextual defect/security significance.
5. Preserve uncertain and not-assessable decisions.
6. Calculate raw agreement and Cohen's kappa only after both independent reviews are locked; report the category distribution and limitations alongside any coefficient.
7. Preserve initial reviews and disagreements, then create a separate adjudication record.

**Current status:** independent second review is pending. The CSV templates are intentionally blank. No real-repository precision, recall, F1, false-positive rate, or comparative-superiority estimate is currently supported.

## 5. Reproduction procedure

Run from the repository root with Python 3.11 (the CI evidence job uses this version):

    python -m compileall -q analyzer.py tests benchmark
    python -m unittest discover -s tests -v
    ruff check analyzer.py tests/test_analyzer.py --select E,F --ignore E402
    python analyzer.py fixtures
    python -m pip install -r benchmark/requirements.txt
    python benchmark/run_benchmark.py
    python benchmark/scan_open_source.py
    python benchmark/ast_review_sample.py

The fixture smoke-test is expected to return exit code 1 because it intentionally contains rule matches; its expected report is four findings and zero analysis errors. A parse/analysis error returns exit code 2. The controlled benchmark and scan generate machine-readable JSON and Markdown outputs under benchmark/. The open-source scan must run before ast_review_sample.py, because it creates the deterministic sample manifest.

CI uploads generated outputs as a run-specific artifact rather than committing environment-dependent output files to the repository. The dependency versions used for comparator runs are pinned in benchmark/requirements.txt.

## 6. Threats to validity

- **Construct validity:** AST matches are syntax proxies, not proof of harmful behaviour. eval/exec can be intentional or shadowed; a shell-enabled process call may use trusted fixed input.
- **Implementation validity:** the core analyser does not resolve imports, aliases, symbol bindings, data flow, control flow, types, or interprocedural behaviour. It can both miss patterns and report syntactic false positives.
- **Benchmark validity:** the 32 cases are small, hand-authored, and labelled by the project author. Perfect scores on these cases do not imply general accuracy.
- **Comparator validity:** Ruff and Bandit checks have their own rule semantics and configuration. The selected mappings are approximate comparisons, not identical implementations.
- **Selection validity:** the three repositories are a convenience corpus. The 30-file audit queue excludes every file with any prototype finding and is not suitable for estimating recall.
- **Reviewer validity:** no independent reviewer labels or adjudicated real-repository ground truth have been returned yet.
- **Reproducibility:** pinned commits and dependencies reduce drift, but external hosting availability, operating system, Python version, and tool behaviour can still affect a run. Record the run ID and artifact for every reported reproduction.
- **Resource safety:** AST parsing does not execute project code, but parsing arbitrarily large or deeply nested untrusted files is not hardened against resource exhaustion. Do not expose this prototype as a public scanning service.

## 7. Research integrity

This is a personal engineering study and research-stage prototype, not a peer-reviewed paper or production security product. AI-assisted tools supported selected coding and editorial tasks. The applicant should be able to explain the implementation, tests, data, comparator mappings, results, and limitations. No novelty or independent validation claim is made.

## 8. Technical references

- Python AST documentation: https://docs.python.org/3.11/library/ast.html
- Python subprocess documentation: https://docs.python.org/3.11/library/subprocess.html
- Python built-in functions: https://docs.python.org/3.11/library/functions.html
- Ruff B006: https://docs.astral.sh/ruff/rules/B006/
- Ruff E722: https://docs.astral.sh/ruff/rules/E722/
- Ruff S102: https://docs.astral.sh/ruff/rules/S102/
- Ruff S307: https://docs.astral.sh/ruff/rules/S307/
- Ruff S602: https://docs.astral.sh/ruff/rules/S602/
- Bandit B602: https://bandit.readthedocs.io/en/latest/plugins/b602_subprocess_popen_with_shell_equals_true.html
