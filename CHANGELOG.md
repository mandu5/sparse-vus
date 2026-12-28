# Changelog

## 0.4.0 (2026-12-28)

### Added
- `sparse_vus.range_sweep.range_metrics`: flat range precision, recall and F1 at every threshold in one sweep, with
  bucket, prefix and raster controls.
- `sparse_vus.sampling.sampled_pr_radix_jit`: 250-threshold VUS-PR on the same compiled kernel, as a matched control.
- `experiments/scale_v040` and `results/scale_v040`: a study with a protocol fixed in advance, 27,394 TSB-AD-U pairs (870 series, 32
  detectors) and 22,608 MSAD pairs. The bar set in advance for range F1 was not met (8.6% of 350 series lose at least
  0.01; the bar was 10%). A sensitivity rerun of 86 pairs that had hit the CPU limit recovered 39 and changed no share.
- Comparison with FastVUS (arXiv 2611.30385) on the same 200 pairs: median time ratios of 1.7 to 4.8 in favor of this
  package by setting and length (Numba against NumPy, one thread).
- `paper/preprint`: source of the preprint.

### Changed
- README and THIRD_PARTY describe FastVUS and the earlier FF-VUS code, public by 1 December 2025.

### Unchanged
- The VUS APIs of 0.3.0 and their results.

## 0.3.0 (2026-10-21)
Radix evaluator, PR-only interface, 924-task holdouts on Linux and macOS.

## 0.2.0 (2026-10-20)
Compiled evaluator, width bounds, model-selection racing.

## 0.1.0 (2026-10-19)
Support-event elimination and the first public-score study.
