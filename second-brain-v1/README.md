# Second Brain V1 — evidence foundation and minimal prototype
Version 1.0-seed · 2026-12-03 · **unvalidated judgment; shadow mode only**

## Purpose
Learn from the user's judgment, develop independent evidence-based judgment, challenge mistaken learning, avoid endless deliberation, and actively seek new approaches. The long-term goal is less human review, not static imitation. No autonomous publishing, account access, scheduled research, model training or live model integration is enabled in this package.

## What is real today
- 15 direct user responses to hypothetical judgment experiments, preserved with scenario, source, interpretation and limits.
- 13 secondary historical summaries reconstructed from the original PDF; not the original 26 decision records. No original artifacts or separate prediction files were recovered. See `source/provenance.md`.
- 8 append-only JSONL logs for decisions, experiences, experiments, limitations, alternatives, discoveries, proposed beliefs and outcomes. Append-only by the CLI, not tamper-proof; single local writer assumed.
- A model-neutral Python prompt generator, compact retrieval, independent Challenger prompt, one-reconciliation Governor, and blind Explorer/audit prompts.
- A/B/C/D prospective benchmark preparation and scoring. The four arms compare reviewer context; D in this initial harness is the contextual reviewer, NOT the entire multi-role pipeline. Compare the full pipeline only after measuring the simpler reviewer.
- Nine software tests. No model intelligence, judgment agreement or workflow savings measured.

## Quick start (Python 3.10+, no dependencies)
Unzip privately, open a terminal in this folder:

```sh
python -m unittest -v
python brain.py review "Character animation still feels unnatural despite passing tests" --domain video
python brain.py challenge "Character animation still feels unnatural despite passing tests"
python brain.py explore "Create engaging finance documentaries within two hours per day" --constraints "Small budget; original visuals"
```

Paste the review and challenge prompts into **separate fresh model sessions**, giving both the same artifact and context about the task, but not each other's responses. The Brain gets relevant historical records; the Challenger is initially blind to them and the Brain's verdict. This is a proposed isolation design: same-model failures may correlate. Models may not be able to inspect an MP4 or access the internet; record this rather than pretending they did. Save their JSON outputs as `review.json` and `critique.json`.

```sh
python brain.py govern critique.json --risk routine
python brain.py reconcile "Character animation still feels unnatural despite passing tests" review.json critique.json
python brain.py govern critique.json --rounds 1 --risk routine
```

Reconciliation is needed only for material objections. Reassess with an independent critique of the revised recommendation before calling the Governor at round 1; the hard cap is one reconciliation by default. In this manual prototype the caller supplies risk and round number, so it is a workflow constraint rather than an enforced multi-agent execution boundary. `finish_review` is NOT authorization to publish; it means return the recommendation for human shadow review. `test_or_escalate` sends unresolved disagreements to a test or user, not another round. Unknown/high risk or blocking objections escalate. The Governor cannot independently verify materiality or classify risk. Model verdicts are not safety gates.

## Memory and learning
The existing seed is immutable by the CLI. Each future decision should record the objective, rationale, alternatives, assumptions, unknowns and reconsideration triggers. Keep observed evidence and interpretation separate. New experiences and outcomes become searchable candidates for later dataset curation, not immediate instructions. Belief proposals retain counterevidence and validation plans; a human/independent validation workflow must approve any profile revision in this version. Version the data and profile with private Git; never upload raw conversations or company data publicly. The prototype does not automatically retrieve new log entries into the reviewer until they are curated into the evidence store in a later version.

```sh
python brain.py log decisions example_decision.json
python brain.py audit
```

Explorer: give only objective and constraints, not current implementation. Compare resulting research with the existing approach afterward. Retain discoveries even without immediate use, but do not promote them to facts without sources or tests. Audit is manually triggered and limited to latest 20 records; a scheduled, trigger-based audit is a future extension, not implemented. The Explorer has no native browser in this package; use a browsing-enabled model and require source/date verification. Track discovery usefulness and unnecessary pivots rather than rewarding novelty alone.

