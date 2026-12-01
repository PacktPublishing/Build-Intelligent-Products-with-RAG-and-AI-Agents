# Chapter 4: Building the MVP

ResumeRoast is an invited synthetic-data demo. It critiques extracted resume text for a target role and returns a validated 1–10 coaching score and Markdown critique. It does not predict interviews or assess the original PDF layout.

The eight-box contract is in [resumeroast-prd.md](resumeroast-prd.md). This chapter deliberately uses no retrieval database or agent. Chapter 5 teaches local rubric retrieval; Chapter 6 teaches bounded model-directed tools. A known sequence of API calls alone does not need an agent.

## Data boundary

The hosted UI collects no email and does not load CSV records by an address supplied by a visitor. Each active Streamlit session has its own history and full critique bodies. Ordinary widget reruns retain feedback; browser refresh, a new session, or an app restart can clear it. This is stated in the UI. Use only the supplied synthetic fixtures.

`storage.py` remains a separate local CSV exercise with fictional email labels. It is not imported by the hosted app. Verified accounts, durable storage, ownership checks, and retention/deletion behavior must arrive together before a release collects real resumes or promises cross-session history; see Chapter 7.

## Install

Use Python 3.12 locally and in Community Cloud. Check current package support before changing that version.

```bash
cd chapter-04-mvp
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

On Windows, use `py -3.12 -m venv .venv` and `.venv\Scripts\activate` instead. Confirm the active environment with `python --version`.

## Configure

Copy `.streamlit/secrets.example.toml` to `.streamlit/secrets.toml` and set both `OPENAI_API_KEY` and a long random `DEMO_ACCESS_CODE`. Never commit this file. Share the demo code privately with invited testers. The code restricts admission; it does not authenticate a person or authorize stored-record access.

Core functions accept an injected client and do not import Streamlit. For terminal calls, set `OPENAI_API_KEY` in your local environment without committing it or posting it in logs. Then run:

```bash
python test_roast.py
python scripts/run_core_action.py --pdf smoke-tests/duty-lister-resume.pdf --role "Marketing Manager"
```

These commands make billed requests. The second runs both the heuristic check and the critique when accepted. `test_roast.py` isolates the critique call.

## Models and budgets

`config.py` contains `gpt-5.4` and `gpt-5.4-mini` as documented examples, not benchmark winners or a guarantee of account access. Check [the critique model](https://developers.openai.com/api/docs/models/gpt-5.4) and [the check model](https://developers.openai.com/api/docs/models/gpt-5.4-mini), supported settings, current rates, and your account before testing another configuration. The examples use reasoning effort `none`; enabling reasoning requires checking the shared reasoning-and-visible-output budget.

Every API request has a tokenizer content check with a schema/framing reserve, an output cap, a 45-second timeout, and no automatic retries. Provider usage metadata is logged without resume content. Estimate the full action by summing the check and critique calls, including billable reasoning where applicable; a single critique-call illustration is not the whole unit cost.

In the hosted UI, `demo_budget.py` reserves one slot before every paid attempt, under a lock shared by sessions through `st.cache_resource`. The default is 20 attempted calls per process lifetime. Refreshing a visitor session does not reset it; restarting or rebuilding the process does. It is a small-demo admission limit, not a durable monetary cap or protection across replicas. Monitor the provider dashboard against the test budget, pause access at the threshold, and review spend before any restart. Do not reset merely to bypass the limit. No production rate limiter or billing enforcement is claimed.

## Run and verify

```bash
streamlit run app.py
python scripts/verify_review_fixes.py
python scripts/verify_demo_session.py
python scripts/run_smoke_tests.py
```

The two verification scripts use synthetic and mocked input with no live API calls. They cover parser refusals, bounds, strict boolean/score parsing, completion/refusal handling, fabricated quotes, atomic admission, and UI admission/session/rerun behavior. The smoke runner is a free dry run by default.

For actual model-quality review:

```bash
python scripts/run_smoke_tests.py --live
```

Read every output against `smoke-tests/expected-behaviour.md`. Include a fixture containing conflicting instructions, a multi-column export, repeated runs for score stability, and a small human comparison. A schema does not guarantee truth, the correctness of a criticism, or injection resistance. Rerun the same set after prompt edits and record results in [the prompt iteration log](prompt-development/prompt-log.md). The log records the 2026-12-01 local live checks, including quote-validation refusals and remaining human/deployment checks. Offline tests do not establish live model quality.

The PDF pipeline rejects oversized bytes before parsing, then encrypted/corrupt PDFs, too many pages, oversized decoded streams, too little extracted text, and over-length text. It preserves available newlines and never silently truncates later experience. Small limits reduce exposure; pypdf parsing and decompression are not hard CPU/memory sandboxing. This invited synthetic-data demo is not a hostile-file upload service.

## Git and deployment

Create the GitHub repository or fork before adding its remote. For the whole book repository, deploy `chapter-04-mvp/app.py`; a standalone project with these files at its root uses `app.py`.

Before pushing, install [Gitleaks](https://github.com/gitleaks/gitleaks) using its official instructions and review staged changes locally:

```bash
git add .
git status
git diff --cached
git ls-files .venv data .streamlit/secrets.toml
git log --all --oneline -- .streamlit/secrets.toml
gitleaks git --log-opts="--all" --redact .
git diff --cached --no-ext-diff | gitleaks stdin --redact
```

At the book-repository root, also check `chapter-04-mvp/data` and `chapter-04-mvp/.streamlit/secrets.toml`. `.gitignore` does not remove tracked files; a known-path history check is not a full audit. Revoke exposed keys before remediation and never share raw secret values. Scanners also require review and may miss secrets.

1. Push your reviewed code to GitHub.
2. Open [Community Cloud](https://share.streamlit.io), choose **Create app**, and enter the repository, branch, and correct entrypoint.
3. In **Advanced settings**, select Python 3.12 and paste the two local secret entries. Save, then deploy.
4. Check the generated `streamlit.app` URL on another device using the demo code and synthetic fixture.
5. Confirm full feedback survives an ordinary widget rerun and a fresh session has no earlier history.

All three invited testers must complete the core action unaided after any fixes. Two out of three does not meet this version's criterion. Classify failures by UI or backend cause, fix that path, repeat affected sessions, and rerun regressions. Verify actual usage for both calls and pause before exceeding the operator's test budget.
