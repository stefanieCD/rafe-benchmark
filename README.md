# RAFE

## Latest Submission Package (PVLDB Vol. 20 / VLDB 2027 EA&B)

> **Note for Reviewers:** The latest submission-ready manuscript, LaTeX source bundle, and closed-loop validation script are listed below (superseding the earlier draft `paper.pdf` retained for archival continuity).

| Artifact | Description | SHA-256 |
| :--- | :--- | :--- |
| [`PVLDB_Vol20_RAFE_manuscript-20261202.pdf`](./PVLDB_Vol20_RAFE_manuscript-20261202.pdf) | Submission manuscript (12 pages main text + references, PVLDB Vol. 20 format) | `ec4ad1284ec47f880034951aa4def4160644a64e35a989eec13dda5235860cf5` |
| [`PVLDB_Vol20_RAFE_manuscript-20261202.zip`](./PVLDB_Vol20_RAFE_manuscript-20261202.zip) | Complete LaTeX source, tables, vector figures, and scaling/validation scripts | `43a01ab432a8184f31c38445327b977121624c3404f9aa5dc4bbd8cafc1d266d` |
| [`validate_causal_abstention.py`](./validate_causal_abstention.py) | Standalone verification script for Section 5.6.3 (causal energy-gated abstention on committed replay snapshots) | `79fbbbebcd4b53456d60b31322b230ab75d97eb6b6bd854886cfa83e4cdbfe29` |

### Quick Verification of New Systems & Closed-Loop Results

1. **Causal Retrieval Scalability & Streaming Index Maintenance (Section 5.5, Figure 5).**
   The manuscript ZIP already includes `retrieval_scaling_results.json` and `figures/retrieval_scaling.{pdf,png}`. To regenerate them, unzip and run:

   ```bash
   unzip PVLDB_Vol20_RAFE_manuscript-20261202.zip
   cd PVLDB_Vol20_RAFE
   python build_new_figures_and_scaling.py
   ```

   This measures exact post-filter, maturity-indexed pre-filter, 4×-duplicated deduplication, fixed PAA-32, adaptive high-recall PAA-64, and sub-microsecond streaming append maintenance across $N \in [10^{3}, 2 \times 10^{5}]$ real 512-step windows. Re-running the benchmark needs the method-14 input arrays at `<parent>/results/method14/inputs/{B,D,E,F}/`, where `<parent>` is the parent of `PVLDB_Vol20_RAFE/`. Those arrays are not redistributed in the ZIP; wall-clock timings will not bit-match across machines.

