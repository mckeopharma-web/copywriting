# Perseval

> **REVIEW ONLY — unpublished draft.** English reconstruction of the current official Markdown. External research notes are candidates, not admitted evidence or demonstrated product results.

**Examine contested claims. Keep the judgment human.**

Perseval helps investigation and research teams examine suspicious messages, publications and images, locate the exact passage that triggered a finding, and identify candidate sources for further review. A prediction is not proof.

| Access | Documented information |
|---|---|
| Application | [Open Perseval](https://app.mickael-umt.com/perseval/) |
| Public access | No account required; usage is limited per visitor |
| MCP server | `https://app.mickael-umt.com/perseval/mcp` — public, no sign-in |
| Domains | Verifiability, AI and data |
| Analysis languages | French and English |

[Original documented home-screen image](https://docs.mickael-umt.com/img/apps/perseval/01-accueil.png)

> **Research review — not admitted.** [E01](perseval-evidence-review.md#e01) The highest reported AVeriTeC score in the 2024 shared-task table is 0.63 under its evidence-gated definition.
> These are third-party research results, not measured Perseval outcomes.

![Evidence-gated fact-checking scores vary across systems](graphs/G01.png)

## What you can do

Start with a public, authorized case. Inspect what is flagged, check the candidate sources independently, and decide what the material does and does not justify.

| Need | Documentation |
|---|---|
| Run a first analysis | [Getting started](https://docs.mickael-umt.com/docs/plateforme/perseval/prise-en-main) |
| Examine a suspicious message, listing or email | [Analyze content](https://docs.mickael-umt.com/docs/plateforme/perseval/analyser) |
| Identify disinformation techniques and prepare a response | [Disinformation and countermeasures](https://docs.mickael-umt.com/docs/plateforme/perseval/desinformation) |
| Compare a claim with reference texts | [Legal reference](https://docs.mickael-umt.com/docs/plateforme/perseval/juridique) — not legal advice |
| Consult a creator or company profile | [Marketplace and trust scores](https://docs.mickael-umt.com/docs/plateforme/perseval/marketplace) |
| Revisit analyses | [Cases, history and backup](https://docs.mickael-umt.com/docs/plateforme/perseval/dossiers) |
| Connect an assistant | [MCP tools](https://docs.mickael-umt.com/docs/plateforme/perseval/mcp) |
| Explore practical situations | [Use cases](https://docs.mickael-umt.com/docs/plateforme/perseval/cas-usage) |
| Resolve an issue | [Troubleshooting](https://docs.mickael-umt.com/docs/plateforme/perseval/depannage) |

> **Research review — not admitted.** [E02](perseval-evidence-review.md#e02) 137 of 150 diagnostic financial-claim pools included at least one relevant passage. [E03](perseval-evidence-review.md#e03) 77 of the same 150 claim pools included at least one decision-grade passage.
> These are third-party research results, not measured Perseval outcomes.

![Top-ranked relevance is not decision-grade sufficiency](graphs/G03.png)

## How an analysis works

```mermaid
flowchart LR
 A[Text, image or link] --> B[Identify passages]
 B --> C[Scam, disinformation or legal-reference modules]
 C --> D[Finding, passage, severity, confidence, rule or model]
 D --> E[Candidate sources]
 E --> F[Human judgment]
 F --> G[Response or report at your initiative]
```

Each finding identifies the triggering passage, its severity and confidence, and whether a rule or language model produced it. Candidate sources are leads to inspect, not proof of a claim. Perseval does not publish or send a response on your behalf.

> **Research review — not admitted.** [E04](perseval-evidence-review.md#e04) The study reported a 40.0 percentage-point difference between those two coverage measures. [E05](perseval-evidence-review.md#e05) 60 of 150 pools had relevant passages but no sufficient passage in the retrieved set.
> These are third-party research results, not measured Perseval outcomes.

## Screens

| Screen | Documented role |
|---|---|
| Home | Conversation assistant that directs the user toward an analysis |
| `checker` | Simple form with images |
| `analyze` | Analysis workspace, modules, findings and inspector |
| `red-team` / `blue-team` | Techniques in a message and possible responses |
| `evidence` | Source search for a claim |
| `history` / `espace` | Analyses and personal space |
| `marketplace`, `alternatives` | Profiles, scores and alternatives |

> **Research review — not admitted.** [E06](perseval-evidence-review.md#e06) For audio gold evidence, the average reported Q+A Hungarian METEOR score was 0.18. [E07](perseval-evidence-review.md#e07) For table gold evidence, the corresponding average was 0.28.
> These are third-party research results, not measured Perseval outcomes.

![Retrieval scores differ by gold evidence format](graphs/G02.png)

## What is in preparation

An account-based version exists in the source code, but has not been published. Its documented intent is to associate analyses and evidence searches with an account and quota. The current public instance remains account-free with per-visitor usage limits.

For institutional investigation workflows, a managed evidence register, controlled retention, secure vault, chain-of-custody controls, independent review and signed exports are **requirements under consideration, not available or assured features**. No forensic preservation, legal admissibility, confidentiality guarantee or institutional assurance is claimed. Do not upload sensitive witness data or restricted investigation material to the public instance.

> **Research review — not admitted.** [E08](perseval-evidence-review.md#e08) In the cross-benchmark paper, SANCTUARY had a reported SciFact macro-F1 of 70.00%, ±0.43 as printed. [E09](perseval-evidence-review.md#e09) For ClimateCheck, the same method had a reported macro-F1 of 31.45%, ±0.24 as printed.
> These are third-party research results, not measured Perseval outcomes.

![Macro-F1 across four fact-checking corpora](graphs/G04.png)

## Early access

[Original documented early-access form](https://docs.mickael-umt.com/img/apps/perseval/16-acces-anticipe.png). The documentation describes an opt-in waiting list.

**Proposed discovery pilot (not an offer):** interview 5–10 research or investigation teams. Compare their existing process against a controlled review of 10 public, authorized dossiers; measure time per dossier, correctness of citations, unresolved contradictions, reviewer reproducibility and cost. Proceed to institutional pilot only after readiness and data-governance checks. Test a team-budget hypothesis of €199–799 excluding VAT per month; willingness to pay is unmeasured, and no existing price is changed.

## See also

- [Public applications](https://docs.mickael-umt.com/docs/plateforme/publiques)
- [Applications overview](https://docs.mickael-umt.com/docs/plateforme)
- [Connect an assistant](https://docs.mickael-umt.com/docs/plateforme/brancher-un-assistant)
- [Evidence: work, background and certificates](https://docs.mickael-umt.com/docs/visiteurs/preuves)
- [Review evidence and limitations](perseval-evidence-review.md) — proposed external citation placements, not part of public copy.
