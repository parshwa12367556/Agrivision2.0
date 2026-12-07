# T004-H 25-pair evidence-resolution checklist

**Use:** reviewer aid only. Blank checkboxes and fields are intentional. Do not infer a decision from Scenario G grouping.

## Evidence sources

- Original image metadata: [images.jsonl](../../../data/manifests/groundnut_v3/images.jsonl).
- Candidate screening metadata: [near_duplicate_candidates.csv](../../../data/manifests/groundnut_v3/near_duplicate_candi dates.csv).
- Exact-byte groups: [exact_duplicates.jsonl](../../../data/manifests/groundnut_v3/exact_duplicates.jsonl).
- Current pair ledger: [T004D_PAIR_DECISIONS.csv](../../../reports/groundnut/T004D_PAIR_DECISIONS.csv).
- Preserved historical submissions: [T004D_PAIR_SUBMISSION_0bd4a5dec0a40354f020d889_ORIGINAL.json](../../../reports/groundnut/audit/T004D_PAIR_SUBMISSION_0bd4a5dec0a40354f020d889_ORIGINAL.json), [T004D_PAIR_SUBMISSION_87ee033b957126cb1908e34c_ORIGINAL.json](../../../reports/groundnut/audit/T004D_PAIR_SUBMISSION_87ee033b957126cb1908e34c_ORIGINAL.json), [T004D_PAIR_SUBMISSION_f4c83bfbdb09014e3a2887f5_ORIGINAL.json](../../../reports/groundnut/audit/T004D_PAIR_SUBMISSION_f4c83bfbdb09014e3a2887f5_ORIGINAL.json).
- Machine-readable 25-pair index: [T004H_25_PAIR_REVIEW_INVENTORY.csv](T004H_25_PAIR_REVIEW_INVENTORY.csv).

Metadata includes class, publisher split, B/C/G partition, dimensions, image format, dHash and exact SHA-256. Original-image ancestry, specimen identity and augmentation lineage are UNKNOWN unless independently established.

## 01. T004D_HISTORICAL_PAIR: `groundnut-b-pair-ec79b351ef67953d05f5e7b0dec74f1964b0a2682cde3f1f7759e5403df553ad`

- Candidate ID: `ec79b351ef67953d05f5e7b0dec74f1964b0a2682cde3f1f7759e5403df553ad`.
- T004D pair ID: `groundnut-b-pair-ec79b351ef67953d05f5e7b0dec74f1964b0a2682cde3f1f7759e5403df553ad`.
- Current decision ledger: `UNRESOLVED`.
- Historical submission status: 2 unverified equivalence assertions (reviewer field blank); 1 synthetic-test entries; 0 unresolved entries.
- Evidence state: Historical claims are unverified; current ledger remains unresolved.
- Precautionary grouping: `Full near-candidate graph component; precautionary only`.
- dHash Hamming distance: 3; cross-label flag: 0; cross-publisher-split flag: 0.
- Image A: [dr_4_419.jpg](../../../data/raw/groundnut_v3/Groundnut_Leaf_dataset/test/rust_1/dr_4_419.jpg) — `groundnut-v3-bbbe37a28ac6340afe18c940c51016049d8510a321f8a5b0e9edc1ed7ac4b884`, rust_1, publisher `test`, B/C/G partitions `test/train/train`, 256×256 JPEG, dHash `6c66c2da0d0f0f4c`, SHA-256 `15d3292b46443b87c566edd4a9248a625137848cec7f4e57028a39383634d0cb`.
- Image B: [dr_4_1473.jpg](../../../data/raw/groundnut_v3/Groundnut_Leaf_dataset/test/rust_1/dr_4_1473.jpg) — `groundnut-v3-63ee39683d0945b25ae94a04924a7c7528e862a7b2238e7c0193a83aadec6e6f`, rust_1, publisher `test`, B/C/G partitions `train/train/train`, 256×256 JPEG, dHash `6c6ec2da0d0f1fcc`, SHA-256 `9aa524aa89c6704391eb3cd97d290337f75502c21ec635b5c8089c996445e022`.
- Reviewer checklist:
  - [ ] Compare the linked original images; note specific visual evidence.
  - [ ] Check source/original-image lineage; cite records or mark unavailable.
  - [ ] Check plant/specimen/capture identity; cite records or mark unavailable.
  - [ ] Check augmentation/transform history; cite records or mark unavailable.
  - [ ] Record limitations and evidence provenance; do not infer ancestry from dHash.
  - [ ] Submit a justified outcome through a G-compatible review process; do not edit the existing B-bound ledger.
- Reviewer outcome (complete only after review): `PENDING`; reviewer: `________`; date: `________`; evidence reference: `________`.
- Original-image ancestry: `UNKNOWN`; specimen identity: `UNKNOWN`; augmentation lineage: `UNKNOWN`.

## 02. T004D_HISTORICAL_PAIR: `groundnut-b-pair-4fb1d6a3af9940f255f0b0e158dacbb05e8e8156b41e16382e2e48b98e065f88`

- Candidate ID: `4fb1d6a3af9940f255f0b0e158dacbb05e8e8156b41e16382e2e48b98e065f88`.
- T004D pair ID: `groundnut-b-pair-4fb1d6a3af9940f255f0b0e158dacbb05e8e8156b41e16382e2e48b98e065f88`.
- Current decision ledger: `UNRESOLVED`.
- Historical submission status: 3 unverified equivalence assertions (reviewer field blank); 0 synthetic-test entries; 0 unresolved entries.
- Evidence state: Historical claims are unverified; current ledger remains unresolved.
- Precautionary grouping: `Full near-candidate graph component; precautionary only`.
- dHash Hamming distance: 4; cross-label flag: 0; cross-publisher-split flag: 0.
- Image A: [dr_2_8509.jpg](../../../data/raw/groundnut_v3/Groundnut_Leaf_dataset/test/early_leaf_spot_1/dr_2_8509.jpg) — `groundnut-v3-13ba6e9f86e0f2dc3c08d5fed711e1cfb5db9ca91e927693515a2d5b6b87745e`, early_leaf_spot_1, publisher `test`, B/C/G partitions `val/val/val`, 256×256 JPEG, dHash `dec7f381b9dbc7fe`, SHA-256 `01ddd753e928192568aa70b66b7339f6e41a712752e48227f6348a3109d57b00`.
- Image B: [dr_2_1942.jpg](../../../data/raw/groundnut_v3/Groundnut_Leaf_dataset/test/early_leaf_spot_1/dr_2_1942.jpg) — `groundnut-v3-77bbec7e271d223181d3bfca69a9be4b63bc667377f05cb4589f5724d96cb434`, early_leaf_spot_1, publisher `test`, B/C/G partitions `test/val/val`, 256×256 JPEG, dHash `de87f180b9d9c7fe`, SHA-256 `39ba6c281e964a2de6c358414282651b15ac91373c47034624bc1dc2155e7b70`.
- Reviewer checklist:
  - [ ] Compare the linked original images; note specific visual evidence.
  - [ ] Check source/original-image lineage; cite records or mark unavailable.
  - [ ] Check plant/specimen/capture identity; cite records or mark unavailable.
  - [ ] Check augmentation/transform history; cite records or mark unavailable.
  - [ ] Record limitations and evidence provenance; do not infer ancestry from dHash.
  - [ ] Submit a justified outcome through a G-compatible review process; do not edit the existing B-bound ledger.
- Reviewer outcome (complete only after review): `PENDING`; reviewer: `________`; date: `________`; evidence reference: `________`.
- Original-image ancestry: `UNKNOWN`; specimen identity: `UNKNOWN`; augmentation lineage: `UNKNOWN`.

## 03. T004D_HISTORICAL_PAIR: `groundnut-b-pair-18b12cf16533e3738155e8fbd2c1ee5fd24919b09aeb81313b2e655835d0d5b5`

