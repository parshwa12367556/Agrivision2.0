# T004-H Scenario G approval preflight

**Disposition: NOT APPROVED.** This package prepares Scenario G for explicit human review only. No human decision was changed, no authorization was approved, no images were materialized, and no training was started.

## Hash and record reconciliation

- Scenario G manifest actual SHA-256: `2dadc6830da158299ac06a5238a4f8e978f19b2a6be37b0ad59dd04ee94cf339`.
- Scenario B manifest unchanged: `b418bb1e165c338721872cbbe8bf7d2ed6dc520a808fba8d9d1aa34fa159351b`.
- Scenario C manifest unchanged: `180681b3011e23be5d7f491cf82e22d24439c98eeeeade5c08047d16454ce420`.
- Source records: 10,361; assigned: 10,343; existing holds: 18.
- All B/C/G record IDs, source filenames, labels, publisher splits and image SHA-256 values reconcile against the 10,361-row image inventory.
- G preserves the six-class index mapping and exact B/C partition class counts:

| Class | Index | Train | Validation | Test |
|---|---:|---:|---:|---:|
| early_leaf_spot_1 | 0 | 1211 | 260 | 260 |
| early_rust_1 | 1 | 1031 | 221 | 221 |
| healthy_leaf_1 | 2 | 1304 | 279 | 279 |
| late_leaf_spot_1 | 3 | 1328 | 284 | 284 |
| nutrition_deficiency_1 | 4 | 1160 | 249 | 248 |
| rust_1 | 5 | 1207 | 258 | 259 |

Overall split counts are **7,241 train / 1,551 validation / 1,551 test**. The 18 existing holds remain exactly the Scenario B-scoped approved-holds record; this preflight does not rebind that approval to G.

## Leakage and duplicate checks

- All **1,715** near-duplicate screening relationships were reconciled. Scenario G has 0 assigned-endpoint cross-partition candidates; two candidates have a held endpoint and remain separately reported.
- **10** exact-SHA groups cover **20** records. No exact-SHA group crosses G partitions; no assigned record ID or exact image hash is repeated across splits.
- The 12 T004D ledger pairs remain unresolved and are co-grouped as constraints. The other 13 are algorithmic candidates with no current pair decision. All G candidate-graph grouping remains precautionary and is not an equivalence finding.

## Human review status and preserved submissions

The current [T004D pair ledger](T004D_PAIR_DECISIONS.csv) has 12 `UNRESOLVED` rows with blank evidence/reviewer/timestamps. Three immutable historical submission files are retained: `T004D_PAIR_SUBMISSION_0bd4a5dec0a40354f020d889_ORIGINAL.json`, `T004D_PAIR_SUBMISSION_87ee033b957126cb1908e34c_ORIGINAL.json`, `T004D_PAIR_SUBMISSION_f4c83bfbdb09014e3a2887f5_ORIGINAL.json`. Two contain 12 generic equivalence assertions each with blank reviewer fields. The third contains 11 such assertions plus one entry explicitly marked synthetic test. These unsupported historical assertions are not accepted as validated human decisions; the current ledger remains unresolved. The 13 additional candidates have no T004D pair decision.

Use the [consolidated 25-pair inventory](T004H_APPROVAL_PREFLIGHT/T004H_25_PAIR_REVIEW_INVENTORY.csv) and [linked evidence checklist](T004H_APPROVAL_PREFLIGHT/T004H_EVIDENCE_RESOLUTION_CHECKLIST.md) to review original source images and available metadata. The checklist records image ancestry, specimen identity, and augmentation lineage as **UNKNOWN** pending verifiable evidence.

## Selection and materialization authorization draft

The separate proposal is [T004H_SCENARIO_G_PROPOSAL.json](T004H_APPROVAL_PREFLIGHT/T004H_SCENARIO_G_PROPOSAL.json); the [authorization template](T004H_APPROVAL_PREFLIGHT/T004H_SCENARIO_G_AUTHORIZATION_TEMPLATE.json) is **unsigned and not approved**. It binds the G manifest hash, proposal hash, exclusion-policy hash, and existing holds-record hash. The existing holds record is B-scoped; the template explicitly requires a human to reaffirm its application to G. Reviewer and signature fields are blank.

Required input hashes: exclusion policy `b8b52343828de82c4a6bfa1725bb673d9e44321ee489258bfc2c6c26d4154a42`; existing approved holds record `de83aa657ea9298f005bea9a2e3be6fb3c8aec3a9bf8c8474e70fa56ce66c1e7`; source archive `b15a69b3ce431ae239e96d94fd2d68b02f6a4fb95e70c7c419c8860e42b387c3`. The proposal hash is `018a1a8d40706d73de88d37a878fc33128d06b5990292274b769e38cd6dc5e39`.

## Gate compatibility

The [gate compatibility report](T004H_APPROVAL_PREFLIGHT/T004H_GATE_COMPATIBILITY.md) documents that current materialization, readiness and Colab gates are Scenario B-specific. They do not currently approve G. A future G-aware implementation must bind every approval to exact hashes and enforce G counts/holds without weakening existing fail-closed behavior. No gate, notebook, training flag, manifest, or decision was changed.

## Required next human actions

1. Resolve the 12 current ledger pairs through a G-compatible review process, addressing the discrepancy with preserved unsupported submissions; separately review the 13 additional candidates. Cite source records, or leave outcomes unresolved where evidence is unavailable.
2. Investigate image ancestry, plant/specimen/capture identity, and augmentation lineage. These remain UNKNOWN; dHash and filename patterns are not provenance.
3. Have the dataset owner and an independent reviewer select or reject Scenario G by its exact manifest and proposal hashes, confirm the six class counts and 18 holds, and explicitly accept or reject full-graph transitive grouping.
4. Obtain a separate G-aware materialization authorization after the gate compatibility work is implemented and independently validated.
5. Obtain a separate training approval only after materialization/readiness verification; keep Colab training disabled until then.

## Preserved review artifact hashes

| Artifact | SHA-256 |
|---|---|
| Current T004D decision ledger | `bbd42f228b2fb41d65471979b2e126d243fb77f238da3b5acbcbb90848bd9a89` |
| Scenario B-scoped approved-holds record | `de83aa657ea9298f005bea9a2e3be6fb3c8aec3a9bf8c8474e70fa56ce66c1e7` |
| Exclusion-policy record | `b8b52343828de82c4a6bfa1725bb673d9e44321ee489258bfc2c6c26d4154a42` |
| `T004D_PAIR_SUBMISSION_0bd4a5dec0a40354f020d889_ORIGINAL.json` | `3f86c5b14f7386d04e05f8181e307ec8543dae403aa5f16ed96219602c53b994` |
| `T004D_PAIR_SUBMISSION_87ee033b957126cb1908e34c_ORIGINAL.json` | `ae8fa0df42c754a1170d997c9696dd235e45355492ebf25b2a37d05ee924acc9` |
| `T004D_PAIR_SUBMISSION_f4c83bfbdb09014e3a2887f5_ORIGINAL.json` | `9ace866777a010e5393ca77b90987ebe4c9fd47a068c134da259496487b3f64e` |

## Automated validation

- `python -m pytest -q`: 72 passed.
- `python -m ruff check src tests`: all checks passed.
- `python -m pip check`: no broken requirements.

No materialization or training occurred.
