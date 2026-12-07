# T004-G Scenario C split-risk optimization

**Status:** comparative research assessment and unapproved proposal only. No dataset was materialized and no training was started.

## Baselines and proposed manifest

- Scenario B manifest SHA-256: `b418bb1e165c338721872cbbe8bf7d2ed6dc520a808fba8d9d1aa34fa159351b`.
- Scenario C manifest SHA-256 (unchanged): `180681b3011e23be5d7f491cf82e22d24439c98eeeeade5c08047d16454ce420`.
- Scenario G risk-optimized proposal SHA-256: `2dadc6830da158299ac06a5238a4f8e978f19b2a6be37b0ad59dd04ee94cf339`.
- Scenario G is separate from and does not replace either baseline.
- The 12 existing T004-D decisions remain `UNRESOLVED`; no human decision or provenance claim was changed.

## The 13 Scenario C residual candidates

Each row below remains an algorithmic screening candidate. For the residual 13, no T004-D pair decision is recorded; visual similarity and dHash distance do not establish shared ancestry.

| Candidate ID | Record A / source filename | Class / C partition | Record B / source filename | Class / C partition | dHash distance | Evidence status |
|---|---|---|---|---|---:|---|
| `c6ddf7a6e28aef46514f73e8c7c5a9e86c2b0176611ce5f4e26c1960054093c7` | `groundnut-v3-881b458c48066dfc1c69fc308c85f218b03e30f485ad33389f6ad8501a08bfff` / `Groundnut_Leaf_dataset/test/nutrition_deficiency_1/dr_0_9637.jpg` | nutrition_deficiency_1 / val | `groundnut-v3-1c0982fd9abb2c88546870bba2089e149bf95dcb412e7a0a32d596ee511b2dbd` / `Groundnut_Leaf_dataset/test/nutrition_deficiency_1/dr_0_3312.jpg` | nutrition_deficiency_1 / train | 5 | No T004-D decision; screening candidate only |
| `a0313697962e72c6de6968454651024cdfa1ee5247b051ed517dcf89e443e357` | `groundnut-v3-1e871f506ca4ca366e4f460908ceea6955b65c72c29807d99b38736d81141789` / `Groundnut_Leaf_dataset/test/early_leaf_spot_1/dr_2_2584.jpg` | early_leaf_spot_1 / test | `groundnut-v3-77bbec7e271d223181d3bfca69a9be4b63bc667377f05cb4589f5724d96cb434` / `Groundnut_Leaf_dataset/test/early_leaf_spot_1/dr_2_1942.jpg` | early_leaf_spot_1 / val | 5 | No T004-D decision; screening candidate only |
| `42f1760b160cc795422b32fd7879235fce150d7ced86d4b2754d31e2863e24dd` | `groundnut-v3-1d48a812ba3a41b1880c8c9b212045559ea413297088af469a1dba5ac6f93871` / `Groundnut_Leaf_dataset/test/early_rust_1/dr_2_5107.jpg` | early_rust_1 / test | `groundnut-v3-054663aacc927e9bf41c627b3d1ba2e1452a9950e114704e075280455e76b429` / `Groundnut_Leaf_dataset/test/early_rust_1/dr_2_6593.jpg` | early_rust_1 / val | 3 | No T004-D decision; screening candidate only |
| `7c4f06e2c551643da5134e10e585fdc6dc3d9e55e46a27b120983afea8117b85` | `groundnut-v3-3427815195912e486be53946cbe1e3cb749e521e5fe246195268ebc43b04ce38` / `Groundnut_Leaf_dataset/test/nutrition_deficiency_1/dr_0_918.jpg` | nutrition_deficiency_1 / val | `groundnut-v3-1c0982fd9abb2c88546870bba2089e149bf95dcb412e7a0a32d596ee511b2dbd` / `Groundnut_Leaf_dataset/test/nutrition_deficiency_1/dr_0_3312.jpg` | nutrition_deficiency_1 / train | 2 | No T004-D decision; screening candidate only |
| `999176b9a2d81d90de12e21650f8130b552ddaf2610ab6c10f722612d8d64e7c` | `groundnut-v3-3886d91c25646be7a6480478fbcfc075d92582b3e5a05c6f889e347d9bf24e8f` / `Groundnut_Leaf_dataset/test/healthy_leaf_1/dr_3_3553.jpg` | healthy_leaf_1 / train | `groundnut-v3-f96df54fe796f0bc35eb043db749f99815f8f499002f0412cb0484e712a12beb` / `Groundnut_Leaf_dataset/test/healthy_leaf_1/dr_3_9168.jpg` | healthy_leaf_1 / test | 4 | No T004-D decision; screening candidate only |
| `2c26ef2277934171a829c0e5133d46447b0c34da90c93ad1240a3f2ff67c4482` | `groundnut-v3-3886d91c25646be7a6480478fbcfc075d92582b3e5a05c6f889e347d9bf24e8f` / `Groundnut_Leaf_dataset/test/healthy_leaf_1/dr_3_3553.jpg` | healthy_leaf_1 / train | `groundnut-v3-0816e1882071b2df957f30e62ea780927fe2d2453df2c7c2a1d335e42a10f23a` / `Groundnut_Leaf_dataset/test/healthy_leaf_1/dr_3_9022.jpg` | healthy_leaf_1 / test | 5 | No T004-D decision; screening candidate only |
| `beacde95ed62443cc5e12f30033234ff31261fd02d753470bf78a761d1b2f0e5` | `groundnut-v3-05ef80e5f257ab52cb648e3380d6b61d726583487e9b735a9ccd7ee7100119ef` / `Groundnut_Leaf_dataset/test/early_leaf_spot_1/dr_0_3454.jpg` | early_leaf_spot_1 / val | `groundnut-v3-4685c7510f50234c5c87a5f134764838055d033665b21fc68ea3e25305a74881` / `Groundnut_Leaf_dataset/test/early_leaf_spot_1/dr_0_2586.jpg` | early_leaf_spot_1 / train | 5 | No T004-D decision; screening candidate only |
| `8ef748ee75169c459510e5d2c85a03fe1fabcda8f30dbf27e4b56df1c1241ce9` | `groundnut-v3-5052d71fada0c9e577b0e9b97e3bc1c44a011fadee54c5588cb7e64dbe41c37a` / `Groundnut_Leaf_dataset/test/early_leaf_spot_1/dr_2_6364.jpg` | early_leaf_spot_1 / test | `groundnut-v3-4c9d41a665706cbb3a76674406f229941aadadf2a91a9f153dab472653d1eb3e` / `Groundnut_Leaf_dataset/test/early_leaf_spot_1/dr_2_1347.jpg` | early_leaf_spot_1 / train | 5 | No T004-D decision; screening candidate only |
| `5a2dcb05074f8c82197e916b8ba6734989f077ccba558d5cca701e409fed2fd0` | `groundnut-v3-098f00f1b3317b74b4d7fec2beedd25a674bd80d4dd09f5031ff02a664a92c3b` / `Groundnut_Leaf_dataset/test/nutrition_deficiency_1/dr_1_1202.jpg` | nutrition_deficiency_1 / test | `groundnut-v3-1da138c919ecb5d6a104a165a15e2f044cdd3f5fa7b44810e2708d24f24ce4ec` / `Groundnut_Leaf_dataset/test/nutrition_deficiency_1/dr_1_2731.jpg` | nutrition_deficiency_1 / train | 4 | No T004-D decision; screening candidate only |
| `16b4dee2fe22b6b8819c620d3155b0d0a56d51bc7d070227238aa66a725dd429` | `groundnut-v3-bfa6e748eb61d745729ae7aa9fce0ed6f1a3fc08b60cac5e2e49f59b920181ab` / `Groundnut_Leaf_dataset/test/early_leaf_spot_1/dr_2_100.jpg` | early_leaf_spot_1 / test | `groundnut-v3-4c9d41a665706cbb3a76674406f229941aadadf2a91a9f153dab472653d1eb3e` / `Groundnut_Leaf_dataset/test/early_leaf_spot_1/dr_2_1347.jpg` | early_leaf_spot_1 / train | 3 | No T004-D decision; screening candidate only |
| `a893be1e3dc0b09c73cabe4790194b53af06d0983417bf9eaef1f7746e5c4564` | `groundnut-v3-7d5aaa4fd3136c971cce6e5858a55ff69ae0e34a7ebcc7a349a48eac8a58dbf6` / `Groundnut_Leaf_dataset/test/nutrition_deficiency_1/dr_3_6554.jpg` | nutrition_deficiency_1 / train | `groundnut-v3-7266f6a8ac8f6bf717a6487742e506ac0abb74508a8c062b6e0cd86f5f218976` / `Groundnut_Leaf_dataset/test/nutrition_deficiency_1/dr_3_7625.jpg` | nutrition_deficiency_1 / test | 5 | No T004-D decision; screening candidate only |
| `11a9803b4e23ee542222ad5542b5ee1a27597b2abeae0984b381af150ed711e9` | `groundnut-v3-d0e3d1d4683f2360152d43afe0525529bad921d90b3946f69c7ff3cbc2363131` / `Groundnut_Leaf_dataset/test/early_leaf_spot_1/dr_2_135.jpg` | early_leaf_spot_1 / test | `groundnut-v3-4c9d41a665706cbb3a76674406f229941aadadf2a91a9f153dab472653d1eb3e` / `Groundnut_Leaf_dataset/test/early_leaf_spot_1/dr_2_1347.jpg` | early_leaf_spot_1 / train | 3 | No T004-D decision; screening candidate only |
| `5b80470906aca2faeecb10e21b43453c824b8ee36483a011d683bc80d4c57750` | `groundnut-v3-9b1742a6f21a59601670f0fb0981d4a484752829df2e91d99294deb882a14212` / `Groundnut_Leaf_dataset/test/early_leaf_spot_1/dr_2_9304.jpg` | early_leaf_spot_1 / test | `groundnut-v3-4c9d41a665706cbb3a76674406f229941aadadf2a91a9f153dab472653d1eb3e` / `Groundnut_Leaf_dataset/test/early_leaf_spot_1/dr_2_1347.jpg` | early_leaf_spot_1 / train | 5 | No T004-D decision; screening candidate only |