- Candidate ID: `18b12cf16533e3738155e8fbd2c1ee5fd24919b09aeb81313b2e655835d0d5b5`.
- T004D pair ID: `groundnut-b-pair-18b12cf16533e3738155e8fbd2c1ee5fd24919b09aeb81313b2e655835d0d5b5`.
- Current decision ledger: `UNRESOLVED`.
- Historical submission status: 3 unverified equivalence assertions (reviewer field blank); 0 synthetic-test entries; 0 unresolved entries.
- Evidence state: Historical claims are unverified; current ledger remains unresolved.
- Precautionary grouping: `Full near-candidate graph component; precautionary only`.
- dHash Hamming distance: 5; cross-label flag: 0; cross-publisher-split flag: 0.
- Image A: [dr_0_3312.jpg](../../../data/raw/groundnut_v3/Groundnut_Leaf_dataset/test/nutrition_deficiency_1/dr_0_3312.jpg) — `groundnut-v3-1c0982fd9abb2c88546870bba2089e149bf95dcb412e7a0a32d596ee511b2dbd`, nutrition_deficiency_1, publisher `test`, B/C/G partitions `val/train/train`, 256×256 JPEG, dHash `9856268e1e3d78cc`, SHA-256 `7714f0d5ff9f175bb8e6fe54c4cc83cba93b3abde999a9640ef41aa36eb3b4af`.
- Image B: [dr_0_9640.jpg](../../../data/raw/groundnut_v3/Groundnut_Leaf_dataset/test/nutrition_deficiency_1/dr_0_9640.jpg) — `groundnut-v3-6952dd886723859bde84fa4d14cd6fd91d7c30e67062162e5cdba7ce8321148a`, nutrition_deficiency_1, publisher `test`, B/C/G partitions `train/train/train`, 256×256 JPEG, dHash `9015268e9e3d78cc`, SHA-256 `f49c1959e520e71437156a3c8df4eb0910a65e8c5282d183f698db0f820f7ca0`.
- Reviewer checklist:
  - [ ] Compare the linked original images; note specific visual evidence.
  - [ ] Check source/original-image lineage; cite records or mark unavailable.
  - [ ] Check plant/specimen/capture identity; cite records or mark unavailable.
  - [ ] Check augmentation/transform history; cite records or mark unavailable.
  - [ ] Record limitations and evidence provenance; do not infer ancestry from dHash.
  - [ ] Submit a justified outcome through a G-compatible review process; do not edit the existing B-bound ledger.
- Reviewer outcome (complete only after review): `PENDING`; reviewer: `________`; date: `________`; evidence reference: `________`.
- Original-image ancestry: `UNKNOWN`; specimen identity: `UNKNOWN`; augmentation lineage: `UNKNOWN`.

## 04. T004D_HISTORICAL_PAIR: `groundnut-b-pair-59cde4b7a953775d33d7c2eb89d89f166402de72f0497460cdef424e6762a0fa`

- Candidate ID: `59cde4b7a953775d33d7c2eb89d89f166402de72f0497460cdef424e6762a0fa`.
- T004D pair ID: `groundnut-b-pair-59cde4b7a953775d33d7c2eb89d89f166402de72f0497460cdef424e6762a0fa`.
- Current decision ledger: `UNRESOLVED`.
- Historical submission status: 3 unverified equivalence assertions (reviewer field blank); 0 synthetic-test entries; 0 unresolved entries.
- Evidence state: Historical claims are unverified; current ledger remains unresolved.
- Precautionary grouping: `Full near-candidate graph component; precautionary only`.
- dHash Hamming distance: 5; cross-label flag: 0; cross-publisher-split flag: 0.
- Image A: [dr_2_5107.jpg](../../../data/raw/groundnut_v3/Groundnut_Leaf_dataset/test/early_rust_1/dr_2_5107.jpg) — `groundnut-v3-1d48a812ba3a41b1880c8c9b212045559ea413297088af469a1dba5ac6f93871`, early_rust_1, publisher `test`, B/C/G partitions `val/test/test`, 256×256 JPEG, dHash `660e140b1e3d377e`, SHA-256 `1f3c202efbd3433d1a1e4bdd643348e00dffd1250f337e57dc0440b425c51ce0`.
- Image B: [dr_2_5681.jpg](../../../data/raw/groundnut_v3/Groundnut_Leaf_dataset/test/early_rust_1/dr_2_5681.jpg) — `groundnut-v3-1d24562793e88259cd8745c3674bf02892851ec2795b4f2af3b945ce4705d751`, early_rust_1, publisher `test`, B/C/G partitions `test/test/test`, 256×256 JPEG, dHash `2606140b1a3d3f6e`, SHA-256 `e3f119cdc556296c71347f1173962ca9d30a3bec30865622fd4d58eb06693a19`.
- Reviewer checklist:
  - [ ] Compare the linked original images; note specific visual evidence.
  - [ ] Check source/original-image lineage; cite records or mark unavailable.
  - [ ] Check plant/specimen/capture identity; cite records or mark unavailable.
  - [ ] Check augmentation/transform history; cite records or mark unavailable.
  - [ ] Record limitations and evidence provenance; do not infer ancestry from dHash.
  - [ ] Submit a justified outcome through a G-compatible review process; do not edit the existing B-bound ledger.
- Reviewer outcome (complete only after review): `PENDING`; reviewer: `________`; date: `________`; evidence reference: `________`.
- Original-image ancestry: `UNKNOWN`; specimen identity: `UNKNOWN`; augmentation lineage: `UNKNOWN`.

## 05. T004D_HISTORICAL_PAIR: `groundnut-b-pair-9d1fd8bed423299932e1846dc5ac25989716c2df3aa42def3cc8bfbe3299f566`

- Candidate ID: `9d1fd8bed423299932e1846dc5ac25989716c2df3aa42def3cc8bfbe3299f566`.
- T004D pair ID: `groundnut-b-pair-9d1fd8bed423299932e1846dc5ac25989716c2df3aa42def3cc8bfbe3299f566`.
- Current decision ledger: `UNRESOLVED`.
- Historical submission status: 3 unverified equivalence assertions (reviewer field blank); 0 synthetic-test entries; 0 unresolved entries.
- Evidence state: Historical claims are unverified; current ledger remains unresolved.
- Precautionary grouping: `Full near-candidate graph component; precautionary only`.
- dHash Hamming distance: 5; cross-label flag: 0; cross-publisher-split flag: 0.
- Image A: [dr_1_710.jpg](../../../data/raw/groundnut_v3/Groundnut_Leaf_dataset/test/nutrition_deficiency_1/dr_1_710.jpg) — `groundnut-v3-315e0f89bc46495830747be94b29bd30ecbe7f119b1460487cbddda3980b0593`, nutrition_deficiency_1, publisher `test`, B/C/G partitions `test/test/test`, 256×256 JPEG, dHash `18d06928b8b8cecf`, SHA-256 `6eac8c93fb23dd6645f54af077c77f4038befe9f50ce25d3c98a7e6cb5cc471e`.
- Image B: [dr_1_1202.jpg](../../../data/raw/groundnut_v3/Groundnut_Leaf_dataset/test/nutrition_deficiency_1/dr_1_1202.jpg) — `groundnut-v3-098f00f1b3317b74b4d7fec2beedd25a674bd80d4dd09f5031ff02a664a92c3b`, nutrition_deficiency_1, publisher `test`, B/C/G partitions `train/test/test`, 256×256 JPEG, dHash `18d0792879b88ecf`, SHA-256 `99727a89c5c3264fb5f6c0abddcbfd32dacd62927742e67e924cd359f892ccf1`.
- Reviewer checklist:
  - [ ] Compare the linked original images; note specific visual evidence.
  - [ ] Check source/original-image lineage; cite records or mark unavailable.
  - [ ] Check plant/specimen/capture identity; cite records or mark unavailable.
  - [ ] Check augmentation/transform history; cite records or mark unavailable.
  - [ ] Record limitations and evidence provenance; do not infer ancestry from dHash.
  - [ ] Submit a justified outcome through a G-compatible review process; do not edit the existing B-bound ledger.
- Reviewer outcome (complete only after review): `PENDING`; reviewer: `________`; date: `________`; evidence reference: `________`.
- Original-image ancestry: `UNKNOWN`; specimen identity: `UNKNOWN`; augmentation lineage: `UNKNOWN`.

## 06. T004D_HISTORICAL_PAIR: `groundnut-b-pair-d36f6cae0379177d962517b7c56fce12df4438c9e8717e8c7c867a04c26c1cca`

- Candidate ID: `d36f6cae0379177d962517b7c56fce12df4438c9e8717e8c7c867a04c26c1cca`.
- T004D pair ID: `groundnut-b-pair-d36f6cae0379177d962517b7c56fce12df4438c9e8717e8c7c867a04c26c1cca`.
- Current decision ledger: `UNRESOLVED`.
- Historical submission status: 3 unverified equivalence assertions (reviewer field blank); 0 synthetic-test entries; 0 unresolved entries.
- Evidence state: Historical claims are unverified; current ledger remains unresolved.
- Precautionary grouping: `Full near-candidate graph component; precautionary only`.
- dHash Hamming distance: 5; cross-label flag: 0; cross-publisher-split flag: 0.
- Image A: [dr_4_3852.jpg](../../../data/raw/groundnut_v3/Groundnut_Leaf_dataset/test/rust_1/dr_4_3852.jpg) — `groundnut-v3-318dea7fed5c33fd13ac25cccf826c0134b13220aaa3afbe9d60a5b245b27443`, rust_1, publisher `test`, B/C/G partitions `test/test/test`, 256×256 JPEG, dHash `c2dabc56160e1b16`, SHA-256 `37c1f0869c2f46e2a554704cfb6eeea58802448a749b3dcf9477f5a9f94008b0`.
- Image B: [dr_4_2530.jpg](../../../data/raw/groundnut_v3/Groundnut_Leaf_dataset/test/rust_1/dr_4_2530.jpg) — `groundnut-v3-ddb958d88b755b6636aa5290d4c476c9e63a06bbcafc7ae4541b0f6e786d088b`, rust_1, publisher `test`, B/C/G partitions `train/test/test`, 256×256 JPEG, dHash `42ca9c56160e1e16`, SHA-256 `9ea03ceaec8f267ef931447de6825c133b5dc3b17bdbdcb6e70f6a34d7972802`.
- Reviewer checklist:
  - [ ] Compare the linked original images; note specific visual evidence.
  - [ ] Check source/original-image lineage; cite records or mark unavailable.
  - [ ] Check plant/specimen/capture identity; cite records or mark unavailable.
  - [ ] Check augmentation/transform history; cite records or mark unavailable.
  - [ ] Record limitations and evidence provenance; do not infer ancestry from dHash.
  - [ ] Submit a justified outcome through a G-compatible review process; do not edit the existing B-bound ledger.
