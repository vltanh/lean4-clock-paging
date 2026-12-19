# Credits

The-Anh Vu-Le maintains the repository and is the formalization author of record. The [research manuscript](paper/main.pdf) has no author byline. The [source snapshot](https://github.com/vltanh/lean4-clock-paging/blob/bbbb341b896ee0a5bdd3954bcdaf068ebdb69fa9/manuscript/fifo_clock_anomaly.tex) supplies the mathematical statements and proofs.

## Formalization and review, 19 December 2026

- The maintainer requested the Palomar preparation, chose Apache-2.0 for original material and identified the TSP project as the layout reference.
- The proof development used GPT-6 in Codex with [formalize-math-paper 4.8.1](https://github.com/vltanh/formalize-math-paper/tree/768ec76957ee8cfbec4ca0b2c12983c9b8889a9c). Parallel work covered FIFO, offline paging, the CLOCK constructions and the manuscript inventory. The main session integrated the models, proofs and comparison statements.
- Automated cross-review checked statements against the manuscript, replayed constructions and compared claims with primary sources. The [verification guide](verification.md) distinguishes kernel proofs, finite computations and paper arguments. Human mathematical review is unconfirmed.
- The local run log spans 11:26:04 to 11:57:53 Pacific time through the proof guide, an elapsed 31 minutes 49 seconds. It includes literature research and overlapping verification jobs. Session-wide token use, model and tool call totals, aggregate worker time and monetary cost were unavailable.

## Software and data

Lean, Std, Lake, Comparator, NanoDa and con-ron provide the proof and checking tools. The [audit](../scripts/Audit.lean) adapts the Apache-2.0 audit template from the linked workflow. Tectonic typesets the paper. The [reproduction guide](../scripts/manuscript/README.md) gives the trace provenance and Linux source version. The [prior-work survey](prior-work.md) identifies related mathematical work and formal libraries.