## Risk comparison: original 12 and residual 13

| Set | Count | dHash distance distribution | Same class | Same publisher split | Formal evidence status |
|---|---:|---|---:|---:|---|
| Original targeted pairs | 12 | 3: 1, 4: 1, 5: 10 | 12 | 12 | All 12 T004-D decisions remain UNRESOLVED |
| Scenario C residual crossings | 13 | 2: 1, 3: 3, 4: 2, 5: 7 | 13 | 13 | No T004-D pair decision recorded for these 13 |

The residual set has one distance-2 relationship; the other 12 have distances 3-5. The original set has one distance-3, one distance-4, and ten distance-5 relationships. Their heuristic distance profiles overlap substantially. The residual candidates are not higher-confidence provenance evidence merely because they were not previously selected for review.

## Full-graph sensitivity and feasibility

Scenario G forms connected components over all 1,715 near-duplicate candidate edges and all exact-SHA groups. This treats edges only as precautionary co-assignment constraints, not as proven ancestry. The deterministic greedy assignment fits every active component while preserving Scenario B/C's exact per-class split counts. It is not a globally optimal assignment or a scientific independence claim.

- Full inventory components: 8,903; active components: 8,897.
- Active non-singleton components: 912, containing 2,358 assigned records; largest active component has 17 records.
- Active components mixing classes: 0; active components crossing Scenario G partitions: 0.
- Candidate crossings with both endpoints assigned: B 12; C 13; G 0. Held-endpoint candidate relationships: 2 in each scenario.

