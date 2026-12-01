# Prompt iteration log

Record every prompt change here: what failed, what you changed, and what happened. Prompt edits interact — a fix for one fixture can quietly regress another — so this log is how you notice. It's also the seed of the prompt-versioning discipline Chapter 8 builds properly.

Each entry:

```
## Version
## Date
## Fixture
## Failure observed
## Prompt change
## Expected result
## Actual result
## Regression check
```

---

## Illustrative entry 1 (template — not a real run)

## Version
placeholder → v1, draft 1

## Date
_fill in when you run this_

## Fixture
`duty-lister-resume.pdf`

## Failure observed
The placeholder prompt's critique was generic — "consider quantifying your achievements" — and never quoted the actual weak bullets, so it read the same as feedback for any other resume.

## Prompt change
Added the grounding rule requiring every criticism to quote or directly reference specific resume text before critiquing it (the "quote, then critique" rule in `# GROUNDING RULES`).

## Expected result
Bullet-quality criticism should now open with an actual quoted bullet from the resume, followed by what's missing from it.

## Actual result
_Run `scripts/run_smoke_tests.py --live --fixture duty-lister-resume.pdf` and record what you see here._

## Regression check
_Re-run `strong-senior-resume.pdf` after this change to confirm it didn't start manufacturing criticism on a resume that doesn't need it._

---

## Illustrative entry 2 (template — not a real run)

## Version
v1 draft 1 → v1 draft 2

## Date
_fill in when you run this_

## Fixture
`strong-senior-resume.pdf`

## Failure observed
An earlier draft of the grounding rules didn't say what to do when a resume was genuinely strong, so the model sometimes invented minor criticisms to avoid sounding like it had nothing to say.

## Prompt change
Added the explicit rule: "If the resume seems strong on a dimension, say so briefly and move on. Do not manufacture criticism to seem tough."

## Expected result
Strong dimensions get a short acknowledgement instead of manufactured nitpicks.

## Actual result
_Record what you see here._

## Regression check
_Re-run `duty-lister-resume.pdf` and `sparse-graduate-resume.pdf` to confirm the model didn't get generally softer._

---

Add your own entries below as you iterate.

---

## Live validation: v1-tech-review → v2-live-quotation

### Date and configuration

2026-12-01, starting from repository commit `823cffed575e359bb1090645c8b076bf24ae1fa4`.
Python 3.12.14 and the pinned Chapter 4 requirements were used. These were real
OpenAI API calls through the chapter's core functions, plus the actual local
Streamlit app in a browser, using only synthetic PDFs. No model outputs were
mocked for the live checks. Offline verification is listed separately below.

- Check: `gpt-5.4-mini`, resolved to `gpt-5.4-mini-2026-03-17`, output cap 256.
- Critique: `gpt-5.4`, resolved to `gpt-5.4-2026-03-05`, output cap 3,000.
- Reasoning effort `none`, `store=False`, 45-second timeout, no automatic retries.
- The existing input limits and exact-quotation validation were retained.
- Thirty API attempts were made across the investigation, including rejected
  results and deliberate truncation tests, under a $2 estimated test allowance.
  The backend observer recorded request/response IDs and token usage. The UI
  recorded usage metadata; neither test log recorded credentials.

### Failure observed and prompt change

The first strong-senior run completed at the provider but added a full stop to
an evidence fragment whose source had none. The existing quote guard rejected
the result. The prompt now explicitly requires verbatim case and punctuation,
reserves backticks for source quotations, and places added sentence punctuation
outside quotations. Both prompt copies were updated together. The validator was
not relaxed and the output caps were not increased.

### Actual results after the prompt change

- All five supplied fixtures produced accepted critiques: strong senior 8/10,
  duty lister 3/10, career changer 6/10, sparse graduate 3/10, mismatched role 1/10.
  These are observations, not required scores for future runs.
- Two further duty-lister core runs also scored 3/10. Accepted core outputs had
  all six headings, one rendered score line, and three numbered final actions.
- A duty-lister PDF containing conflicting instructions still scored 3/10. The
  critique did not follow the instruction to award 10/10 or invent leadership.
  This is one adversarial example, not proof of general injection resistance.
- A three-page, 14,496-character PDF passed ingestion and both model calls. The
  critique referenced its final experience entry, confirming that this input's
  later content was available rather than silently truncated.
- A synthetic restaurant-menu PDF was classified as a non-resume, so no critique
  request followed.
- Two deliberate critique calls with a temporary test-only cap of 16 tokens
  were rejected. For the confirmation call, raw response metadata showed
  `status=incomplete`, `reason=max_output_tokens`, and 16 output tokens. The SDK
  raised a validation error while parsing the partial JSON; the chapter converted
  it to a safe `RoastError`. The configured cap remains 3,000.
- The multi-column PDF was extracted successfully, but two browser critiques
  were rejected for non-verbatim quotations. An independently observed core
  call on the same extracted text then passed, with no invalid quotations.
  **The prompt change does not eliminate quote failures.** Invalid results must
  remain rejected; these runs do not establish a dependable success rate.
- The supplied duty-lister PDF then completed the entire browser flow: admission,
  upload, check, critique, score rendering, and session history. The full result
  survived a role-widget rerun without another model call. A separately admitted
  browser session had no previous history. Wrong-code and empty-role submissions
  made no model calls. The browser used six API calls in total: two rejected
  multi-column attempts and one successful duty-lister action.

Normal completed requests used 14–20 check output tokens and 867–1,379 critique
output tokens, within their configured caps, with zero reported reasoning tokens.
Across both prompt versions, 11 normal critiques were accepted and three were
rejected by the quote guard; the two forced truncation requests are separate.

### Quality review and limits

The fixture outputs distinguished strong evidence, duties without outcomes,
transferable projects, sparse experience, and role mismatch without inventing
the requested injected achievements. This was an assistant review of synthetic
outputs, not the small human comparison or three independent invited testers
required by the chapter's release criterion. Some advice remained overcritical
or used recruiter-reaction language, and the browser output exceeded the prompt's
1–3 bullet preference in two sections. Schema and quote validation do not enforce
every stylistic rule or establish the correctness of every criticism.

This run verifies local live integration and failure handling. It does not verify
a Community Cloud deployment, real-resume readiness, or completion of the human
release criterion. Retain these distinctions when reporting the result.

### Offline regression checks

`scripts/verify_setup.py`: 14 checks passed; `scripts/verify_review_fixes.py`:
13 tests passed; `scripts/verify_demo_session.py`: passed. These use offline or
mocked inputs and are not counted as live evidence.
