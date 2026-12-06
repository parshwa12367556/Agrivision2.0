# T004-F Scenario C automated verification

## Results

- `python -m pytest -q`: **66 passed in 5.36s**.
- `python -m ruff check src tests`: **All checks passed**.
- `python -m pip check`: **No broken requirements found**.
- Scenario C generation was repeated in a temporary report directory. The manifest,
  both audit CSVs, verification JSON, comparison report, and leakage report were
  byte-identical to the first generation.
- The manifest SHA-256 file matched the generated CSV and verification summary:
  `180681b3011e23be5d7f491cf82e22d24439c98eeeeade5c08047d16454ce420`.
- Independent output checks confirmed 10,361 unique record IDs, 10,343 assigned
  records, 18 preserved holds, all 1,715 near-candidate rows, 12 precautionary pairs
  co-assigned, 13 residual cross-partition candidates, and zero cross-partition exact
  SHA-256 groups.

## Scope and safeguards

The test and verification runs read the existing archive, raw image inventory,
Scenario B proposal, pair decisions, holds, and candidate evidence. They did not
modify source images or historical review records, materialize a dataset, create or
bypass approval records, enable training, download weights, or start model training.

Scenario C remains a proposed split only. Passing automated checks establishes
reproducibility and structural integrity, not scientific independence or absence of
unmeasured leakage.
