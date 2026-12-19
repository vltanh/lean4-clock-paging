# Bélády’s anomaly for FIFO and CLOCK

[Paper](main.pdf) · [Main source](main.tex) · [Sections](sections/) · [References](references.tex) · [Result index](../results.md)

The research draft treats fault bounds, extremal capacity pairs and prevention. The manuscript has no author byline. The [verification guide](../verification.md) describes the subset formalized in Lean. Program paths in the paper are relative to [scripts/manuscript/](../../scripts/manuscript/).

## Build

Run from the repository root with Tectonic. The fixed epoch gives the typesetter a reproducible build date.

```sh
mkdir -p .lake/paper
SOURCE_DATE_EPOCH=1797696000 tectonic --keep-logs --outdir .lake/paper docs/paper/main.tex
```

With TeX Live, use pdfLaTeX with the AMS classes, mathpazo, booktabs, microtype, geometry and hyperref. Run from this directory.

```sh
mkdir -p ../../.lake/paper
for pass in 1 2 3; do
  pdflatex -interaction=nonstopmode -halt-on-error -output-directory=../../.lake/paper main.tex || exit 1
done
```

The manuscript uses section-based theorem numbering and a separate question counter. [The index check](../../scripts/check_results.py) reads the section files in input order and checks source links, adjacent ratios and budget recurrences.