- Reviewer outcome (complete only after review): `PENDING`; reviewer: `________`; date: `________`; evidence reference: `________`.
- Original-image ancestry: `UNKNOWN`; specimen identity: `UNKNOWN`; augmentation lineage: `UNKNOWN`.

## 07. T004D_HISTORICAL_PAIR: `groundnut-b-pair-fe1fa82e0f4719525bfa091259cc5c7cc53a4295bf60a8ecfe97fd3aabdd1a45`

- Candidate ID: `fe1fa82e0f4719525bfa091259cc5c7cc53a4295bf60a8ecfe97fd3aabdd1a45`.
- T004D pair ID: `groundnut-b-pair-fe1fa82e0f4719525bfa091259cc5c7cc53a4295bf60a8ecfe97fd3aabdd1a45`.
- Current decision ledger: `UNRESOLVED`.
- Historical submission status: 3 unverified equivalence assertions (reviewer field blank); 0 synthetic-test entries; 0 unresolved entries.
- Evidence state: Historical claims are unverified; current ledger remains unresolved.
- Precautionary grouping: `Full near-candidate graph component; precautionary only`.
- dHash Hamming distance: 5; cross-label flag: 0; cross-publisher-split flag: 0.
- Image A: [dr_2_1507.jpg](../../../data/raw/groundnut_v3/Groundnut_Leaf_dataset/test/late_leaf_spot_1/dr_2_1507.jpg) — `groundnut-v3-606067216c8a073b1d487e59ba624ea26e37f835e35d79a28a1f273ede49c067`, late_leaf_spot_1, publisher `test`, B/C/G partitions `train/test/test`, 256×256 JPEG, dHash `f05198c28a82102d`, SHA-256 `c1fe672d43e160fbe352dbfd9abb4b1d41d345dc9d6e145634e8a3e99d58b99b`.
- Image B: [dr_2_4442.jpg](../../../data/raw/groundnut_v3/Groundnut_Leaf_dataset/test/late_leaf_spot_1/dr_2_4442.jpg) — `groundnut-v3-6b1a90414374aed9917bb520af5c218fd39c2e75b8da77927caa823496847c10`, late_leaf_spot_1, publisher `test`, B/C/G partitions `test/test/test`, 256×256 JPEG, dHash `f05990c28b8a902d`, SHA-256 `fb2a51a8c4bcff2a7c796f4fdf52e453944ec0f29dbf13896f7e9acab850645c`.
- Reviewer checklist:
  - [ ] Compare the linked original images; note specific visual evidence.
  - [ ] Check source/original-image lineage; cite records or mark unavailable.
  - [ ] Check plant/specimen/capture identity; cite records or mark unavailable.
  - [ ] Check augmentation/transform history; cite records or mark unavailable.
  - [ ] Record limitations and evidence provenance; do not infer ancestry from dHash.
  - [ ] Submit a justified outcome through a G-compatible review process; do not edit the existing B-bound ledger.
- Reviewer outcome (complete only after review): `PENDING`; reviewer: `________`; date: `________`; evidence reference: `________`.
- Original-image ancestry: `UNKNOWN`; specimen identity: `UNKNOWN`; augmentation lineage: `UNKNOWN`.

## 08. T004D_HISTORICAL_PAIR: `groundnut-b-pair-de30562e1d9c21dc4ba80ab014a6f07d214e41b936d2063737b601414dff8b58`

- Candidate ID: `de30562e1d9c21dc4ba80ab014a6f07d214e41b936d2063737b601414dff8b58`.
- T004D pair ID: `groundnut-b-pair-de30562e1d9c21dc4ba80ab014a6f07d214e41b936d2063737b601414dff8b58`.
- Current decision ledger: `UNRESOLVED`.
- Historical submission status: 3 unverified equivalence assertions (reviewer field blank); 0 synthetic-test entries; 0 unresolved entries.
- Evidence state: Historical claims are unverified; current ledger remains unresolved.
- Precautionary grouping: `Full near-candidate graph component; precautionary only`.
- dHash Hamming distance: 5; cross-label flag: 0; cross-publisher-split flag: 0.
- Image A: [dr_2_6345.jpg](../../../data/raw/groundnut_v3/Groundnut_Leaf_dataset/test/early_leaf_spot_1/dr_2_6345.jpg) — `groundnut-v3-76f52cedef862a0dae4a8b8e92d99a73f6e8d5c2d67372fe2ba14f2ebb608c0c`, early_leaf_spot_1, publisher `test`, B/C/G partitions `train/train/train`, 256×256 JPEG, dHash `fdefd3dbd9dbcefd`, SHA-256 `a6ce0a9d30508b7e52d2d26b2e58ca337d216b834f08f27083e027a2ceb07324`.
- Image B: [dr_2_1347.jpg](../../../data/raw/groundnut_v3/Groundnut_Leaf_dataset/test/early_leaf_spot_1/dr_2_1347.jpg) — `groundnut-v3-4c9d41a665706cbb3a76674406f229941aadadf2a91a9f153dab472653d1eb3e`, early_leaf_spot_1, publisher `test`, B/C/G partitions `test/train/train`, 256×256 JPEG, dHash `bdefd3fbf9dbeef9`, SHA-256 `f4179e4d672f85879059750fd1a72bc393b98df0ca8ecd0f11b0aaddf86f0df0`.
- Reviewer checklist:
  - [ ] Compare the linked original images; note specific visual evidence.
  - [ ] Check source/original-image lineage; cite records or mark unavailable.
  - [ ] Check plant/specimen/capture identity; cite records or mark unavailable.
  - [ ] Check augmentation/transform history; cite records or mark unavailable.
  - [ ] Record limitations and evidence provenance; do not infer ancestry from dHash.
  - [ ] Submit a justified outcome through a G-compatible review process; do not edit the existing B-bound ledger.
- Reviewer outcome (complete only after review): `PENDING`; reviewer: `________`; date: `________`; evidence reference: `________`.
- Original-image ancestry: `UNKNOWN`; specimen identity: `UNKNOWN`; augmentation lineage: `UNKNOWN`.

## 09. T004D_HISTORICAL_PAIR: `groundnut-b-pair-3b61a8a072b7d580153324fd498e7137abff91cae5f2985b00d657833c879603`

- Candidate ID: `3b61a8a072b7d580153324fd498e7137abff91cae5f2985b00d657833c879603`.
- T004D pair ID: `groundnut-b-pair-3b61a8a072b7d580153324fd498e7137abff91cae5f2985b00d657833c879603`.
- Current decision ledger: `UNRESOLVED`.
- Historical submission status: 3 unverified equivalence assertions (reviewer field blank); 0 synthetic-test entries; 0 unresolved entries.
- Evidence state: Historical claims are unverified; current ledger remains unresolved.
- Precautionary grouping: `Full near-candidate graph component; precautionary only`.
- dHash Hamming distance: 5; cross-label flag: 0; cross-publisher-split flag: 0.
- Image A: [dr_3_4049.jpg](../../../data/raw/groundnut_v3/Groundnut_Leaf_dataset/test/nutrition_deficiency_1/dr_3_4049.jpg) — `groundnut-v3-7d0f6e4473dfcab680ce2cdae8cea5d296d31dec9d3f248b9633d98769118afe`, nutrition_deficiency_1, publisher `test`, B/C/G partitions `train/train/train`, 256×256 JPEG, dHash `329b07071b7e7569`, SHA-256 `87b581881953de6cd29fad520a0c0c5c6a716a17e958ef648f0eb9409636bfee`.
- Image B: [dr_3_6554.jpg](../../../data/raw/groundnut_v3/Groundnut_Leaf_dataset/test/nutrition_deficiency_1/dr_3_6554.jpg) — `groundnut-v3-7d5aaa4fd3136c971cce6e5858a55ff69ae0e34a7ebcc7a349a48eac8a58dbf6`, nutrition_deficiency_1, publisher `test`, B/C/G partitions `test/train/train`, 256×256 JPEG, dHash `339f06071f7e75e9`, SHA-256 `b2ae8768362671f3bd67feeee6da16585dcedb0aa0230cc32851900c044ad878`.
- Reviewer checklist:
  - [ ] Compare the linked original images; note specific visual evidence.
  - [ ] Check source/original-image lineage; cite records or mark unavailable.
  - [ ] Check plant/specimen/capture identity; cite records or mark unavailable.
  - [ ] Check augmentation/transform history; cite records or mark unavailable.
  - [ ] Record limitations and evidence provenance; do not infer ancestry from dHash.
  - [ ] Submit a justified outcome through a G-compatible review process; do not edit the existing B-bound ledger.
