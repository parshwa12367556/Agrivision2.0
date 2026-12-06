# T004-F Scenario B vs Scenario C comparison

**Scenario C status:** PROPOSAL ONLY; NOT APPROVED

Scenario C treats the 12 existing `UNRESOLVED` candidate pairs as precautionary
grouping constraints. This does not confirm equivalence, ancestry, or specimen identity.
The original Scenario B manifest and human review records are unchanged.

- Scenario B manifest SHA-256: `b418bb1e165c338721872cbbe8bf7d2ed6dc520a808fba8d9d1aa34fa159351b`
- Scenario C manifest SHA-256: `180681b3011e23be5d7f491cf82e22d24439c98eeeeade5c08047d16454ce420`
- Scenario C records moved from Scenario B: 24
- Scenario C eligible/held records: 10,343 / 18

## Partition size and ratio comparison

| Partition | Scenario B | Scenario C | Scenario C ratio | Target | Deviation (pp) |
|---|---:|---:|---:|---:|---:|
| train | 7,241 | 7,241 | 70.009% | 70% | +0.009 |
| val | 1,551 | 1,551 | 14.996% | 15% | -0.004 |
| test | 1,551 | 1,551 | 14.996% | 15% | -0.004 |

## Per-class counts and moved records

| Class | Source | Held | B train | C train | B val | C val | B test | C test | Moved |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| early_leaf_spot_1 | 1,731 | 0 | 1,211 | 1,211 | 260 | 260 | 260 | 260 | 6 |
| early_rust_1 | 1,474 | 1 | 1,031 | 1,031 | 221 | 221 | 221 | 221 | 2 |
| healthy_leaf_1 | 1,871 | 9 | 1,304 | 1,304 | 279 | 279 | 279 | 279 | 2 |
| late_leaf_spot_1 | 1,896 | 0 | 1,328 | 1,328 | 284 | 284 | 284 | 284 | 4 |
| nutrition_deficiency_1 | 1,665 | 8 | 1,160 | 1,160 | 249 | 249 | 248 | 248 | 6 |
| rust_1 | 1,724 | 0 | 1,207 | 1,207 | 258 | 258 | 259 | 259 | 4 |

## Record transitions

| From Scenario B | To Scenario C | Moved records |
|---|---|---:|
| test | train | 8 |
| test | val | 2 |
| train | test | 8 |
| train | val | 2 |
| val | test | 2 |
| val | train | 2 |

Class counts and partition sizes are preserved from Scenario B. For each of the 12
pair groups, the moved endpoint was balanced by a same-class singleton exchange.
A deterministic local search minimized cross-partition counts over all 1,715 candidate
relationships; Scenario B had 12
and Scenario C has 13.
The optimization is local, not globally optimal, and candidate crossings are not
proof of leakage.

Materialization and training remain unauthorized and were not performed.
