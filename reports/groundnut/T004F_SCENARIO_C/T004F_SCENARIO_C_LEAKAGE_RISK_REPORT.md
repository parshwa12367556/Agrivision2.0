# T004-F Scenario C leakage-risk assessment

**Assessment:** Scenario C is a conservative split proposal only. It is not approved,
materialized, scientifically independent, or demonstrated leakage-free.

## Inputs and precautionary grouping

- Audited image records: 10,361; all raw image bytes matched
  their SHA-256 values in the existing inventory.
- Scenario B manifest verified: `b418bb1e165c338721872cbbe8bf7d2ed6dc520a808fba8d9d1aa34fa159351b`.
- Approved reversible holds preserved unchanged: 18.
- The 12 T004-D decisions remain `UNRESOLVED`; Scenario C uses those 12 pair links
  only as conservative grouping constraints. No reviewer decision or provenance claim
  was created or changed.
- Exact-byte SHA-256 groups were also kept within one assigned partition.

## All near-duplicate candidates

| Relationship status | Scenario B | Scenario C |
|---|---:|---:|
| Cross-partition candidate | 12 | 13 |
| Same-partition candidate | 1,701 | 1,700 |
| Candidate with a held endpoint | 2 | 2 |
| Total audited | 1,715 | 1,715 |

All 1,715 records are listed in
`T004F_SCENARIO_C_NEAR_DUPLICATE_AUDIT.csv`. The 12 constrained pairs were all
cross-partition in Scenario B and are co-assigned in Scenario C. The remaining
13 cross-partition rows are unresolved
screening candidates, not scientifically confirmed duplicates or evidence of leakage.

## Exact duplicates and integrity

- Exact-byte duplicate groups: 10.
- Records in exact-byte groups: 20.
- Cross-partition exact-SHA groups in Scenario B: 0.
- Cross-partition exact-SHA groups in Scenario C: 0.
- Scenario C record IDs appearing in multiple partitions: 0.
- Scenario C exact SHA-256 values appearing in multiple partitions: 0.

The 10 duplicate groups and their held/partition assignments are
listed in `T004F_SCENARIO_C_EXACT_DUPLICATE_AUDIT.csv`. Held records remain held;
this proposal does not authorize applying exclusions or copying images.

## Residual research risks

- The dHash/name-screen candidate list is a review heuristic. Similarity does not prove
  shared ancestry, and crops, rotations, color changes, or other transformations may
  evade it.
- Original-image lineage, plant/specimen identity, and publisher augmentation history
  remain undocumented. Grouping the 12 uncertain pairs is precautionary, not a finding.
- The internal test derives from the same publisher dataset and cannot establish
  independent field generalization. No independent external field test set is documented.
- Scenario C allocation and candidate-crossing minimization are deterministic and
  class-stratified but heuristic; they do not prove group independence or global optimality.
- Human approval of the Scenario C proposal, materialization authorization, and a separate
  training go-ahead are absent. No materialization or training occurred.