- Reviewer outcome (complete only after review): `PENDING`; reviewer: `________`; date: `________`; evidence reference: `________`.
- Original-image ancestry: `UNKNOWN`; specimen identity: `UNKNOWN`; augmentation lineage: `UNKNOWN`.

## 10. T004D_HISTORICAL_PAIR: `groundnut-b-pair-2c3554b565dd58bfb0e77c298c2054132ab5923423fc2ae1c86e48c176ec1278`

- Candidate ID: `2c3554b565dd58bfb0e77c298c2054132ab5923423fc2ae1c86e48c176ec1278`.
- T004D pair ID: `groundnut-b-pair-2c3554b565dd58bfb0e77c298c2054132ab5923423fc2ae1c86e48c176ec1278`.
- Current decision ledger: `UNRESOLVED`.
- Historical submission status: 3 unverified equivalence assertions (reviewer field blank); 0 synthetic-test entries; 0 unresolved entries.
- Evidence state: Historical claims are unverified; current ledger remains unresolved.
- Precautionary grouping: `Full near-candidate graph component; precautionary only`.
- dHash Hamming distance: 5; cross-label flag: 0; cross-publisher-split flag: 0.
- Image A: [dr_3_7337.jpg](../../../data/raw/groundnut_v3/Groundnut_Leaf_dataset/test/late_leaf_spot_1/dr_3_7337.jpg) — `groundnut-v3-90cfe1ddc1efa00e0bfee04568279722fbfdadbab91f8cdcd30041170180447e`, late_leaf_spot_1, publisher `test`, B/C/G partitions `train/train/train`, 256×256 JPEG, dHash `962e773b0f078ddc`, SHA-256 `db6b08475d470a4514d34f4cfb9ff23d73c6f67ac26cfc2df2fd99ee7b0721ce`.
- Image B: [dr_3_4596.jpg](../../../data/raw/groundnut_v3/Groundnut_Leaf_dataset/test/late_leaf_spot_1/dr_3_4596.jpg) — `groundnut-v3-57385b3f9fb730ec0b4ecf7f24371f3f9063480ecd78754c6b29138f75503c6d`, late_leaf_spot_1, publisher `test`, B/C/G partitions `test/train/train`, 256×256 JPEG, dHash `869e773b0f078dfc`, SHA-256 `edcaa6c8bb3f979d2c191e30e11baf0e277f198ef46b9abb2a0be62154bde24b`.
- Reviewer checklist:
  - [ ] Compare the linked original images; note specific visual evidence.
  - [ ] Check source/original-image lineage; cite records or mark unavailable.
  - [ ] Check plant/specimen/capture identity; cite records or mark unavailable.
  - [ ] Check augmentation/transform history; cite records or mark unavailable.
  - [ ] Record limitations and evidence provenance; do not infer ancestry from dHash.
  - [ ] Submit a justified outcome through a G-compatible review process; do not edit the existing B-bound ledger.
- Reviewer outcome (complete only after review): `PENDING`; reviewer: `________`; date: `________`; evidence reference: `________`.
- Original-image ancestry: `UNKNOWN`; specimen identity: `UNKNOWN`; augmentation lineage: `UNKNOWN`.

## 11. T004D_HISTORICAL_PAIR: `groundnut-b-pair-c0ff780c41eccbcf55e025ada526c47396cefb7eb7f1bd7d6f0c451228292439`

- Candidate ID: `c0ff780c41eccbcf55e025ada526c47396cefb7eb7f1bd7d6f0c451228292439`.
- T004D pair ID: `groundnut-b-pair-c0ff780c41eccbcf55e025ada526c47396cefb7eb7f1bd7d6f0c451228292439`.
- Current decision ledger: `UNRESOLVED`.
- Historical submission status: 3 unverified equivalence assertions (reviewer field blank); 0 synthetic-test entries; 0 unresolved entries.
- Evidence state: Historical claims are unverified; current ledger remains unresolved.
- Precautionary grouping: `Full near-candidate graph component; precautionary only`.
- dHash Hamming distance: 5; cross-label flag: 0; cross-publisher-split flag: 0.
- Image A: [dr_3_9052.jpg](../../../data/raw/groundnut_v3/Groundnut_Leaf_dataset/test/healthy_leaf_1/dr_3_9052.jpg) — `groundnut-v3-a70a310ac51170ada7f72a179335e939bf2ca50d0f6de4c0236354d59034d44d`, healthy_leaf_1, publisher `test`, B/C/G partitions `train/train/train`, 256×256 JPEG, dHash `1a34184c259381e1`, SHA-256 `4b9eac37eb0e5177da30e6272d7756b29c042ee7ca1bf3427bf377461c167ab8`.
- Image B: [dr_3_3553.jpg](../../../data/raw/groundnut_v3/Groundnut_Leaf_dataset/test/healthy_leaf_1/dr_3_3553.jpg) — `groundnut-v3-3886d91c25646be7a6480478fbcfc075d92582b3e5a05c6f889e347d9bf24e8f`, healthy_leaf_1, publisher `test`, B/C/G partitions `test/train/train`, 256×256 JPEG, dHash `1a34180c2793c1f3`, SHA-256 `5c66d046e25f9f103acd45bb4ccc426a1202eb8fb6a49456f25485d22d7f0019`.
- Reviewer checklist:
  - [ ] Compare the linked original images; note specific visual evidence.
  - [ ] Check source/original-image lineage; cite records or mark unavailable.
  - [ ] Check plant/specimen/capture identity; cite records or mark unavailable.
  - [ ] Check augmentation/transform history; cite records or mark unavailable.
  - [ ] Record limitations and evidence provenance; do not infer ancestry from dHash.
  - [ ] Submit a justified outcome through a G-compatible review process; do not edit the existing B-bound ledger.
- Reviewer outcome (complete only after review): `PENDING`; reviewer: `________`; date: `________`; evidence reference: `________`.
- Original-image ancestry: `UNKNOWN`; specimen identity: `UNKNOWN`; augmentation lineage: `UNKNOWN`.

## 12. T004D_HISTORICAL_PAIR: `groundnut-b-pair-6c25a9ebd20882ddb6e3fdf64843ca3e21ad8029e8108343cf1f86d225d5216a`

- Candidate ID: `6c25a9ebd20882ddb6e3fdf64843ca3e21ad8029e8108343cf1f86d225d5216a`.
- T004D pair ID: `groundnut-b-pair-6c25a9ebd20882ddb6e3fdf64843ca3e21ad8029e8108343cf1f86d225d5216a`.
- Current decision ledger: `UNRESOLVED`.
- Historical submission status: 3 unverified equivalence assertions (reviewer field blank); 0 synthetic-test entries; 0 unresolved entries.
- Evidence state: Historical claims are unverified; current ledger remains unresolved.
- Precautionary grouping: `Full near-candidate graph component; precautionary only`.
- dHash Hamming distance: 5; cross-label flag: 0; cross-publisher-split flag: 0.
- Image A: [dr_0_3073.jpg](../../../data/raw/groundnut_v3/Groundnut_Leaf_dataset/test/early_leaf_spot_1/dr_0_3073.jpg) — `groundnut-v3-d055a7e6df6f1eb35b3237a9ed752d74c4e05d878028f65bcf777a862ea2a8be`, early_leaf_spot_1, publisher `test`, B/C/G partitions `train/train/val`, 256×256 JPEG, dHash `23060743069c3923`, SHA-256 `79816167505839a066f961710d51dbd8c38a73296b3a9665c4d684d51735605c`.
- Image B: [dr_0_2586.jpg](../../../data/raw/groundnut_v3/Groundnut_Leaf_dataset/test/early_leaf_spot_1/dr_0_2586.jpg) — `groundnut-v3-4685c7510f50234c5c87a5f134764838055d033665b21fc68ea3e25305a74881`, early_leaf_spot_1, publisher `test`, B/C/G partitions `val/train/val`, 256×256 JPEG, dHash `2107074b079c3823`, SHA-256 `ca259c24423edffe76624a30fa68a7a48c59a7bd605b110a6afddbfe3d8d0703`.
- Reviewer checklist:
  - [ ] Compare the linked original images; note specific visual evidence.
  - [ ] Check source/original-image lineage; cite records or mark unavailable.
  - [ ] Check plant/specimen/capture identity; cite records or mark unavailable.
  - [ ] Check augmentation/transform history; cite records or mark unavailable.
  - [ ] Record limitations and evidence provenance; do not infer ancestry from dHash.
  - [ ] Submit a justified outcome through a G-compatible review process; do not edit the existing B-bound ledger.
