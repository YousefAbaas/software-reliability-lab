# Independent second-review form

**Purpose:** independent, blind review of the 30-file unflagged sample and the three Flask candidates. This form is intentionally separate from the author's provisional labels.

## Reviewer instructions

- Record your decisions before seeing `flask_findings.csv` or the author's screening notes.
- Use the exact pinned commits and verify each file's SHA-256 against `UNFLAGGED_SAMPLE_MANIFEST.csv`. Confirm the computed hash matches the prefilled `source_sha256` value in the sample CSV, then set `source_sha256_verified` to `yes` or `no`.
- Review the full file, not just text-search hits. Use Python's AST (or an equivalent parser) and inspect surrounding control/data flow.
- Apply the operational definitions in `REVIEWER_GUIDE.md`. Do not broaden the rules silently.
- Keep **rule-match validity** separate from **defect/security significance**.
- Do not infer a vulnerability merely from `eval`/`exec`, and do not infer safety merely because a use appears intentional.
- Preserve uncertain / not-assessable decisions. Do not force a binary label.

## Part A — unflagged sample review

Complete one row per file and rule. In the CSV column `reviewer_label`, use exactly one of: `match_found`, `no_match_found`, `uncertain`, `not_assessable`. These are the agreement categories consumed by `calculate_agreement.py`. For this unflagged sample, `match_found` means a manually verified in-scope construct that the prototype did not report (a candidate false negative); `no_match_found` means no in-scope construct was found in the reviewed file for that rule. Do not write TP/TN into this column.

| Repository | Pinned commit | File path | Source SHA-256 verified? | Rule | AST construct / line(s) | Alias or multiline form? | Prototype missed it? | Reviewer label | Evidence / rationale |
|---|---|---|---|---|---|---|---|---|---|
| | | | | SRL001 | | | | | |
| | | | | SRL002 | | | | | |
| | | | | SRL003 | | | | | |
| | | | | SRL004 | | | | | |

### AST inspection checklist

- **SRL001:** inspect positional, positional-only, keyword-only, and async function defaults, including multiline expressions. The current rule covers list/dict/set literals and direct `list()`, `dict()`, or `set()` constructor calls. Alias-based defaults and more complex mutable expressions are out of scope: note them separately, but do not label them `match_found` or count them as false negatives.
- **SRL002:** inspect every `ast.ExceptHandler`, including nested handlers and multiline bodies. Distinguish bare handlers from typed handlers; record immediate `raise`, conditional re-raise, suppression, logging, and cleanup separately.
- **SRL003:** inspect direct calls whose callee is the bare name `eval` or `exec`, including multiline call expressions. Imported aliases, module-qualified calls such as `builtins.exec`, reflection, and wrappers are outside the current rule; note them separately, but do not count them as false negatives.
- **SRL004:** inspect direct calls on the name `subprocess`, including multiline calls, keyword-order variations, and literal `shell=True`. Imported module/function aliases, wrappers, other APIs, and non-literal `shell` values are outside the current rule; record them as out-of-scope observations rather than false negatives.

## Part B — Flask candidate review

Review each candidate without seeing the primary review labels. For each, answer both the syntactic and contextual questions.

| Finding ID | Exact commit/path/line | Rule match? (TP/FP/uncertain) | Intended framework behaviour? | Input/config provenance | Trust boundary | Concrete defect/vulnerability evidenced? | Context label | Confidence | Source evidence and rationale |
|---|---|---|---|---|---|---|---|---|---|
| FLASK-001 | pallets/flask @ 49943b5a94413a530761350f04e896f76e8d620e; src/flask/app.py:1662 | | | | | | | | |
| FLASK-002 | pallets/flask @ 49943b5a94413a530761350f04e896f76e8d620e; src/flask/cli.py:1022 | | | | | | | | |
| FLASK-003 | pallets/flask @ 49943b5a94413a530761350f04e896f76e8d620e; src/flask/config.py:209 | | | | | | | | |

## Part C — reviewer declaration

- Reviewer identifier (or pseudonym):
- Date:
- Python version / parser:
- Review environment:
- Were the primary labels hidden until submission? yes / no
- Files not reviewed and reason:
- Conflicts of interest / prior familiarity with the code:
- Signature or confirmation:

## Submission and analysis

Return a completed copy of `SECOND_REVIEW_SAMPLE.csv` and `SECOND_REVIEW_FLASK.csv` as separate files, together with this declaration. Keep the original templates unchanged. In the sample CSV, preserve the supplied `unit_id` values and fill `reviewer_label` using the exact categories above; in the Flask CSV, fill `rule_match_label` with `TP`, `FP`, or `uncertain`. Include evidence and rationale for every non-empty decision. The coordinator will preserve both raw reviews, calculate pre-adjudication agreement, then create a separate adjudication record for disagreements. Do not send the completed forms to the primary reviewer before both independent reviews are locked.
