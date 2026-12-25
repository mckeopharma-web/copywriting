# NeoFort placement judge — Airflow integration handoff v0.1

**Status: review candidate; NOT installed, NOT activated, NOT a formal placement verdict.**
This is a portable handoff in the Copywriting draft PR, not the deployment repository for Airflow. The actual Airflow source repository, runtime package and deployment pipeline were not exposed to the current connection. The installed MCP allows reading and triggering existing DAGs but not deploying DAG code.

Design follows the existing [MySite Deep Copywriting Audit & Reconciliation v1.0 PRD](https://docs.google.com/document/d/1VDlo_zmApAQZWDLWLIhYVEOnbz49j5rFcPwPK-q4rKs/edit) and the existing Airflow `pipeline`/`step` convention, `CursorStore`, and configured AI router/gateway. It must not be copied to production by bypassing that infrastructure's CI/CD.

## Flow
```mermaid
flowchart TD
    A["Frozen PR HTML + NeoFort preflight"] --> B["Hash/selector/policy validation"]
    B --> C{"Dry run?"}
    C -->|yes| D["No model call; show missing prerequisites"]
    C -->|no| E["Verify signed fresh runtime gate receipt"]
    E --> F{"All 27 external gates PASS; 11 semantic gates pending"}
    F -->|no| X["BLOCK"]
    F -->|yes| G["Existing gateway, pinned model, strict JSON"]
    G --> H["3 identical invocations per decision; immutable receipts"]
    H --> I["AND gates / unanimous categories / MIN weighted score"]
    I --> J{"≥ 85 and all gates PASS?"}
    J -->|no| X
    J -->|yes| K["Placement pass, review only"]
    K --> L["Separate copy-claim, human approval and GitHub release gates"]
```

- Current formal NeoFort judge: `judge:evidence-placement:presentation-v1.2`, official prompt + response contract stored in `authority.json` (resolved 2026-12-25), immutable snapshot comparison at runtime. Threshold 85, 3 identical replicas, all required booleans AND, classifications unanimous and minimum weighted score. Prompt/schema and wrapper instruction are separately hashed. The published output schema does not expose every semantic gate individually, so the wrapper preserves its exact fields under `result`, adding eleven explicit semantic verdicts under `semantic_gates`. The external orchestrator verifies the other 27 gates from separately signed evidence receipts; the wrapper is stricter, never permits bypass, and needs approval as an official integration version before production.
- The supplied Perseval preflight currently has 19/38 candidate-static checks per decision. This does **not** substitute for the 27 independently certified external gates; even known static checks must be revalidated and bound to the exact candidate by the trusted producer.
- Model is an advisory semantic evaluator, not a way to fabricate upstream runtime or evidence receipts. Exact page/source/claim hashes and claim inventory must be independently reverified. No human or LLM release is automated.
- A failed/unknown gate, malformed output, score disagreement on categorical/boolean states, unpinned returned model, provider refusal, missing field, stale receipt, budget exhaustion or interruption prevents approval. Score is never averaged. Differing valid numeric replica scores produce the minimum; if any hard gate fails, no aggregate score is granted.
- A run identity is the frozen commit and full model payload hashes, exclusive output creation prevents silent replay/best-of-N. Failed or incomplete runs need operator review. No automatic retries. Separate immutable raw response, exact formal contract record, semantic gate verdicts and provider identity for each invocation.
- Maximum 3 decisions / 9 calls per manual canary, explicit positive budget, operator-attested upper cost bound per call (including maximum prompt and response allocation and gateway pricing). No new provider. No tools, no redirects, no high-risk live credentials in repo or DAG params. No GraphStore or release writes.
- Official gate and prompt are frozen; **a trusted upstream producer** must confirm the currently active NeoFort definition, evidence admission and source/HTML/runtime checks at run time, sign a short-lived receipt, and refresh `authority.json` through the deployment repository's CI when policy changes. This package does not create self-issued receipts or report unverified runtime facts.

## Deploy through the existing Airflow repository (pending access)

1. Copy the package files `__init__.py`, `core.py`, `gateway.py`, and `authority.json` into `etl/services/mysite/neofort_placement_judge/`, and `neofort_placement_judge_dag.py` into `dags/mysite/`. Install the tests in the existing test layout. Review the adapter against the actual `etl.kernel.llm` implementation, Airflow 3.3.2 and DAG import test. The actual gateway wrapper source was not exposed; the adapter uses the existing gateway's OpenAI-compatible REST contract instead of assuming its private Python API. It does not configure a new provider.
2. Stage the exact candidate HTML and preflight report in an operator-controlled directory below `CursorStore().path.parent/mysite/placement-judge/inbox/<bundle_id>/`, as `candidate.html` and `preflight.json`. Use the real candidate GitHub commit in the manual run conf. Do not copy arbitrary user-controlled filesystem paths or download arbitrary URLs.
3. For live runs only, configure the Airflow Connections via the existing admin secret workflow:
   - `neofort_placement_llm`: same URL as the deployed `AI_ROUTER_BASE_URL` (preferred) or `AI_GATEWAY_BASE_URL`; connection password is the existing gateway token, never supplied in conf. Extra fields: `base_url`, `model_snapshot` (exact immutable provider model identity, not an alias), `model_pin_verified`, `seed_supported`, `seed` (integer when supported; null otherwise), `max_output_tokens` (≤8192), `max_cost_per_call_eur`, `cost_upper_bound_verified`. Attest model and bounded pricing independently; test strict JSON Schema and the returned model field on staging. If the gateway does not support these controls, leave blocked.
   - `neofort_placement_receipt`: at least 32 bytes of operator-controlled high-entropy HMAC key; same key only in the independently authorized preflight signer. Never in a model prompt, GitHub, or XCom. Trusted intake/result volumes require restricted read/write ACLs and retention.
4. Sign and stage `upstream-receipt.json` only after genuine rechecks. Its exact format in `core.verify_receipt` binds a signature over canonical UTF-8 JSON (sorted keys, compact separators; signature excluded) to the real candidate commit, HTML/report/prompt/policies hashes, <1h validity, reviewed complete claim inventory/no evidence gaps, per-decision current source/EU/claim hashes and each of the 27 separate gate verdicts with evidence reference and SHA-256. The signer is a separate trusted operation; there is no fixture signer or user-supplied attestation shortcut in production. Integration of NeoFort/CI/browser receipt producer is still pending.
5. CI: run the existing deployment import/tests, protected PR review and canary deployment. The DAG is manual-only (`schedule=None`), initially paused and has zero retries. Do not unpause or run unrelated DAGs. No dependency is wired into publication until a separate reviewed PR enforces formal receipts and approval.
6. Trigger the initial **dry run** after deployment. Example params (not executed here):
```json
{"bundle_id":"perseval-review-v1","candidate_commit":"4c43ce6ab8d11b980432c9802b5308634c548148","dry_run":true,"max_llm_calls":0,"budget_eur":0}
```
Only after operator-provided live prerequisites and budget approval use `dry_run:false` with a positive bounded budget. Existing publication flow stays unchanged.

## Offline CI in this PR

```sh
PYTHONPATH=integrations/airflow python -m unittest discover -s integrations/airflow/neofort_placement_judge -p 'test_*.py' -v
python -m py_compile integrations/airflow/neofort_placement_judge/*.py
```

All test responses and signatures are synthetic fixtures; the passing-path test simulates calls and exercises reducer, schema, budget, state, raw receipts and the formal contract fields. The real Perseval artifact is used only for offline structural validation and a zero-call dry run. Airflow runtime import and actual model calls are not tested by this copywriting CI. Never present fixture metrics as real scores.

## Release boundary

This module produces only per-placement candidate results. Even a placement PASS does not authorize publishing, moving main, approving a PR, or granting agent exploitability. Formal scores and receipts are held in the existing bridge volume, not in XCom or written to NeoFort unless a separate approved persistence pipeline materializes the exact run contract. Raw response artifacts are restricted; do not expose them to the public site.