2. **Causal Energy-Gated Abstention Closed-Loop Validation (Section 5.6.3).**
   The script looks for portable replay bundles relative to the parent of the directory that contains `validate_causal_abstention.py`:

   ```text
   <parent>/output/rafe_tool_v020/rafe_generalization_bundle.tar.gz
   <parent>/output/rafe_tool/rafe_expansion_bundle.tar.gz
   ```

   Public rebuilds are in the [generalization](https://github.com/stefanieCD/rafe-benchmark/releases/tag/generalization-bundle-20261126) and [expansion](https://github.com/stefanieCD/rafe-benchmark/releases/tag/expansion-bundle-20261127) Releases. Download `rafe_generalization_bundle-rebuild-20261126.tar.gz` and `rafe_expansion_bundle-rebuild-20261127.tar.gz`, then rename or symlink them to the filenames above. Then run:

   ```bash
   python validate_causal_abstention.py
   ```

   This writes `causal_abstention_results.json`, verifying strict per-origin causal gating

   $$\hat{\lambda}_{t} = \mathrm{clip}\left(\sum_{\tau+H\le t} B_{\tau} / \sum_{\tau+H\le t} A_{\tau},\, 0,\, 1\right)$$

   across Cohorts J and K ($H \in \{16, 64, 128\}$) and Cohorts B, D, E, F, and I ($H = 64$, rolling).

---

RAFE (Retrieval-Augmented Forecasting Evaluation) is a memory-aware benchmark for retrieval-augmented time series forecasting. It treats each method–memory pair as an experimental unit and controls physical rows, unique history records, reference slots, weight concentration, and temporal eligibility. RAFE integrates controlled memory interventions with forecast commitment, paired scoring, and portable replay. Its evaluations span forecasting methods and memory policies across domains, backbones, horizons, and sampling frequencies, providing empirical evidence and practical guidance for memory selection and forecaster design.

This repository is the public source artifact for the VLDB 2027 / PVLDB
Volume 20 Experiment, Analysis & Benchmark manuscript:

> Yang Li and Yijie Shi.
> *RAFE: A Memory-Aware Evaluation Framework for Retrieval-Augmented Time
> Series Forecasting* [Experiment, Analysis & Benchmark].

The published tool is **rafe-eval 0.2.0**.

## Downloads

- [PVLDB_Vol20_RAFE_manuscript-20261202.pdf](./PVLDB_Vol20_RAFE_manuscript-20261202.pdf) — latest submission-ready manuscript (12 pages main text + references; PVLDB Vol. 20 format).
- [PVLDB_Vol20_RAFE_manuscript-20261202.zip](./PVLDB_Vol20_RAFE_manuscript-20261202.zip) — latest LaTeX sources, tables, vector figures, and scaling/validation scripts.
- [paper.pdf](./paper.pdf) — earlier archival draft (13 pages; superseded by `PVLDB_Vol20_RAFE_manuscript-20261202.pdf`).
- [rafe-benchmark-source-20261126.tar.gz](./rafe-benchmark-source-20261126.tar.gz) — slim source pack (official `rafe-eval` 0.2.0 package, tests, and archival paper sources).
- [generalization-bundle-20261126](https://github.com/stefanieCD/rafe-benchmark/releases/tag/generalization-bundle-20261126) — GitHub Release with the rebuilt generalization archive (539 verified members, `rafe-eval` 0.2.0 portable snapshots, and verification records).
- [expansion-bundle-20261127](https://github.com/stefanieCD/rafe-benchmark/releases/tag/expansion-bundle-20261127) — GitHub Release with the rebuilt expansion archive and verification records.

SHA256 of the files in this repository:

```
ec4ad1284ec47f880034951aa4def4160644a64e35a989eec13dda5235860cf5  PVLDB_Vol20_RAFE_manuscript-20261202.pdf
43a01ab432a8184f31c38445327b977121624c3404f9aa5dc4bbd8cafc1d266d  PVLDB_Vol20_RAFE_manuscript-20261202.zip
79fbbbebcd4b53456d60b31322b230ab75d97eb6b6bd854886cfa83e4cdbfe29  validate_causal_abstention.py
d83ba743f5d2a0648b90684d0af9a9f5ad3b0e6759906a443d2cc3645e8c7b82  paper.pdf
700b328f645fb2c4ec575aec75fd841f1a7790862f5b4ec6a0e4eaf46f21b1b2  rafe-benchmark-source-20261126.tar.gz
```

Checksums for the generalization Release assets are in
[SHA256SUMS_v2.txt](https://github.com/stefanieCD/rafe-benchmark/releases/download/generalization-bundle-20261126/SHA256SUMS_v2.txt)
on that Release (the original checksum file is also retained there). Checksums for the expansion Release assets are in
[SHA256SUMS.txt](https://github.com/stefanieCD/rafe-benchmark/releases/download/expansion-bundle-20261127/SHA256SUMS.txt).

### Publication status

| Material | Status |
| --- | --- |
| Latest PVLDB Vol. 20 manuscript PDF, LaTeX ZIP, and `validate_causal_abstention.py` | Published in this repository |
| Slim `rafe-eval` 0.2.0 source pack and archival `paper.pdf` | Published in this repository |
| Generalization bundle (539 verified members, 0.2.0 snapshots, verification records) | Published in [generalization-bundle-20261126](https://github.com/stefanieCD/rafe-benchmark/releases/tag/generalization-bundle-20261126) |
| Expansion bundle (rolling multi-cohort replay snapshots and verification records) | Published in [expansion-bundle-20261127](https://github.com/stefanieCD/rafe-benchmark/releases/tag/expansion-bundle-20261127) |
| Earlier policy-evaluation archives (base / supplement) | Pending publication |

## Extract and run the source pack

```sh
tar -xzf rafe-benchmark-source-20261126.tar.gz
cd rafe-benchmark
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
python -m pip install -e .
# or: python -m pip install dist/rafe_eval-0.2.0-py3-none-any.whl
```

The archive unpacks to a top-level `rafe-benchmark/` directory (92 files),
with `rafe/` (0.2.0 library and CLI), `tests/`, `dist/` (official 0.2.0
wheel and sdist), and `paper/` (section sources, figures, tables, and the
same PDF as `paper.pdf`). It does not include a `.git` directory.

The package core depends only on Python 3.10+ and NumPy. Foundation-model
adapters, when used, manage their own inference dependencies and weights;
those weights are not included here. A short Chinese overview is included
inside the source pack as `README.zh-CN.md`.

These commands use only the extracted source pack and NumPy. They run a
synthetic integration example (three series, two dependency-free plugins)
and check the 0.2.0 tool pipeline:

```sh
rafe demo --out demo_data
rafe freeze demo_data/config.json --run-dir demo_run
rafe predict --run-dir demo_run
rafe score --run-dir demo_run
rafe report --run-dir demo_run
rafe verify --run-dir demo_run
rafe replay --run-dir demo_run
```

On the assembly machine this example produced 12 profiles and 28
comparisons with maximum numeric difference 0.0. See `rafe/README.md`
inside the pack for the plugin API, prepared-bank format, and how to
extend a frozen comparison with a new method.

`paper/build_new_figures_and_scaling.py` and
`paper/retrieval_scaling_results.json` record the retrieval-scalability
figure. Regenerating the timings requires the paper’s method-14 input
arrays, which are not in this source pack; wall-clock numbers will not
bit-match across machines.

## Extract and run the generalization Release

Download `rafe_generalization_bundle-rebuild-20261126.tar.gz` from the
[Release](https://github.com/stefanieCD/rafe-benchmark/releases/tag/generalization-bundle-20261126),
then:

```sh
tar -xzf rafe_generalization_bundle-rebuild-20261126.tar.gz
cd rafe-generalization
python -m venv .venv
.venv/bin/python -m pip install numpy==2.3.5 rafe_eval-0.2.0-py3-none-any.whl
.venv/bin/python -m rafe verify --run-dir primary_snapshot
.venv/bin/python -m rafe verify --run-dir trained_snapshot
```

`primary_snapshot` and `trained_snapshot` are the published 0.2.0 portable
snapshots. The same Release also provides
`rafe-generalization-rebuild-20261126-records.tar.gz`, which holds the
member-difference manifest, official `rafe replay` exact-equality records,
and the independent cross-platform check (`independent_cross_platform_verify.py`,
with explicit `rtol = atol = 1e-12`). Start from the notes on that Release
(`RELEASE_NOTES_v2.md`) for the measured results and the listed unpack
paths.

The snapshots can be moved; paths inside them are relative. Official
`rafe replay` is a read-only exact-equality check of stored scores and does
not rerun foundation-model inference. Foundation-model weights and author
checkpoints are not redistributed.

## License

No license has been selected yet. See `NOTICE` inside the source pack.
Nothing here grants permission to reuse the code or manuscript beyond what
the authors later specify in a `LICENSE` file.

## Citation

Please cite the PVLDB Volume 20 / VLDB 2027 EAB paper once the official
venue bibliographic data are available. The current title and authors are
given at the top of this README.
