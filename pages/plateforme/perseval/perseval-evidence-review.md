# Perseval — evidence review register

**Not admitted / not for publication.** All source measurements are bounded to the study; the hashes in the JSON are from normalized transcriptions, not source-document bytes. No external evidence is asserted as a Perseval effect.

## E01

**Section:** Perseval | **Question:** Can an automated assessment substitute for evidence?

The highest reported AVeriTeC score in the 2024 shared-task table is 0.63 under its evidence-gated definition.

- Candidate: `EU-C0003`; observation: OBSERVED; value: 0.63 score [0,1].
- Population: 2,214 hidden test claims; 21 submitted teams and baseline; period: 2024 shared task.
- Primary source: [The Automated Verification of Textual Claims (AVeriTeC) Shared Task](https://aclanthology.org/2024.fever-1.1.pdf); Table 2, PDF page 5, row TUDA_MAI, column AVeriTeC score.
- Boundary: Benchmark with reference evidence and knowledge-store access rules; score is task-specific, not Perseval performance or general accuracy.
- Graph: [G01](graphs/G01.png).
- Verdict: **NOT RUN / NOT ADMITTED**.

## E02

**Section:** What you can do | **Question:** Do relevant references always support a decision?

137 of 150 diagnostic financial-claim pools included at least one relevant passage.

- Candidate: `EU-C0451`; observation: OBSERVED; value: 137 pools.
- Population: 150 English financial claims; five pre-cutoff candidate passages per claim; 750 pairs; period: 2026 study.
- Primary source: [Relevant Is Not Enough: Decision-Grade Evidence Retrieval for Financial Claim Verification](https://aclanthology.org/2026.finnlp-1.32.pdf); PDF page 4, Figure 2 and accompanying results.
- Boundary: Diagnostic set and single search pipeline; labels are context-specific; no causal or product-level inference.
- Graph: [G03](graphs/G03.png).
- Verdict: **NOT RUN / NOT ADMITTED**.

## E03

**Section:** What you can do | **Question:** How often did a pool contain decision-grade evidence?

77 of the same 150 claim pools included at least one decision-grade passage.

- Candidate: `EU-C0450`; observation: OBSERVED; value: 77 pools.
- Population: 150 English financial claims; five pre-cutoff candidate passages per claim; 750 pairs; period: 2026 study.
- Primary source: [Relevant Is Not Enough: Decision-Grade Evidence Retrieval for Financial Claim Verification](https://aclanthology.org/2026.finnlp-1.32.pdf); PDF page 4, Figure 2 and accompanying results.
- Boundary: Diagnostic set and single search pipeline; labels are context-specific; no causal or product-level inference.
- Graph: [G03](graphs/G03.png).
- Verdict: **NOT RUN / NOT ADMITTED**.

## E04

**Section:** How an analysis works | **Question:** How much did relevance and sufficiency differ in the research setting?

The study reported a 40.0 percentage-point difference between those two coverage measures.

- Candidate: `EU-C0455`; observation: OBSERVED; value: 40.0 percentage points.
- Population: 150 English financial claims; five pre-cutoff candidate passages per claim; 750 pairs; period: 2026 study.
- Primary source: [Relevant Is Not Enough: Decision-Grade Evidence Retrieval for Financial Claim Verification](https://aclanthology.org/2026.finnlp-1.32.pdf); PDF page 4, Figure 2 and accompanying results.
- Boundary: Diagnostic set and single search pipeline; labels are context-specific; no causal or product-level inference.
- Graph: [G03](graphs/G03.png).
- Verdict: **NOT RUN / NOT ADMITTED**.

## E05

**Section:** How an analysis works | **Question:** Can reranking alone repair missing sufficient evidence?

60 of 150 pools had relevant passages but no sufficient passage in the retrieved set.

- Candidate: `EU-C0453`; observation: OBSERVED; value: 60 pools.
- Population: 150 English financial claims; five pre-cutoff candidate passages per claim; 750 pairs; period: 2026 study.
- Primary source: [Relevant Is Not Enough: Decision-Grade Evidence Retrieval for Financial Claim Verification](https://aclanthology.org/2026.finnlp-1.32.pdf); PDF page 4, Figure 2 and accompanying results.
- Boundary: Diagnostic set and single search pipeline; labels are context-specific; no causal or product-level inference.
- Graph: [G03](graphs/G03.png).
- Verdict: **NOT RUN / NOT ADMITTED**.

## E06

**Section:** Screens | **Question:** Do source formats behave similarly in evidence retrieval?

For audio gold evidence, the average reported Q+A Hungarian METEOR score was 0.18.

- Candidate: `EU-C0313`; observation: OBSERVED; value: 0.18 score [0,1].
- Population: 2,214 hidden test claims; 21 submitted teams and baseline; period: 2024 shared task.
- Primary source: [The Automated Verification of Textual Claims (AVeriTeC) Shared Task](https://aclanthology.org/2024.fever-1.1.pdf); Table 4, PDF page 7, row Average, column Audio.
- Boundary: Benchmark with reference evidence and knowledge-store access rules; score is task-specific, not Perseval performance or general accuracy.
- Graph: [G02](graphs/G02.png).
- Verdict: **NOT RUN / NOT ADMITTED**.

## E07

**Section:** Screens | **Question:** What was the reported score for table-format references?

For table gold evidence, the corresponding average was 0.28.

- Candidate: `EU-C0311`; observation: OBSERVED; value: 0.28 score [0,1].
- Population: 2,214 hidden test claims; 21 submitted teams and baseline; period: 2024 shared task.
- Primary source: [The Automated Verification of Textual Claims (AVeriTeC) Shared Task](https://aclanthology.org/2024.fever-1.1.pdf); Table 4, PDF page 7, row Average, column Table.
- Boundary: Benchmark with reference evidence and knowledge-store access rules; score is task-specific, not Perseval performance or general accuracy.
- Graph: [G02](graphs/G02.png).
- Verdict: **NOT RUN / NOT ADMITTED**.

## E08

**Section:** What is in preparation | **Question:** Can one benchmark score justify broad deployment?

In the cross-benchmark paper, SANCTUARY had a reported SciFact macro-F1 of 70.00%, ±0.43 as printed.

- Candidate: `EU-C0437`; observation: OBSERVED; value: 70.0 percent.
- Population: Four benchmarks: AVeriTeC, SciFact, ClimateCheck, ClimateFEVER; methods reported in source table; period: 2026 study.
- Primary source: [How Robust Are Automated Fact-Checking Systems? A Cross-Benchmark Study](https://aclanthology.org/2026.emnlp-main.1915.pdf); PDF page 7, cross-benchmark comparison table, SANCTUARY, SciFact, Macro-F1.
- Boundary: Different corpora and task settings; reported scores are not comparable to Perseval and do not isolate domain effects.
- Graph: [G04](graphs/G04.png).
- Verdict: **NOT RUN / NOT ADMITTED**.

## E09

**Section:** What is in preparation | **Question:** What happened with the same research system on another benchmark?

For ClimateCheck, the same method had a reported macro-F1 of 31.45%, ±0.24 as printed.

- Candidate: `EU-C0439`; observation: OBSERVED; value: 31.45 percent.
- Population: Four benchmarks: AVeriTeC, SciFact, ClimateCheck, ClimateFEVER; methods reported in source table; period: 2026 study.
- Primary source: [How Robust Are Automated Fact-Checking Systems? A Cross-Benchmark Study](https://aclanthology.org/2026.emnlp-main.1915.pdf); PDF page 7, cross-benchmark comparison table, SANCTUARY, ClimateCheck, Macro-F1.
- Boundary: Different corpora and task settings; reported scores are not comparable to Perseval and do not isolate domain effects.
- Graph: [G04](graphs/G04.png).
- Verdict: **NOT RUN / NOT ADMITTED**.

## Source and graph inventory

- [G01: Evidence-gated fact-checking scores vary across systems](graphs/G01.png) — 22 measured points; Benchmark with reference evidence and knowledge-store access rules; score is task-specific, not Perseval performance or general accuracy.
- [G02: Retrieval scores differ by gold evidence format](graphs/G02.png) — 8 measured points; Benchmark with reference evidence and knowledge-store access rules; score is task-specific, not Perseval performance or general accuracy.
- [G03: Top-ranked relevance is not decision-grade sufficiency](graphs/G03.png) — 14 measured points; Diagnostic set and single search pipeline; labels are context-specific; no causal or product-level inference.
- [G04: Macro-F1 across four fact-checking corpora](graphs/G04.png) — 44 measured points; Different corpora and task settings; reported scores are not comparable to Perseval and do not isolate domain effects.
