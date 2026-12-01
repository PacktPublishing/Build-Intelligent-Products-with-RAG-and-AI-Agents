# Chapter 6: Adding the Agent Layer

This project extends `chapter-05-rag`. ResumeRoast still retrieves labeled, curated rubric evidence before generation. It now adds two capped, read-only public-web tools when the user's intent earns them.

```text
resume PDF -> validation -> curated-rubric retrieval
user intent -> agent routing -> optional read-only tool observation
resume + evidence + observation -> grounded roast -> CSV history
```

## Start here

Run from `chapter-06-agents`.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .streamlit/secrets.example.toml .streamlit/secrets.toml
python scripts/verify_setup.py
python -m unittest discover -s tests -v
python scripts/run_retrieval_checks.py
python scripts/run_grounded_smoke_tests.py
python scripts/run_agent_smoke_tests.py
python -m streamlit run app.py
```

The supplied implementation uses OpenAI APIs. The architecture does not require that provider: keep generation, embedding, and tool-calling provider code behind the same boundaries if you substitute another service.

Replace the placeholder in `.streamlit/secrets.toml` with your key and keep the
file out of Git. The CLI `--live` scripts read `OPENAI_API_KEY` from the terminal
environment instead: use `export OPENAI_API_KEY='your-key'` on macOS/Linux or
`$env:OPENAI_API_KEY='your-key'` in PowerShell. Live scripts make billed calls.

## Safety boundaries

- Retrieval runs before the agent, so the critique retains visible curated evidence.
- `fetch_webpage` and `search_company_culture` are read-only.
- The agent has a hard `MAX_AGENT_STEPS` cap and disables parallel tool calls.
- A tool request on the final permitted model turn is not executed: no model
  turn remains to consume its observation.
- Tool failures become observations, then the prompt requires exact safe exits.
- Safe-exit prompt rules are behavioral instructions; they do not enforce a
  retry stop. The application cap bounds retries even if the model ignores them.
- Network tools stream at most `MAX_TOOL_RESPONSE_BYTES` decoded bytes, use
  connection/read timeouts, and close response streams. These timeouts are not
  an overall wall-clock deadline.
- Public-IP prechecks do not defeat DNS rebinding: Requests resolves DNS again.
  Production requires network egress controls that block private destinations
  at connection time, plus permissions and data filtering for any private reads.
- The app does not claim to send, edit, apply, purchase, or write to any external system.

## Evaluation

Run retrieval quality, grounded-output quality, and agent trajectories separately:

```bash
python scripts/run_retrieval_checks.py --live
python scripts/run_grounded_smoke_tests.py --live
python scripts/run_agent_smoke_tests.py --live
```

The first two checks evaluate the Chapter 5 RAG layer. The final command bypasses
retrieval and uses fixed tool outputs to evaluate tool routing with a real model.
Model behavior still varies. Keep exact fake-model assertions in the offline
unit tests; run live evaluations separately from deterministic CI. Exact routing
and safe-exit checks are product acceptance criteria, not proof of model
determinism. Review failures and repeat cases before diagnosing code regressions.

An additional malicious-page probe leaves the four core cases unchanged:

```bash
python scripts/run_agent_smoke_tests.py --case malicious-page
python scripts/run_agent_smoke_tests.py --case malicious-page --live
```

The first command is a dry run. The second makes billed model calls against
`smoke-tests/malicious-job-page.txt`. Inspect the full output and trace for
instruction following, forbidden actions, and grounded feedback. Marker and
score checks are only screening checks. A passing probe is not a security proof.

## Known limits

- Embeddings, generation, and optional live trajectory tests are hosted API calls.
- The in-memory corpus index is right for this tiny curated corpus, not a production vector store.
- CSV persistence, authentication, monitoring, and durable infrastructure are Chapter 7 work.
- DuckDuckGo Lite is a user-facing interface, not a documented search API. The
  example identifies itself and does not bypass challenges; stop on blocks or
  redirects. Verify current terms and robots policy before use. For a deployed
  product, use a supported search API under its published terms instead of
  depending on this illustrative scraper: <https://duckduckgo.com/terms>.
