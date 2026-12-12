# Second Brain V1.2 — local context mechanics report

Candidate only; the installed V1.1 is not modified.

## Results

13 new local tests passed; 9 original V1 tests passed. 26 V1 and scriptwriting files preserved byte-for-byte.

| Total records | Archive bytes | Selected exact record bytes | Encoded response bytes | IDs |
|---:|---:|---:|---:|---|
| 28 | 19664 | 3079 | 3222 | E10, E11, H01, H06, H07 |
| 280 | 60236 | 3079 | 3223 | E10, E11, H01, H06, H07 |
| 2800 | 465956 | 3079 | 3224 | E10, E11, H01, H06, H07 |

The 28 real seed records were unchanged. All additional records are generated in temporary test fixtures, not added to the plugin knowledge. The test query was `narration numbers opening script` with H01 and E10 required (E11 travels with E10). The selected output remains fixed in this scenario, not a claim about general retrieval quality.

## Failure discovered

Initial ranking returned irrelevant same-domain records despite zero query overlap. Fixed by requiring overlap or an explicit required ID. A harder test with 272 same-domain keyword-overlapping distractors still crowded out the original evidence when no IDs were pinned. Unpinned result: `noise-00000, noise-00001, noise-00002, noise-00003, noise-00004, noise-00005`. With explicit calibration/qualification IDs: `E10, E11, H01, H06, H07, noise-00000, noise-00001, noise-00002, noise-00003, noise-00004, noise-00005`. The scriptwriting registry now pins H01/H06/H07 and record-level qualifier links preserve known exceptions. This does not solve semantic relevance for unseen cases; explicit anchors protect only known essentials.

## Static context budgets

| Component | UTF-8 bytes | Budget |
|---|---:|---:|
| core_instructions | 14376 | 16000 |
| active_index_profile | 5832 | 9000 |
| domain_policies | 8651 | 16000 |

These counts exclude mandatory initial calibration reference (16,276 bytes), the actual script, financial model, tool output, conversation history and model/system instructions. Byte budgets are not token counts or a total context guarantee. The local retrieval algorithm scans archives and has increasing scan cost; it bounds retrieved records, not disk or CPU costs.

## Checkpoint and limitations

The test saved and restored an exact artifact and state five times, detected tampering, changed artifacts, mismatched releases, budget overflow and missing required evidence. These are deterministic file operations, not tests of actual model compaction. No live cross-conversation persistence, isolated agent execution, editorial agreement, causal improvement or production autonomy has been validated. The skills-only host must actually support file tools for these mechanics to be used; no new server, API or credentials were introduced. V1.2 is an unpublished comparison candidate.

Baseline archive SHA-256: `87e687b634e35356a5356cd02e026ce4b95bceea24ef5df16477f7bb8d2cf1cf`.