## Split counts and class stratification

| Partition | Scenario B | Scenario C | Scenario G | G ratio | Target | Deviation (pp) |
|---|---:|---:|---:|---:|---:|---:|
| train | 7,241 | 7,241 | 7,241 | 70.009% | 70% | +0.009 |
| val | 1,551 | 1,551 | 1,551 | 14.996% | 15% | -0.004 |
| test | 1,551 | 1,551 | 1,551 | 14.996% | 15% | -0.004 |

All six class counts in each partition are identical to Scenario B and Scenario C; the 18 approved reversible holds remain unchanged.

| Class | B train | C train | G train | B val | C val | G val | B test | C test | G test |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| early_leaf_spot_1 | 1211 | 1211 | 1211 | 260 | 260 | 260 | 260 | 260 | 260 |
| early_rust_1 | 1031 | 1031 | 1031 | 221 | 221 | 221 | 221 | 221 | 221 |
| healthy_leaf_1 | 1304 | 1304 | 1304 | 279 | 279 | 279 | 279 | 279 | 279 |
| late_leaf_spot_1 | 1328 | 1328 | 1328 | 284 | 284 | 284 | 284 | 284 | 284 |
| nutrition_deficiency_1 | 1160 | 1160 | 1160 | 249 | 249 | 249 | 248 | 248 | 248 |
| rust_1 | 1207 | 1207 | 1207 | 258 | 258 | 258 | 259 | 259 | 259 |