- Reviewer outcome (complete only after review): `PENDING`; reviewer: `________`; date: `________`; evidence reference: `________`.
- Original-image ancestry: `UNKNOWN`; specimen identity: `UNKNOWN`; augmentation lineage: `UNKNOWN`.

## 13. SCENARIO_C_RESIDUAL_CANDIDATE: `11a9803b4e23ee542222ad5542b5ee1a27597b2abeae0984b381af150ed711e9`

- Candidate ID: `11a9803b4e23ee542222ad5542b5ee1a27597b2abeae0984b381af150ed711e9`.
- T004D pair ID: `none`.
- Current decision ledger: `NO_T004D_PAIR_DECISION`.
- Historical submission status: No preserved T004D pair submission for this candidate.
- Evidence state: Algorithmic screening only; no T004D pair decision.
- Precautionary grouping: `Full near-candidate graph component; precautionary only`.
- dHash Hamming distance: 3; cross-label flag: 0; cross-publisher-split flag: 0.
- Image A: [dr_2_135.jpg](../../../data/raw/groundnut_v3/Groundnut_Leaf_dataset/test/early_leaf_spot_1/dr_2_135.jpg) — `groundnut-v3-d0e3d1d4683f2360152d43afe0525529bad921d90b3946f69c7ff3cbc2363131`, early_leaf_spot_1, publisher `test`, B/C/G partitions `test/test/train`, 256×256 JPEG, dHash `bdffd3fbf9dbcefb`, SHA-256 `b2ba7493f46c0e1b3ebe3910ed874b2b4d4f62d85f9ee9bbf522d6a6b8b27463`.
- Image B: [dr_2_1347.jpg](../../../data/raw/groundnut_v3/Groundnut_Leaf_dataset/test/early_leaf_spot_1/dr_2_1347.jpg) — `groundnut-v3-4c9d41a665706cbb3a76674406f229941aadadf2a91a9f153dab472653d1eb3e`, early_leaf_spot_1, publisher `test`, B/C/G partitions `test/train/train`, 256×256 JPEG, dHash `bdefd3fbf9dbeef9`, SHA-256 `f4179e4d672f85879059750fd1a72bc393b98df0ca8ecd0f11b0aaddf86f0df0`.
- Reviewer checklist:
  - [ ] Compare the linked original images; note specific visual evidence.
  - [ ] Check source/original-image lineage; cite records or mark unavailable.
  - [ ] Check plant/specimen/capture identity; cite records or mark unavailable.
  - [ ] Check augmentation/transform history; cite records or mark unavailable.
  - [ ] Record limitations and evidence provenance; do not infer ancestry from dHash.
  - [ ] Submit a justified outcome through a G-compatible review process; do not edit the existing B-bound ledger.
- Reviewer outcome (complete only after review): `PENDING`; reviewer: `________`; date: `________`; evidence reference: `________`.
- Original-image ancestry: `UNKNOWN`; specimen identity: `UNKNOWN`; augmentation lineage: `UNKNOWN`.

## 14. SCENARIO_C_RESIDUAL_CANDIDATE: `16b4dee2fe22b6b8819c620d3155b0d0a56d51bc7d070227238aa66a725dd429`

- Candidate ID: `16b4dee2fe22b6b8819c620d3155b0d0a56d51bc7d070227238aa66a725dd429`.
- T004D pair ID: `none`.
- Current decision ledger: `NO_T004D_PAIR_DECISION`.
- Historical submission status: No preserved T004D pair submission for this candidate.
- Evidence state: Algorithmic screening only; no T004D pair decision.
- Precautionary grouping: `Full near-candidate graph component; precautionary only`.
- dHash Hamming distance: 3; cross-label flag: 0; cross-publisher-split flag: 0.
- Image A: [dr_2_100.jpg](../../../data/raw/groundnut_v3/Groundnut_Leaf_dataset/test/early_leaf_spot_1/dr_2_100.jpg) — `groundnut-v3-bfa6e748eb61d745729ae7aa9fce0ed6f1a3fc08b60cac5e2e49f59b920181ab`, early_leaf_spot_1, publisher `test`, B/C/G partitions `test/test/train`, 256×256 JPEG, dHash `bdffd3fbf9d3eefb`, SHA-256 `9ec5ef11623e94b607c0bb43add6961648cc2532595a6a414fa363ccc6abe950`.
- Image B: [dr_2_1347.jpg](../../../data/raw/groundnut_v3/Groundnut_Leaf_dataset/test/early_leaf_spot_1/dr_2_1347.jpg) — `groundnut-v3-4c9d41a665706cbb3a76674406f229941aadadf2a91a9f153dab472653d1eb3e`, early_leaf_spot_1, publisher `test`, B/C/G partitions `test/train/train`, 256×256 JPEG, dHash `bdefd3fbf9dbeef9`, SHA-256 `f4179e4d672f85879059750fd1a72bc393b98df0ca8ecd0f11b0aaddf86f0df0`.
- Reviewer checklist:
  - [ ] Compare the linked original images; note specific visual evidence.
  - [ ] Check source/original-image lineage; cite records or mark unavailable.
  - [ ] Check plant/specimen/capture identity; cite records or mark unavailable.
  - [ ] Check augmentation/transform history; cite records or mark unavailable.
  - [ ] Record limitations and evidence provenance; do not infer ancestry from dHash.
  - [ ] Submit a justified outcome through a G-compatible review process; do not edit the existing B-bound ledger.
- Reviewer outcome (complete only after review): `PENDING`; reviewer: `________`; date: `________`; evidence reference: `________`.
- Original-image ancestry: `UNKNOWN`; specimen identity: `UNKNOWN`; augmentation lineage: `UNKNOWN`.

## 15. SCENARIO_C_RESIDUAL_CANDIDATE: `2c26ef2277934171a829c0e5133d46447b0c34da90c93ad1240a3f2ff67c4482`

- Candidate ID: `2c26ef2277934171a829c0e5133d46447b0c34da90c93ad1240a3f2ff67c4482`.
- T004D pair ID: `none`.
- Current decision ledger: `NO_T004D_PAIR_DECISION`.
- Historical submission status: No preserved T004D pair submission for this candidate.
- Evidence state: Algorithmic screening only; no T004D pair decision.
- Precautionary grouping: `Full near-candidate graph component; precautionary only`.
- dHash Hamming distance: 5; cross-label flag: 0; cross-publisher-split flag: 0.
- Image A: [dr_3_3553.jpg](../../../data/raw/groundnut_v3/Groundnut_Leaf_dataset/test/healthy_leaf_1/dr_3_3553.jpg) — `groundnut-v3-3886d91c25646be7a6480478fbcfc075d92582b3e5a05c6f889e347d9bf24e8f`, healthy_leaf_1, publisher `test`, B/C/G partitions `test/train/train`, 256×256 JPEG, dHash `1a34180c2793c1f3`, SHA-256 `5c66d046e25f9f103acd45bb4ccc426a1202eb8fb6a49456f25485d22d7f0019`.
- Image B: [dr_3_9022.jpg](../../../data/raw/groundnut_v3/Groundnut_Leaf_dataset/test/healthy_leaf_1/dr_3_9022.jpg) — `groundnut-v3-0816e1882071b2df957f30e62ea780927fe2d2453df2c7c2a1d335e42a10f23a`, healthy_leaf_1, publisher `test`, B/C/G partitions `test/test/train`, 256×256 JPEG, dHash `1a34180c269783e3`, SHA-256 `f43267eabec5083cebd79fda3e4cad7d851bacd7c49a4cb263fcaee8a90b2575`.
- Reviewer checklist:
  - [ ] Compare the linked original images; note specific visual evidence.
  - [ ] Check source/original-image lineage; cite records or mark unavailable.
  - [ ] Check plant/specimen/capture identity; cite records or mark unavailable.
  - [ ] Check augmentation/transform history; cite records or mark unavailable.
  - [ ] Record limitations and evidence provenance; do not infer ancestry from dHash.
  - [ ] Submit a justified outcome through a G-compatible review process; do not edit the existing B-bound ledger.
- Reviewer outcome (complete only after review): `PENDING`; reviewer: `________`; date: `________`; evidence reference: `________`.
- Original-image ancestry: `UNKNOWN`; specimen identity: `UNKNOWN`; augmentation lineage: `UNKNOWN`.

## 16. SCENARIO_C_RESIDUAL_CANDIDATE: `42f1760b160cc795422b32fd7879235fce150d7ced86d4b2754d31e2863e24dd`

