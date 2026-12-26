# Reproducing the numbers {#sec:reproduction}

Every number in this report is filled in at render time from the study's aggregates:
per-route and per-task medians, listed prices, the comparisons and the pilot's
summary. The figures are drawn from the same aggregates, and the build fails if a digit
is typed into the text instead. The harness that made the calls wrote the aggregates
from the run's receipts. The receipts hold the models' answers and are not published;
the build also fails if any answer sentence appears in the PDF.

The report's archive, <https://github.com/docxology/inference-coop-study>, carries the aggregates, the code that turns
them into the text's numbers, tables and figures, the tests of that code, and the build,
so the PDF can be rebuilt from the archive alone. This version is cited by its DOI,
[10.5281/zenodo.25554775](https://doi.org/10.5281/zenodo.25554775). The harness is not part of the archive; rerunning the
study spends real allowance and credit, up to the caps in @sec:calls. The archive also
carries an offline `attribution` command for runs that saved OpenRouter generation
records and endpoint listings; this run used the same normalization on its
metadata-proxy logs and endpoint snapshots (@sec:attribution). The PDF is
rendered with the docxology research template [@docxology-template], and a stamp beside
it records the PDF's digest, a digest of every source it was built from, and the
template commit. OpenRouter's model and endpoint listings come from its public
documentation and API [@openrouter-docs].