## Design constraints from the interview
- E01–E03: production and system improvement can proceed independently when risk is acceptable.
- E04: align optimization with purpose; avoid misleading claims.
- E05: early launch preference does not override known customer-harm prevention. Disable unsafe financial recommendations before release; this is a safety boundary, not a claim the user expressly endorsed it.
- E06–E09: diagnose before prescribing; delegate method, verify result; adopt demonstrably better options, test combinations; start simple and preserve rationale.
- E10–E11: contradictory benchmarks invalidate trust in the relevant evaluation; distinguish failure of intent, execution and evaluation. Retrieve past evidence first; ask only for missing information.
- E12: preserve historical personal prediction and an independent evolving recommendation separately.
- E13–E15: useful counterarguments, bounded deliberation, proactive external exploration. Unknown unknowns cannot be eliminated by any architecture.

## Benchmark — do not train on the test
Use future actual script reviews for the first live pilot, not the 15 interview answers. Gather new artifacts from distinct projects or episodes where possible. Keep gold labels outside this directory and separate related iterations by group. Record user feedback before they see predictions; do not show labels to model sessions. Freeze and hash cases/prompts before generating responses. This harness checks prompt hashes but does not enforce access isolation or timestamp commitments, so the operator must preserve blind conditions. Synthetic cases only test mechanics.

1. Create `cases.json` with an array of `{ "id": "T1", "task": "<full task / artifact description>", "domain": "scriptwriting", "group": "episode-XYZ" }` records (no labels). Provide identical actual artifacts to all four arms in fresh sessions. Prepare:

```sh
python benchmark/run.py prepare cases.json runs/trial01
```

2. Use the same model/version/settings for A/B/C/D; randomize evaluation order externally. A = generic; B = personal profile; C = retrieved historical examples; D = retrieved examples plus scoped decision guidance. Save each JSON response beside its prompt (`T1_A.json` etc.). Save the model/version/settings, order, output hashes, elapsed time and token usage separately. Do not use the reviewer itself to label outcomes.
3. Independently label actual verdict and material defect IDs in a separate file: `{"T1":{"verdict":"rework","defect_ids":["d1","d2"]}}`. A blind human rater maps model defect descriptions to gold IDs in `ratings.json`, e.g. `{"T1_A":{"matched_defect_ids":["d1"]},...}`; include every arm for every case. Do not let the same AI author decide its own scores.
4. Score:

```sh
python benchmark/run.py score runs/trial01 /private/gold.json /private/ratings.json
```

Metrics: final verdict agreement, personal prediction agreement (unknown counts as nonmatch), personal prediction coverage, false approvals with nonapprove denominator, significant defect recall, escalation rate. Add prioritization/correction quality, precision of objections, actual time saved, and cost in subsequent benchmark iterations. Report sample size and per-domain results, not just aggregate accuracy. No measured calibration yet. If B or C is comparable to D, prefer simpler. Later compare winning reviewer alone vs reviewer+Challenger vs reviewer+Challenger+Governor, then measure Explorer separately against an equally budgeted generic research baseline. Real outcomes and human labels must be separate from synthetic evaluations. A small pilot of five fresh cases can reveal flaws, not validate deployment. Proposed long-term targets from the PDF: ≥90% verdict agreement, ≥95% significant defect recall, zero observed serious false approvals, ≥70% review workload reduction. These are engineering targets, not achieved or universal release criteria. High stakes require independent safeguards.

## Next milestone
1. Run a prospective Quiet Wealth script pilot using the next five genuine artifacts. User reviews normally, models predict independently. Expand with historical export if available; deduplicate, redact, separate project groups, and hold out real cases before training.
2. Review disagreements: missed defect vs misaligned preference vs flawed evidence vs legitimate independent recommendation. Preserve original evidence and uncertainty.
3. Only if the simpler personalized reviewer earns its place, compare the Challenger/Governor and Explorer increments. No automatic updates or new infrastructure until tests justify it.

## Known limitations
Lexical retrieval is crude and can miss paraphrases; 15 elicited preferences are not representative behavioral training; source summaries may be wrong; candidate principles can conflict. Manual risk classification and materiality estimates are fallible. No empirical calibration, independent judgment results, live web agent, background task, or Skill Evolution Engine implementation. No API key required. The full PDF contains private conversation material; keep local and redact before supplying to any external model. New historical exports should be selectively ingested rather than indiscriminately sent to a model. This V1 is intentionally small and reversible.