- Candidate ID: `42f1760b160cc795422b32fd7879235fce150d7ced86d4b2754d31e2863e24dd`.
- T004D pair ID: `none`.
- Current decision ledger: `NO_T004D_PAIR_DECISION`.
- Historical submission status: No preserved T004D pair submission for this candidate.
- Evidence state: Algorithmic screening only; no T004D pair decision.
- Precautionary grouping: `Full near-candidate graph component; precautionary only`.
- dHash Hamming distance: 3; cross-label flag: 0; cross-publisher-split flag: 0.
- Image A: [dr_2_5107.jpg](../../../data/raw/groundnut_v3/Groundnut_Leaf_dataset/test/early_rust_1/dr_2_5107.jpg) — `groundnut-v3-1d48a812ba3a41b1880c8c9b212045559ea413297088af469a1dba5ac6f93871`, early_rust_1, publisher `test`, B/C/G partitions `val/test/test`, 256×256 JPEG, dHash `660e140b1e3d377e`, SHA-256 `1f3c202efbd3433d1a1e4bdd643348e00dffd1250f337e57dc0440b425c51ce0`.
- Image B: [dr_2_6593.jpg](../../../data/raw/groundnut_v3/Groundnut_Leaf_dataset/test/early_rust_1/dr_2_6593.jpg) — `groundnut-v3-054663aacc927e9bf41c627b3d1ba2e1452a9950e114704e075280455e76b429`, early_rust_1, publisher `test`, B/C/G partitions `val/val/test`, 256×256 JPEG, dHash `6606340b1e3d777e`, SHA-256 `b17434e8f22ad4c5830a92d31a255fa4fcbd24b14692aec4963852a5f811ec82`.
- Reviewer checklist:
  - [ ] Compare the linked original images; note specific visual evidence.
  - [ ] Check source/original-image lineage; cite records or mark unavailable.
  - [ ] Check plant/specimen/capture identity; cite records or mark unavailable.
  - [ ] Check augmentation/transform history; cite records or mark unavailable.
  - [ ] Record limitations and evidence provenance; do not infer ancestry from dHash.
  - [ ] Submit a justified outcome through a G-compatible review process; do not edit the existing B-bound ledger.
- Reviewer outcome (complete only after review): `PENDING`; reviewer: `________`; date: `________`; evidence reference: `________`.
- Original-image ancestry: `UNKNOWN`; specimen identity: `UNKNOWN`; augmentation lineage: `UNKNOWN`.

## 17. SCENARIO_C_RESIDUAL_CANDIDATE: `5a2dcb05074f8c82197e916b8ba6734989f077ccba558d5cca701e409fed2fd0`

- Candidate ID: `5a2dcb05074f8c82197e916b8ba6734989f077ccba558d5cca701e409fed2fd0`.
- T004D pair ID: `none`.
- Current decision ledger: `NO_T004D_PAIR_DECISION`.
- Historical submission status: No preserved T004D pair submission for this candidate.
- Evidence state: Algorithmic screening only; no T004D pair decision.
- Precautionary grouping: `Full near-candidate graph component; precautionary only`.
- dHash Hamming distance: 4; cross-label flag: 0; cross-publisher-split flag: 0.
- Image A: [dr_1_1202.jpg](../../../data/raw/groundnut_v3/Groundnut_Leaf_dataset/test/nutrition_deficiency_1/dr_1_1202.jpg) — `groundnut-v3-098f00f1b3317b74b4d7fec2beedd25a674bd80d4dd09f5031ff02a664a92c3b`, nutrition_deficiency_1, publisher `test`, B/C/G partitions `train/test/test`, 256×256 JPEG, dHash `18d0792879b88ecf`, SHA-256 `99727a89c5c3264fb5f6c0abddcbfd32dacd62927742e67e924cd359f892ccf1`.
- Image B: [dr_1_2731.jpg](../../../data/raw/groundnut_v3/Groundnut_Leaf_dataset/test/nutrition_deficiency_1/dr_1_2731.jpg) — `groundnut-v3-1da138c919ecb5d6a104a165a15e2f044cdd3f5fa7b44810e2708d24f24ce4ec`, nutrition_deficiency_1, publisher `test`, B/C/G partitions `train/train/test`, 256×256 JPEG, dHash `1890792879bccecd`, SHA-256 `c891abe9e212a5149b85618add5218f4e87ff94bd512b4ba8a92e2b5b264c1e9`.
- Reviewer checklist:
  - [ ] Compare the linked original images; note specific visual evidence.
  - [ ] Check source/original-image lineage; cite records or mark unavailable.
  - [ ] Check plant/specimen/capture identity; cite records or mark unavailable.
  - [ ] Check augmentation/transform history; cite records or mark unavailable.
  - [ ] Record limitations and evidence provenance; do not infer ancestry from dHash.
  - [ ] Submit a justified outcome through a G-compatible review process; do not edit the existing B-bound ledger.
- Reviewer outcome (complete only after review): `PENDING`; reviewer: `________`; date: `________`; evidence reference: `________`.
- Original-image ancestry: `UNKNOWN`; specimen identity: `UNKNOWN`; augmentation lineage: `UNKNOWN`.

## 18. SCENARIO_C_RESIDUAL_CANDIDATE: `5b80470906aca2faeecb10e21b43453c824b8ee36483a011d683bc80d4c57750`

- Candidate ID: `5b80470906aca2faeecb10e21b43453c824b8ee36483a011d683bc80d4c57750`.
- T004D pair ID: `none`.
- Current decision ledger: `NO_T004D_PAIR_DECISION`.
- Historical submission status: No preserved T004D pair submission for this candidate.
- Evidence state: Algorithmic screening only; no T004D pair decision.
- Precautionary grouping: `Full near-candidate graph component; precautionary only`.
- dHash Hamming distance: 5; cross-label flag: 0; cross-publisher-split flag: 0.
- Image A: [dr_2_9304.jpg](../../../data/raw/groundnut_v3/Groundnut_Leaf_dataset/test/early_leaf_spot_1/dr_2_9304.jpg) — `groundnut-v3-9b1742a6f21a59601670f0fb0981d4a484752829df2e91d99294deb882a14212`, early_leaf_spot_1, publisher `test`, B/C/G partitions `test/test/train`, 256×256 JPEG, dHash `b9efd7dbd9dbeefb`, SHA-256 `bb3989cd59d9e9446bd6f244771cdfdec05c6269e1c1e0cd77623b44cd9eaba0`.
- Image B: [dr_2_1347.jpg](../../../data/raw/groundnut_v3/Groundnut_Leaf_dataset/test/early_leaf_spot_1/dr_2_1347.jpg) — `groundnut-v3-4c9d41a665706cbb3a76674406f229941aadadf2a91a9f153dab472653d1eb3e`, early_leaf_spot_1, publisher `test`, B/C/G partitions `test/train/train`, 256×256 JPEG, dHash `bdefd3fbf9dbeef9`, SHA-256 `f4179e4d672f85879059750fd1a72bc393b98df0ca8ecd0f11b0aaddf86f0df0`.
- Reviewer checklist:
  - [ ] Compare the linked original images; note specific visual evidence.
  - [ ] Check source/original-image lineage; cite records or mark unavailable.
  - [ ] Check plant/specimen/capture identity; cite records or mark unavailable.
  - [ ] Check augmentation/transform history; cite records or mark unavailable.
  - [ ] Record limitations and evidence provenance; do not infer ancestry from dHash.
  - [ ] Submit a justified outcome through a G-compatible review process; do not edit the existing B-bound ledger.
- Reviewer outcome (complete only after review): `PENDING`; reviewer: `________`; date: `________`; evidence reference: `________`.
- Original-image ancestry: `UNKNOWN`; specimen identity: `UNKNOWN`; augmentation lineage: `UNKNOWN`.

## 19. SCENARIO_C_RESIDUAL_CANDIDATE: `7c4f06e2c551643da5134e10e585fdc6dc3d9e55e46a27b120983afea8117b85`

