# Manuscript figures

The report's figure provenance is maintained in code and data:

- `../figure_alt.json` — alt text for the cover and body figures, read by
  `scripts/report/register.py` when registering generated assets for Template.
- `scripts/report/figures.py` draws the cover and eight body plots into
  `output/figures/` (ignored, regenerable) from the archived aggregates in
  `docs/study/data/`.
- The tracked rendered PDF is `output/pdf/inference-coop-study.pdf`, bound to
  its sources by `output/pdf/inference-coop-study.json`.

This directory holds notes for manuscript figure assets; do not commit
generated `output/figures/` artifacts here.
