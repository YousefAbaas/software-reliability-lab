# Code Review and Quality Audit

**Scope:** review of the current standalone repository source, tests, benchmark scripts, review templates, and committee-facing claims.  
**Purpose:** improve explainability and reproducibility for academic review, not to certify the tool as secure or production-ready.

## Executive assessment

The prototype is small and understandable. It uses Python's standard-library AST parser and does not import or execute inspected source files. Its strongest evidence is currently engineering-process evidence: explicit syntax rules, tests, pinned inputs, a deterministic synthetic benchmark, and a CI workflow.

The evidence does **not** establish real-world detection accuracy. The real-repository scan is descriptive, the 32 labels are author-authored, and the independent review templates remain uncompleted.

## Findings from the audit

| Area | Observation | Treatment |
|---|---|---|
| Rule precision of wording | SRL003 and SRL004 are syntactic spelling/shape checks; the core analyser does not resolve name provenance. | Rule definitions and protocol state the exact AST shape and known false-positive/false-negative boundaries. |
| Test coverage | The original 11 tests did not cover positional-only defaults, nested/async functions, directory exclusions, partial errors, or source non-execution. | Expanded the suite to cover those behaviours and the literal shell=True boundary. |
| Benchmark traceability | Aggregate metrics alone make it difficult to inspect which case each tool flagged. | The benchmark JSON now records a per-case label and per-tool prediction in addition to aggregate metrics. |
| Sample transparency | The unflagged-file selection excluded files with any finding, while exclusion reasons were not reported. | The sampling manifest now describes its narrow frame and records exclusions by reason. It is explicitly not a recall sample. |
| CI claim accuracy | The earlier standalone workflow ran only unit tests although study documentation described a broader reproducibility process. | CI is aligned to execute tests, lint, the controlled benchmark, the pinned scan, and the bounded AST screen, then upload run-specific outputs. |
| Scientific claims | Perfect scores on 32 author-labelled snippets and raw scan counts could be misread as general accuracy or vulnerability evidence. | Committee materials and this protocol restrict those claims and keep independent review status visible. |

## Core implementation boundaries

1. **SRL001:** catches direct list/dict/set literals and direct list(), dict(), set() calls in function defaults. It does not resolve a name such as DEFAULT = [].
2. **SRL002:** catches bare except: exactly. It does not decide whether a handler is harmful in context.
3. **SRL003:** flags calls whose callee is a bare name spelled eval or exec. It does not establish that the name resolves to the built-in.
4. **SRL004:** flags selected attributes written as subprocess.<method>(..., shell=True). It does not verify that subprocess refers to the standard-library module.

## Engineering checks added

- Expanded automated tests from 11 to 22 cases.
- Added tests for positional-only/multiple defaults, async and nested functions, syntactic shadowing behaviour, literal boolean handling, all supported subprocess methods, ignored cache directories, mixed parse outcomes, clean/error CLI exit codes, and the non-execution property.
- Added per-case benchmark outcomes to the JSON report.
- Added platform metadata and explicit exclusion counts to the exploratory file-sampling manifest.
- Added a repeatable CI evidence job for the test/lint/benchmark/scan pipeline and artifact upload.

## Remaining work — not represented as completed

- Independent reviewer must return the completed forms in adjudication/; do not fill these forms on their behalf.
- A future rule-specific sampling frame must include code regions not selected solely because the prototype emitted zero findings.
- Name/import resolution and alias-aware analysis may be evaluated as a future version, with new tests and a separate benchmark revision.
- A size/resource limit and a clearly defined policy for exceptionally large or deeply nested files are recommended before any service-style use.
- Mutation testing, type checking, packaging, and support for additional Python versions are optional future engineering improvements.

## Review conclusion

The repository is suitable for presentation as a **student-led, research-stage engineering prototype** with documented verification and explicit limitations. It should not be presented as a validated vulnerability scanner, a peer-reviewed study, or a tool that outperforms Ruff or Bandit.