- Candidate ID: `7c4f06e2c551643da5134e10e585fdc6dc3d9e55e46a27b120983afea8117b85`.
- T004D pair ID: `none`.
- Current decision ledger: `NO_T004D_PAIR_DECISION`.
- Historical submission status: No preserved T004D pair submission for this candidate.
- Evidence state: Algorithmic screening only; no T004D pair decision.
- Precautionary grouping: `Full near-candidate graph component; precautionary only`.
- dHash Hamming distance: 2; cross-label flag: 0; cross-publisher-split flag: 0.
- Image A: [dr_0_918.jpg](../../../data/raw/groundnut_v3/Groundnut_Leaf_dataset/test/nutrition_deficiency_1/dr_0_918.jpg) — `groundnut-v3-3427815195912e486be53946cbe1e3cb749e521e5fe246195268ebc43b04ce38`, nutrition_deficiency_1, publisher `test`, B/C/G partitions `val/val/train`, 256×256 JPEG, dHash `9856a6861e3d78cc`, SHA-256 `38ad5f2fb640d8fd6d99001c1590bcb52eff96f773afed0054d29b91941206f1`.
- Image B: [dr_0_3312.jpg](../../../data/raw/groundnut_v3/Groundnut_Leaf_dataset/test/nutrition_deficiency_1/dr_0_3312.jpg) — `groundnut-v3-1c0982fd9abb2c88546870bba2089e149bf95dcb412e7a0a32d596ee511b2dbd`, nutrition_deficiency_1, publisher `test`, B/C/G partitions `val/train/train`, 256×256 JPEG, dHash `9856268e1e3d78cc`, SHA-256 `7714f0d5ff9f175bb8e6fe54c4cc83cba93b3abde999a9640ef41aa36eb3b4af`.
- Reviewer checklist:
  - [ ] Compare the linked original images; note specific visual evidence.
  - [ ] Check source/original-image lineage; cite records or mark unavailable.
  - [ ] Check plant/specimen/capture identity; cite records or mark unavailable.
  - [ ] Check augmentation/transform history; cite records or mark unavailable.
  - [ ] Record limitations and evidence provenance; do not infer ancestry from dHash.
  - [ ] Submit a justified outcome through a G-compatible review process; do not edit the existing B-bound ledger.
- Reviewer outcome (complete only after review): `PENDING`; reviewer: `________`; date: `________`; evidence reference: `________`.
- Original-image ancestry: `UNKNOWN`; specimen identity: `UNKNOWN`; augmentation lineage: `UNKNOWN`.

## 20. SCENARIO_C_RESIDUAL_CANDIDATE: `8ef748ee75169c459510e5d2c85a03fe1fabcda8f30dbf27e4b56df1c1241ce9`

- Candidate ID: `8ef748ee75169c459510e5d2c85a03fe1fabcda8f30dbf27e4b56df1c1241ce9`.
- T004D pair ID: `none`.
- Current decision ledger: `NO_T004D_PAIR_DECISION`.
- Historical submission status: No preserved T004D pair submission for this candidate.
- Evidence state: Algorithmic screening only; no T004D pair decision.
- Precautionary grouping: `Full near-candidate graph component; precautionary only`.
- dHash Hamming distance: 5; cross-label flag: 0; cross-publisher-split flag: 0.
- Image A: [dr_2_6364.jpg](../../../data/raw/groundnut_v3/Groundnut_Leaf_dataset/test/early_leaf_spot_1/dr_2_6364.jpg) — `groundnut-v3-5052d71fada0c9e577b0e9b97e3bc1c44a011fadee54c5588cb7e64dbe41c37a`, early_leaf_spot_1, publisher `test`, B/C/G partitions `test/test/train`, 256×256 JPEG, dHash `bdffd3dbd9d3eefb`, SHA-256 `827145bed3b96323f5ab271b903c0497f82e1c25fb4cfb1c0f4b2e05a4bef528`.
- Image B: [dr_2_1347.jpg](../../../data/raw/groundnut_v3/Groundnut_Leaf_dataset/test/early_leaf_spot_1/dr_2_1347.jpg) — `groundnut-v3-4c9d41a665706cbb3a76674406f229941aadadf2a91a9f153dab472653d1eb3e`, early_leaf_spot_1, publisher `test`, B/C/G partitions `test/train/train`, 256×256 JPEG, dHash `bdefd3fbf9dbeef9`, SHA-256 `f4179e4d672f85879059750fd1a72bc393b98df0ca8ecd0f11b0aaddf86f0df0`.
- Reviewer checklist:
  - [ ] Compare the linked original images; note specific visual evidence.
  - [ ] Check source/original-image lineage; cite records or mark unavailable.
  - [ ] Check plant/specimen/capture identity; cite records or mark unavailable.
  - [ ] Check augmentation/transform history; cite records or mark unavailable.
  - [ ] Record limitations and evidence provenance; do not infer ancestry from dHash.
  - [ ] Submit a justified outcome through a G-compatible review process; do not edit the existing B-bound ledger.
- Reviewer outcome (complete only after review): `PENDING`; reviewer: `________`; date: `________`; evidence reference: `________`.
- Original-image ancestry: `UNKNOWN`; specimen identity: `UNKNOWN`; augmentation lineage: `UNKNOWN`.

## 21. SCENARIO_C_RESIDUAL_CANDIDATE: `999176b9a2d81d90de12e21650f8130b552ddaf2610ab6c10f722612d8d64e7c`

- Candidate ID: `999176b9a2d81d90de12e21650f8130b552ddaf2610ab6c10f722612d8d64e7c`.
- T004D pair ID: `none`.
- Current decision ledger: `NO_T004D_PAIR_DECISION`.
- Historical submission status: No preserved T004D pair submission for this candidate.
- Evidence state: Algorithmic screening only; no T004D pair decision.
- Precautionary grouping: `Full near-candidate graph component; precautionary only`.
- dHash Hamming distance: 4; cross-label flag: 0; cross-publisher-split flag: 0.
- Image A: [dr_3_3553.jpg](../../../data/raw/groundnut_v3/Groundnut_Leaf_dataset/test/healthy_leaf_1/dr_3_3553.jpg) — `groundnut-v3-3886d91c25646be7a6480478fbcfc075d92582b3e5a05c6f889e347d9bf24e8f`, healthy_leaf_1, publisher `test`, B/C/G partitions `test/train/train`, 256×256 JPEG, dHash `1a34180c2793c1f3`, SHA-256 `5c66d046e25f9f103acd45bb4ccc426a1202eb8fb6a49456f25485d22d7f0019`.
- Image B: [dr_3_9168.jpg](../../../data/raw/groundnut_v3/Groundnut_Leaf_dataset/test/healthy_leaf_1/dr_3_9168.jpg) — `groundnut-v3-f96df54fe796f0bc35eb043db749f99815f8f499002f0412cb0484e712a12beb`, healthy_leaf_1, publisher `test`, B/C/G partitions `test/test/train`, 256×256 JPEG, dHash `1a14180c2697c3f3`, SHA-256 `7a87a28aad8d55551a985b3e321614481dc37c15190209ffb38335173a0a231d`.
- Reviewer checklist:
  - [ ] Compare the linked original images; note specific visual evidence.
  - [ ] Check source/original-image lineage; cite records or mark unavailable.
  - [ ] Check plant/specimen/capture identity; cite records or mark unavailable.
  - [ ] Check augmentation/transform history; cite records or mark unavailable.
  - [ ] Record limitations and evidence provenance; do not infer ancestry from dHash.
  - [ ] Submit a justified outcome through a G-compatible review process; do not edit the existing B-bound ledger.
- Reviewer outcome (complete only after review): `PENDING`; reviewer: `________`; date: `________`; evidence reference: `________`.
- Original-image ancestry: `UNKNOWN`; specimen identity: `UNKNOWN`; augmentation lineage: `UNKNOWN`.

## 22. SCENARIO_C_RESIDUAL_CANDIDATE: `a0313697962e72c6de6968454651024cdfa1ee5247b051ed517dcf89e443e357`

- Candidate ID: `a0313697962e72c6de6968454651024cdfa1ee5247b051ed517dcf89e443e357`.
- T004D pair ID: `none`.
- Current decision ledger: `NO_T004D_PAIR_DECISION`.
- Historical submission status: No preserved T004D pair submission for this candidate.
- Evidence state: Algorithmic screening only; no T004D pair decision.
- Precautionary grouping: `Full near-candidate graph component; precautionary only`.
- dHash Hamming distance: 5; cross-label flag: 0; cross-publisher-split flag: 0.
- Image A: [dr_2_2584.jpg](../../../data/raw/groundnut_v3/Groundnut_Leaf_dataset/test/early_leaf_spot_1/dr_2_2584.jpg) — `groundnut-v3-1e871f506ca4ca366e4f460908ceea6955b65c72c29807d99b38736d81141789`, early_leaf_spot_1, publisher `test`, B/C/G partitions `test/test/val`, 256×256 JPEG, dHash `ded7e188f9d9c7fe`, SHA-256 `0f52c1b2fca8e35137ba71111b2aba77a5b7ea97f3970f72b016ce9f4f5f72c0`.
- Image B: [dr_2_1942.jpg](../../../data/raw/groundnut_v3/Groundnut_Leaf_dataset/test/early_leaf_spot_1/dr_2_1942.jpg) — `groundnut-v3-77bbec7e271d223181d3bfca69a9be4b63bc667377f05cb4589f5724d96cb434`, early_leaf_spot_1, publisher `test`, B/C/G partitions `test/val/val`, 256×256 JPEG, dHash `de87f180b9d9c7fe`, SHA-256 `39ba6c281e964a2de6c358414282651b15ac91373c47034624bc1dc2155e7b70`.
- Reviewer checklist:
  - [ ] Compare the linked original images; note specific visual evidence.
  - [ ] Check source/original-image lineage; cite records or mark unavailable.
  - [ ] Check plant/specimen/capture identity; cite records or mark unavailable.
  - [ ] Check augmentation/transform history; cite records or mark unavailable.
  - [ ] Record limitations and evidence provenance; do not infer ancestry from dHash.
  - [ ] Submit a justified outcome through a G-compatible review process; do not edit the existing B-bound ledger.
