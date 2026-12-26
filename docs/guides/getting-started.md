# Getting started — Inference Cooperative and OpenRouter study

This archive holds the report and everything that rebuilds its PDF from the
study's aggregates. The local commands your machine needs are Python 3 and its
standard library only.

## Run the gate

```bash
bash scripts/gate.sh
python3 bin/icoop manuscript --check --release
```

The gate runs the unittest suite (`PYTHONPATH=src python3 -m unittest discover
-s tests -t .`) and `python3 bin/icoop manuscript --check`. It uses the
archived aggregates in `docs/study/data/` and the tracked PDF/stamp in
`output/pdf/`; it never calls OpenRouter or reads credentials.

## Standard compliance commands

The added standard scripts need PyYAML:

```bash
python3 -m pip install pyyaml
python3 scripts/render_manuscript.py --root . --formats md,html
python3 scripts/render_manuscript.py --root . --check
python3 scripts/check_versioning.py
```

## Read the report and docs

- Report PDF: `output/pdf/inference-coop-study.pdf`
- Study data: [../study/README.md](../study/README.md)
- Command reference: [../api/README.md](../api/README.md)
- Manuscript build: [../manuscript-build.md](../manuscript-build.md)
- Verification record: [../verification.md](../verification.md)
