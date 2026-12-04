# Backup and recovery

Create this structure manually in your authorized Google Drive when ready.

```text
AgriVision-Backups/
├── datasets/
├── checkpoints/<run-id>/<snapshot-id>/
├── experiments/
├── manifests/
└── research-reports/
```

Keep immutable source archives and their digests in datasets. Keep the reviewed manifests and reports in their own directories. Each checkpoint snapshot contains best.pt, last.pt, results.csv, args.yaml, experiment.json, environment metadata and the dataset manifest. Use periodic backups after checkpoint writes settle. For a live run, trigger scheduled snapshots from an approved training callback once that integration is validated. The template exposes a manual snapshot function.

Snapshots use exclusive directories and a SHA-256 inventory written after matching source and destination hashes. Inspect interrupted directories separately and require a complete, independently verified inventory before relying on any backup. Recheck a downloaded snapshot locally before cleaning runtime files. Store a separate trusted inventory copy for provenance.

Reconnect to a compatible Colab runtime, check out the recorded commit, reinstall the recorded versions and mount Drive manually. Verify the selected snapshot and restage the archive, manifest and classification tree at the recorded paths. Check the trusted last.pt digest, optimizer state and completed epoch before requesting continuation. A stripped checkpoint only supplies weights for a fresh run. Exact continuation additionally requires RNG, data-loader, execution and scheduler state and a matching environment. Bitwise reproducibility is unverified.
