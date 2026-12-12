# Local validation report

Date: 2026-12-12. No paper-scale training, CUDA experiment, model publishing,
or formal-package modification was performed.

| Check | Result |
| --- | --- |
| New engineering pytest suite | 9 passed, no skips |
| Bash syntax | Git for Windows Bash `-n`: PASS |
| Balanced shell orchestration | Stubs executed both strict and confirmed-boundary modes; 18 training and 18 prediction CLI contexts per mode parsed by the actual pinned package, all historical settings matched; no training executed |
| Figure 4b launcher | Default dry-run produces the correct train/predict/evaluate commands without creating training output |
| Original MUNIS V1 files | Both local file sizes/SHA256 match official dataset metadata |
| Downloader | Cold official el_test download and checksum PASS; both original files' existing-cache verification PASS; original el_train was not unnecessarily downloaded again |
| Fixed split restoration | Full input restored using original 0.05/42 algorithm; output bytes match archived pool and validation SHA256 exactly |
| Real balanced sampling | All 9 target/seed combinations PASS; 152 retained alleles, no replacement, expected 8490/76872/673686 rows and observed 1:5 ratio |
| Best-model score projection | All 250296 original test row identities/orders checked; re-export matches archived projection SHA256 |
| Figure 4b sklearn recomputation | 24 alleles, median AP 0.9472094334833043 and median AUROC 0.9808848190275514; all per-allele values match within 1e-12 |
| Figure 4d aggregation | All 18 archived run metrics reproduce 6 mean/sample-SD groups within 1e-12 |
| Installed package source | binding_classifier.py, pipeline_api.py and cli.py match the pinned compatible source, normalized to LF |

The regenerated balanced-subset hashes are recorded separately and explicitly
are not claimed as original historical hashes. LF-normalized hashes distinguish
platform serialization differences. The archived Figure 4d per-example scores
are absent; this validation recomputes their run-level aggregation, not those
individual AP/AUROC values from missing predictions.

Sampling tests load the already verified fixed model/library cache on CPU;
the archived-result verifier itself does not load weights. Synthetic pytest
fixtures and CLI parameter parsing are engineering checks, not new paper data.

No new scientific algorithm was implemented. Source hashes and permitted
engineering changes are listed in SOURCE_PROVENANCE.csv. Original notebooks
and their historical authors remain unchanged. No model weights, full training
CSV, patient data, or cache files are included in the new Git payload.

See ../docs/REPRODUCIBILITY_LIMITS.md for unknown launch-time source/environment/
initialization-file identities, missing low-data prediction files, the required
boundary-context decision before new inference, and the Draft-only model access
at curation time. This is not a claim of exact GPU training replay.