- Reviewer outcome (complete only after review): `PENDING`; reviewer: `________`; date: `________`; evidence reference: `________`.
- Original-image ancestry: `UNKNOWN`; specimen identity: `UNKNOWN`; augmentation lineage: `UNKNOWN`.

## 23. SCENARIO_C_RESIDUAL_CANDIDATE: `a893be1e3dc0b09c73cabe4790194b53af06d0983417bf9eaef1f7746e5c4564`

- Candidate ID: `a893be1e3dc0b09c73cabe4790194b53af06d0983417bf9eaef1f7746e5c4564`.
- T004D pair ID: `none`.
- Current decision ledger: `NO_T004D_PAIR_DECISION`.
- Historical submission status: No preserved T004D pair submission for this candidate.
- Evidence state: Algorithmic screening only; no T004D pair decision.
- Precautionary grouping: `Full near-candidate graph component; precautionary only`.
- dHash Hamming distance: 5; cross-label flag: 0; cross-publisher-split flag: 0.
- Image A: [dr_3_6554.jpg](../../../data/raw/groundnut_v3/Groundnut_Leaf_dataset/test/nutrition_deficiency_1/dr_3_6554.jpg) — `groundnut-v3-7d5aaa4fd3136c971cce6e5858a55ff69ae0e34a7ebcc7a349a48eac8a58dbf6`, nutrition_deficiency_1, publisher `test`, B/C/G partitions `test/train/train`, 256×256 JPEG, dHash `339f06071f7e75e9`, SHA-256 `b2ae8768362671f3bd67feeee6da16585dcedb0aa0230cc32851900c044ad878`.
- Image B: [dr_3_7625.jpg](../../../data/raw/groundnut_v3/Groundnut_Leaf_dataset/test/nutrition_deficiency_1/dr_3_7625.jpg) — `groundnut-v3-7266f6a8ac8f6bf717a6487742e506ac0abb74508a8c062b6e0cd86f5f218976`, nutrition_deficiency_1, publisher `test`, B/C/G partitions `test/test/train`, 256×256 JPEG, dHash `339b0e0f1b3e75e9`, SHA-256 `fa502fc5446ffc96809acc00755d457ec0d974f70489169b7c1fcfe3b9227e67`.
- Reviewer checklist:
  - [ ] Compare the linked original images; note specific visual evidence.
  - [ ] Check source/original-image lineage; cite records or mark unavailable.
  - [ ] Check plant/specimen/capture identity; cite records or mark unavailable.
  - [ ] Check augmentation/transform history; cite records or mark unavailable.
  - [ ] Record limitations and evidence provenance; do not infer ancestry from dHash.
  - [ ] Submit a justified outcome through a G-compatible review process; do not edit the existing B-bound ledger.
- Reviewer outcome (complete only after review): `PENDING`; reviewer: `________`; date: `________`; evidence reference: `________`.
- Original-image ancestry: `UNKNOWN`; specimen identity: `UNKNOWN`; augmentation lineage: `UNKNOWN`.

## 24. SCENARIO_C_RESIDUAL_CANDIDATE: `beacde95ed62443cc5e12f30033234ff31261fd02d753470bf78a761d1b2f0e5`

- Candidate ID: `beacde95ed62443cc5e12f30033234ff31261fd02d753470bf78a761d1b2f0e5`.
- T004D pair ID: `none`.
- Current decision ledger: `NO_T004D_PAIR_DECISION`.
- Historical submission status: No preserved T004D pair submission for this candidate.
- Evidence state: Algorithmic screening only; no T004D pair decision.
- Precautionary grouping: `Full near-candidate graph component; precautionary only`.
- dHash Hamming distance: 5; cross-label flag: 0; cross-publisher-split flag: 0.
- Image A: [dr_0_3454.jpg](../../../data/raw/groundnut_v3/Groundnut_Leaf_dataset/test/early_leaf_spot_1/dr_0_3454.jpg) — `groundnut-v3-05ef80e5f257ab52cb648e3380d6b61d726583487e9b735a9ccd7ee7100119ef`, early_leaf_spot_1, publisher `test`, B/C/G partitions `val/val/val`, 256×256 JPEG, dHash `61270f4b079c3c33`, SHA-256 `7166e7adf6fed215d24c20b69c0bb914c98213d8b8b08cb836a680b0a0564514`.
- Image B: [dr_0_2586.jpg](../../../data/raw/groundnut_v3/Groundnut_Leaf_dataset/test/early_leaf_spot_1/dr_0_2586.jpg) — `groundnut-v3-4685c7510f50234c5c87a5f134764838055d033665b21fc68ea3e25305a74881`, early_leaf_spot_1, publisher `test`, B/C/G partitions `val/train/val`, 256×256 JPEG, dHash `2107074b079c3823`, SHA-256 `ca259c24423edffe76624a30fa68a7a48c59a7bd605b110a6afddbfe3d8d0703`.
- Reviewer checklist:
  - [ ] Compare the linked original images; note specific visual evidence.
  - [ ] Check source/original-image lineage; cite records or mark unavailable.
  - [ ] Check plant/specimen/capture identity; cite records or mark unavailable.
  - [ ] Check augmentation/transform history; cite records or mark unavailable.
  - [ ] Record limitations and evidence provenance; do not infer ancestry from dHash.
  - [ ] Submit a justified outcome through a G-compatible review process; do not edit the existing B-bound ledger.
- Reviewer outcome (complete only after review): `PENDING`; reviewer: `________`; date: `________`; evidence reference: `________`.
- Original-image ancestry: `UNKNOWN`; specimen identity: `UNKNOWN`; augmentation lineage: `UNKNOWN`.

## 25. SCENARIO_C_RESIDUAL_CANDIDATE: `c6ddf7a6e28aef46514f73e8c7c5a9e86c2b0176611ce5f4e26c1960054093c7`

- Candidate ID: `c6ddf7a6e28aef46514f73e8c7c5a9e86c2b0176611ce5f4e26c1960054093c7`.
- T004D pair ID: `none`.
- Current decision ledger: `NO_T004D_PAIR_DECISION`.
- Historical submission status: No preserved T004D pair submission for this candidate.
- Evidence state: Algorithmic screening only; no T004D pair decision.
- Precautionary grouping: `Full near-candidate graph component; precautionary only`.
- dHash Hamming distance: 5; cross-label flag: 0; cross-publisher-split flag: 0.
- Image A: [dr_0_9637.jpg](../../../data/raw/groundnut_v3/Groundnut_Leaf_dataset/test/nutrition_deficiency_1/dr_0_9637.jpg) — `groundnut-v3-881b458c48066dfc1c69fc308c85f218b03e30f485ad33389f6ad8501a08bfff`, nutrition_deficiency_1, publisher `test`, B/C/G partitions `val/val/train`, 256×256 JPEG, dHash `1077268e1e3d78c8`, SHA-256 `067faf69bb8a12cefb7d46617ce87fcd307c0f9add5d36b5aa5c004994679066`.
- Image B: [dr_0_3312.jpg](../../../data/raw/groundnut_v3/Groundnut_Leaf_dataset/test/nutrition_deficiency_1/dr_0_3312.jpg) — `groundnut-v3-1c0982fd9abb2c88546870bba2089e149bf95dcb412e7a0a32d596ee511b2dbd`, nutrition_deficiency_1, publisher `test`, B/C/G partitions `val/train/train`, 256×256 JPEG, dHash `9856268e1e3d78cc`, SHA-256 `7714f0d5ff9f175bb8e6fe54c4cc83cba93b3abde999a9640ef41aa36eb3b4af`.
- Reviewer checklist:
  - [ ] Compare the linked original images; note specific visual evidence.
  - [ ] Check source/original-image lineage; cite records or mark unavailable.
  - [ ] Check plant/specimen/capture identity; cite records or mark unavailable.
  - [ ] Check augmentation/transform history; cite records or mark unavailable.
  - [ ] Record limitations and evidence provenance; do not infer ancestry from dHash.
  - [ ] Submit a justified outcome through a G-compatible review process; do not edit the existing B-bound ledger.
- Reviewer outcome (complete only after review): `PENDING`; reviewer: `________`; date: `________`; evidence reference: `________`.
- Original-image ancestry: `UNKNOWN`; specimen identity: `UNKNOWN`; augmentation lineage: `UNKNOWN`.

## Interpretation boundary

The 12 T004D rows are unresolved in the current ledger. Historical preserved submissions include unauthenticated assertions and one explicitly synthetic test snapshot; none is adopted here as a verified human decision. The other 13 entries are dHash/name-screen candidates with no T004D pair decision. Scenario G groups the complete candidate graph only as a precautionary sensitivity constraint.
