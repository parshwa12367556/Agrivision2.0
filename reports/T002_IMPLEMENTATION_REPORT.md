# T002 implementation report

**Status** COMPLETE  
**Dataset** S007 Groundnut, Mendeley Data version 3  
**Workspace** C:\Users\patil\Documents\AgriVision-2-Foundation

## Source validation

The existing archive matched the expected **117,033,315 bytes** and SHA-256:

```text
b15a69b3ce431ae239e96d94fd2d68b02f6a4fb95e70c7c419c8860e42b387c3
```

The digest is the user-provided historical reference. The public listing confirms version 3, DOI 10.17632/22p2vcbxfk.3, contributors Aishwarya Manvikar and Padmanabha Reddy, and CC BY 4.0. [Mendeley Data source listing](https://data.mendeley.com/datasets/22p2vcbxfk/3)

Extraction streamed members in bounded chunks with entry, central directory, per-member and expanded size limits. The extraction code rejects unsafe Windows names, traversal, ambiguous paths, links, and unexpected label folders. ZIP CRC checks completed during streamed reads. The original archive remains in `data/archives/` and its original publisher tree is under `data/raw/groundnut_v3/`. A second audit verified existing extracted files against the archive byte for byte and reproduced all 6 audit files.

## Image and label inventory

**10,361 images across six source labels.** There were **0 decode failures**. All images decoded as 256 × 256 JPEGs. The publisher tree includes an image archive member named .jpg with no stem. Its name was preserved. Extracted image bytes: 116,595,373.

| Publisher label | Publisher train | Publisher test | Total |
|---|---:|---:|---:|
| early_leaf_spot_1 | 1,322 | 409 | 1,731 |
| early_rust_1 | 1,065 | 409 | 1,474 |
| healthy_leaf_1 | 1,462 | 409 | 1,871 |
| late_leaf_spot_1 | 1,491 | 405 | 1,896 |
| nutrition_deficiency_1 | 1,255 | 410 | 1,665 |
| rust_1 | 1,315 | 409 | 1,724 |
| Total | 7,910 | 2,451 | 10,361 |

## Duplicate findings

- **Exact SHA-256 duplicates:** 10 groups covering 20 images, with 10 copies beyond one per group. 8 groups span labels and 0 span publisher train and test.
- **Near-duplicate candidates:** 1,715 pairs of distinct SHA-256 groups at 64-bit grayscale difference-hash Hamming distance at most 5. 2 pairs span labels and 0 span publisher train and test. These categories can overlap. Pair flags consider all copies in each byte-identical group.

Inspect [image manifest](../data/manifests/groundnut_v3/images.jsonl), [label inventory](../data/manifests/groundnut_v3/label_inventory.json), [exact duplicate groups](../data/manifests/groundnut_v3/exact_duplicates.jsonl), [near-duplicate candidates](../data/manifests/groundnut_v3/near_duplicate_candidates.csv), [audit summary](../data/manifests/groundnut_v3/audit_summary.json), and [source provenance and artifact hashes](../data/manifests/groundnut_v3/source_provenance.json).

## Research limitations

Publisher folder names are source labels. Cross-label matches require human review. Difference hashing can both miss transformed or cropped copies and flag unrelated images with similar structure. Candidate pairs do not establish augmentation ancestry, specimen identity, or a reliable partition family. No cross-split matches were detected by these methods. Independent evaluation still requires resolving provenance, augmentation ancestry and specimen overlap. Field generalization remains unmeasured. The audit preserved source bytes and all duplicate copies. No research partitions were created and no model was trained.

## Local verification

### Python version

```text
Python 3.12.10
```

### Full test suite

```text
.....................                                                    [100%]
21 passed in 1.09s
```

### Dependency check

```text
No broken requirements found.
```

### Dependency versions

```text
Name: pillow
Version: 12.2.0
```

Reproduce the audit with `python -m agrivision.datasets.groundnut_audit --output data/manifests/groundnut_v3_repeat` using an unused output directory.
