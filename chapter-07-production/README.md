# Chapter 7: Shipping It

This directory turns the Chapter 5 RAG layer and Chapter 6 agent layer into a small, deployable ResumeRoast product. It adds Supabase authentication, Row Level Security, durable history, an atomic daily allowance, a Streamlit Community Cloud deployment path, and GitHub Actions checks.

This is a learning deployment for a small group of real users. It is not a claim that the product is ready for unlimited public traffic.

## What you need

- Python 3.11 or later (the local checks and CI are tested with Python 3.12)
- An OpenAI API key for the supplied example
- A Supabase project (the walkthrough assumes the Free Plan)
- A GitHub repository you control
- A Streamlit Community Cloud account for the hosted path

The architecture is provider-neutral. The example uses OpenAI because the prior chapters use its SDK, while retrieval, authentication, and deployment boundaries do not depend on it.

Free Plan projects may pause after seven days of low database activity. Resume a paused project from the Supabase dashboard before testing; use an appropriate paid plan if continuous availability is required.

## 1. Configure local secrets

From this directory, copy the example file:

```bash
cp .streamlit/secrets.example.toml .streamlit/secrets.toml
```

Edit `.streamlit/secrets.toml` and provide these values:

```toml
OPENAI_API_KEY = "..."
SUPABASE_URL = "https://your-project.supabase.co"
SUPABASE_KEY = "your-publishable-key"
```

Find the URL and publishable key in Supabase under **Project Settings > API**. Use the publishable key, not a service-role key. The application relies on the signed-in user session and Row Level Security to constrain access.

`.streamlit/secrets.toml` is ignored by Git. Never commit it.

## 2. Create the database boundary

In the Supabase SQL Editor, run the complete migration at:

```text
supabase/migrations/001_initial_schema.sql
```

It creates the `roasts` and `daily_usage` tables, their Row Level Security policies, and the `consume_daily_request()` function.

Then run `supabase/verify_schema.sql` in the SQL Editor. Expect exactly two rows with `rls_enabled` and `allowance_function_exists` both true. This catalog check does not prove the ownership policies work; use the two-account check below as well.

The Free Plan does not provide automatic daily backups. Before retaining data you need to keep, arrange regular protected off-site schema and data exports using [Supabase's CLI backup and restore guide](https://supabase.com/docs/guides/platform/migrating-within-supabase/backup-restore), and test restoration in a separate project. Follow the guide's roles, Auth, and Storage limitations; a schema-only dump is not a data backup. Do not commit exported personal data or credentials.

For the first book walkthrough, disable **Confirm Email** in **Authentication > Providers > Email**. This lets a new password sign-up return a session immediately. It is a workshop choice, not a public-launch recommendation. If you enable confirmation later, configure the Site URL, redirect URLs, and a reliable email delivery path before relying on it.

## 3. Run locally

Create and activate a virtual environment, then install the requirements:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Run the checks before opening the app:

```bash
python scripts/verify_setup.py
python -m unittest discover -s tests -v
```

Start Streamlit:

```bash
python -m streamlit run app.py
```

Create two disposable accounts and save one synthetic roast with each. Check that the interface keeps their histories separate. That interface check alone does not prove RLS, because an application filter could produce the same result.

From this directory, run the read-only database check:

```bash
python scripts/check_rls_isolation.py
```

It reads `SUPABASE_URL` and `SUPABASE_KEY` from the environment or ignored secrets file. Use a current `sb_publishable_` key. Enter each account's email and password at the prompts; passwords are hidden. Separate signed-in clients select `id,user_id` from `roasts` without an ownership filter. Each result must be nonempty and contain only that account's rows. The script rejects an empty result or the same account twice, and makes no model calls or database writes. Passing checks this SELECT policy for these accounts, not every database permission.

The default allowance is three requests per user per UTC day. Do not make paid calls only to exhaust it. The important outcome is that the next request is rejected before a model call after the allowance is used.

The allowance counts attempts that reach paid processing. Once reserved, it remains consumed if a provider call or later processing fails; there is no automatic refund. This conservative policy also applies to a readable document rejected by the paid classifier.

In the OpenAI project's **Limits** settings, configure spending notifications and optionally **Enforce a hard limit**. With enforcement off, alerts do not stop requests. With it on, requests fail after tracked spending reaches the limit, but enforcement can lag and recorded spending can slightly exceed it. Keep a margin and notifications; the per-account allowance does not cap aggregate spending across accounts.

## 4. Push a safe commit and check CI

The fork already contains `.github/workflows/chapter-07-production.yml`, named **Chapter 7 production checks**. Edit that file rather than creating a second workflow. Open **Actions** in your fork and enable workflows if GitHub prompts you, before pushing. If an earlier push produced no run, push a new commit touching the chapter or workflow; the workflow uses path filters and runs push checks on `main`.

From the repository root, make sure no real secret file is staged:

```bash
git status --short --ignored --untracked-files=all -- chapter-07-production/.streamlit
git add chapter-07-production .github/workflows/chapter-07-production.yml
git diff --cached --check
git commit -m "Add Chapter 7 production build"
git push
```

GitHub Actions runs the repository-safe verifier and offline tests. It intentionally does not use a model-provider key or call live APIs.

Manually confirm that **Chapter 7 production checks** passed for the exact commit you will deploy. Community Cloud follows the configured branch and does not wait for CI, so this is a manual checkpoint, not an automatic release gate.

## 5. Deploy to Streamlit Community Cloud

In Streamlit Community Cloud, choose **Create app** and select the repository and branch you just pushed. Use this entrypoint file:

```text
chapter-07-production/app.py
```

Community Cloud runs the app from the repository root and finds the pinned `requirements.txt` next to `app.py`. In **Advanced settings**, paste the contents of your local `.streamlit/secrets.toml` file into the **Secrets** field. The required keys are:

```text
OPENAI_API_KEY
SUPABASE_URL
SUPABASE_KEY
```

Select Python 3.12 in Advanced settings to match the tested local and CI environment.

Deploy, wait for the app to start, and open its generated `streamlit.app` HTTPS URL. Do this before adding a custom domain. A generated URL proves that the product works independently of DNS and branding.

## 6. Smoke test the public URL

Open the generated URL in a private browser window. Create a new disposable account, upload a synthetic resume, and generate one roast. Confirm that retrieved evidence appears with the result, sign out and back in to confirm history is durable, then use a second account to confirm the first account's history is not visible.

If the build fails, first check that the entrypoint is `chapter-07-production/app.py` and that `requirements.txt` is in the same directory. If the app reports a missing setting, compare the exact TOML key names above and update the app secrets. If sign-up succeeds without a session, revisit the Confirm Email choice described earlier.

For subsequent changes, run local checks, commit, and push to the configured deployment branch. Inspect Actions and the hosted update, then smoke test. Community Cloud may update before Actions finishes. To roll back, create a revert commit and push it to that branch, then verify the live app.