Records moved: Scenario C → G: 30; Scenario B → G: 52.

## Complete candidate and exact-duplicate re-audit

| Candidate relationship status | Scenario B | Scenario C | Scenario G |
|---|---:|---:|---:|
| Cross-partition, both assigned | 12 | 13 | 0 |
| Same-partition, both assigned | 1,701 | 1,700 | 1,713 |
| Held endpoint | 2 | 2 | 2 |
| Total candidate relationships audited | 1,715 | 1,715 | 1,715 |

All 1,715 relationships are in `T004G_NEAR_DUPLICATE_AUDIT.csv`. The 18 holds remain excluded from assignment; held-endpoint candidates are reported rather than misclassified as assigned-partition crossings.

Exact-byte duplicate groups: 10; records: 20. Cross-partition exact-SHA groups: 0 in B, C, and G. No assigned record ID or exact SHA-256 spans Scenario G partitions.

## Automated validation

- `python -m pytest -q`: 70 passed.
- `python -m ruff check src tests`: all checks passed.
- `python -m pip check`: no broken requirements.

## Limitations and residual research risk

- The dHash/name-screen candidate graph is a review heuristic. Connected components can over-group unrelated records through transitive paths; the component edges do not establish ancestry or specimen identity.
- Original-image lineage, plant/specimen identity, and publisher augmentation history remain undocumented. The screening can also miss crops, rotations, color changes, or other transformations.
- The internal test remains from the same publisher dataset. This split cannot establish independent field generalization or prove absence of unmeasured leakage.
- Scenario G is a deterministic sensitivity proposal, not an approved dataset split. The greedy assignment preserves exact class counts but does not prove a globally minimum-movement or globally optimal allocation.

## Exact next human approvals

1. A qualified reviewer must inspect the 13 residual relationships using the original images and available source records, and separately resolve the existing 12 T004-D pairs through the established review workflow. No decision is pre-filled by this report.
2. The dataset owner and an independent reviewer must select and approve either Scenario C or the separate Scenario G manifest by its exact SHA-256, explicitly accepting or rejecting the full-graph transitive grouping sensitivity and confirming the six-class counts and 18 holds.
3. A designated data steward must separately authorize materialization of the chosen manifest. That approval must not alter existing holds or create unreviewed pair decisions.
4. Any later GPU training requires a separate explicit training approval after materialization verification. No approval, materialization, or training was performed in this task.

See the adjacent manifest and SHA-256 file, complete candidate audit, exact duplicate audit, and verification summary for machine-readable evidence.
