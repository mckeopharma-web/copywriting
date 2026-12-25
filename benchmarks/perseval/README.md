# Perseval evidence-first evaluation — preregistered seed v0.1
**Status: NO_PRODUCT_RUN / publication blocked.** This is a reproducible engineering seed rather than a performance result or independent scientific validation.

The public product documentation explicitly states that disinformation diagnosis has not been evaluated on labelled data. It also distinguishes a model signal from truth, and a candidate source from evidence. Evaluate the actual documented interfaces, not an imaginary truth classifier.

## Evaluation pipeline
```mermaid
flowchart LR
  A[Frozen corpus + source locators] --> B[Blind independent corpus review]
  B --> C[Capture raw Perseval MCP output]
  C --> D1[Retrieval: known URL hit]
  C --> D2[Signals: quoted span fidelity]
  C --> E[Two blind reviewers; adjudication]
  E --> F[Decision-grade evidence and signal labels]
  D1 --> G[Versioned descriptive report]
  D2 --> G
  F --> G
  G --> H{NeoFort evidence admission + placement judges}
  H -->|PASS| I[Reviewable publication candidate]
  H -->|Missing or fail| J[Publication blocked]
```

## Corpus & scope
36 author-created prompts: 24 source-retrieval cases (6 externally verifiable fact families × 2 reference relations × 2 languages) and 12 synthetic signal cases (3 signal families × positive/negative × 2 languages). All retrieval prompts are newly worded and source-linked; this is not a real-world representative sample. Related EN/FR and support/contradict variants must stay clustered during future sampling. Synthetic signal labels do not imply truth or malicious intent. No private, witness, medical or payment data is sent.

No third-party dataset is redistributed or downloaded. AVeriTeC data is CC BY-NC 4.0, incompatible with an unrestricted commercial corpus absent separate rights. The research is a **method reference only**; not Perseval evidence:
- [AVeriTeC shared task (ACL 2024)](https://aclanthology.org/2024.fever-1.1/) — evidence-aware evaluation, not simple label accuracy.
- [Decision-grade financial evidence retrieval (ACL 2026)](https://aclanthology.org/2026.finnlp-1.32/) — distinguish relevance and sufficiency.
- [Cross-benchmark evaluation (ACL 2026)](https://aclanthology.org/2026.emnlp-main.1915/) — external generalization must be measured, not assumed.
- [AVeriTeC dataset licence](https://huggingface.co/chenxwh/AVeriTeC) — NC, not used as a seed.

## Execution

```sh
# Offline; validates labels/structure and evaluator only
python -m unittest discover -s benchmarks/perseval -p 'test_*.py' -v
python benchmarks/perseval/evaluate.py --corpus benchmarks/perseval/corpus.seed.json --validate-only

# From an authorized runner with access to the actual service:
python -m pip install 'mcp>=1,<2'
# A one-call smoke probe, not a benchmark:
python benchmarks/perseval/capture.py --output /private/perseval-smoke.json --max-cases 1 --execute-live
# Larger batches: choose explicit count and offset; obey service quota. No retries.
# Raw capture stays on the runner, never auto-committed or uploaded.
```

Capture calls only documented **find_evidence** (max five) or **analyze_text**, after the MCP server enumerates the available tools. It records exact raw response, tool schema hash, SDK version, server info, latency, timestamps, corpus and response hashes. A declined request, errors, timeout or quota stop the run; no real response has been captured in the current environment (HTTP 403). Product and model revision must be pinned in the production evaluation manifest or explicitly unknown (no claim promotion). Reviewers should be independent of the product team and each other and blinded to system identity. Never scrape or bypass site limits.

Normalize raw output manually before scoring using `review.schema.json`: use the exact candidate URLs and the exact returned quotation text; do not make up missing fields. Two independent reviewers must label each case's expected signal/relation and each candidate's relevance, primary-source status, sufficiency for the stated decision, and specificity. Any missing or disagreeing review remains unresolved until independently adjudicated. Coding-only diagnostics (URL hit, exact substring) do not imply sufficiency. An empty list is no evidence, not refutation.

```sh
python benchmarks/perseval/evaluate.py --results /private/normalized-reviewed.json --capture /private/perseval-smoke.json --output /private/report.json
```

## Metrics with denominators

| Metric | Definition | Limitation |
|---|---|---|
| Run coverage | Completed attempts / planned cases | Report errors and unattempted cases separately; not zero-fill |
| Known reference hit@5 | Successful retrieval cases with a known primary URL / completed retrieval cases | A different valid source may be missed; URL equality is neither truth nor sufficiency |
| Decision-grade success@5 | Independently agreed cases with at least one decision-sufficient primary candidate / reviewed successful retrieval cases | Report coverage; not a claim-veracity accuracy metric |
| Exact quotation fidelity | Returned nonempty quotations occurring verbatim in submitted text / all returned quotations; missing quotes separate | Quotation alone is not a correct finding |
| Signal precision/recall/F1 | Case-level performance for independently agreed gold and predicted relevant signal | Synthetic seed, not false-news detection |
| Latency | Median/p95 per tool, with n | Capture environment and timestamps; no SLA conclusion |

Report metric numerators and denominators, by language and family where n allows, null at zero denominator. No pseudoreplication: for an independent study size from a pilot, use distinct real claim families, a consented/licensed corpus and temporal holdout, analyze paired variants as clusters, and pre-register acceptance targets before seeing test results. Include a same-query search baseline and human review baseline; assess time saved with paired randomized evaluation rather than comparing unrelated studies. Seed labels are provisional until an independent annotation pass.

## Publication
Passing unit tests establishes harness integrity only. A complete run, frozen model/service version, independent labels, raw immutable receipts, source snapshots, explicit uncertainties, external evidence-unit admission, and three pinned same-input (placement + claim) judge replicas all passing applicable hard gates are required before proposing a numerical marketing statement. Do not copy fixture metrics into copywriting.
