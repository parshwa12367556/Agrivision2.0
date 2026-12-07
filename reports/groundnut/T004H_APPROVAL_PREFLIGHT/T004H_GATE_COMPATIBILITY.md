# T004-H Scenario G gate-compatibility assessment

**Result: BLOCKED.** The current materialization, readiness and Colab gates are Scenario B-specific. No gate was changed or weakened.

## Existing materialization gate

The [materializer](../../../src/agrivision/datasets/groundnut_split.py) consumes a five-file `t004_*` bundle. Its manifest validator expects the Scenario B `candidate_family_id` schema, while the Scenario G manifest records `scenario_g_component_id` and both B/C comparison partitions. The existing G directory is an audit/proposal bundle, not a materializer-ready approved bundle.

`require_approval` binds the decision's scenario and manifest digest only inside its Scenario B conditional. A future Scenario G implementation must add an explicit G branch that verifies the exact G manifest, proposal, policy, holds, archive, reviewer identity, and record-level hold decisions; it must not rely on the current non-B fall-through. `materialize` currently pins expected class counts only for B, so G counts must be explicitly enforced rather than skipped.

## Existing training-readiness and Colab gates

[validate_training_readiness](../../../src/agrivision/training/readiness.py) requires `proposal.scenario == B`, fixed B class counts, B bundle hashes, and a T004-D export bound to the B manifest with exactly 12 pair rows. The [Colab notebook](../../../notebooks/colab/agrivision_training.ipynb) points to `T004C_SCENARIO_B_BUNDLE`; its F gate calls that same B-only validator. `TRAINING_ENABLED` remains `False`.

The current pair-review exporter and validator also bind decisions to the Scenario B manifest and its 12-pair inventory. They cannot represent the 13 additional G review candidates as a complete G-bound decision set.

## Required changes before G can pass

1. Add a versioned G bundle and schema, preserving existing B defaults and validation behavior.
2. Require an explicit allowed scenario and bind approval to the exact G manifest, G proposal, exclusion policy, approved-holds record, and source archive hashes for every scenario; reject all unmatched scenario/hash pairs.
3. Enforce the 10,343 assigned records, 18 holds, six-class mapping/counts, unique IDs, output paths, exact-SHA integrity, full 1,715-edge audit, and separate test-tree layout in G-aware materialization and readiness checks.
4. Provide a G-bound human-review export for all 25 relationships; keep current B decisions and the three preserved original submissions immutable. Do not treat historical unsupported claims as completed review.
5. Update the Colab handoff only after the G-specific readiness gate has passed; keep test data excluded and training disabled until a separate training approval.

These changes are future prerequisites only; this preflight does not implement them. Existing gates remain fail-closed for this proposal.
