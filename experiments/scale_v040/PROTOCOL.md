# Protocol: does the number of thresholds change detector choice?

English translation of [PROTOCOL.ko.md](PROTOCOL.ko.md), which is the text that was hashed before any
metric was computed (25 Dec 2026). If the two differ, the Korean text decides.

**Seen before freezing:** run time and memory of score generation on three series, and a test showing the
evaluator equals the original implementation on 60 synthetic cases. No metric on the data below had been
computed. Results of an October study were known (MSAD 128 series x 12 detectors: 8 losses of at least 0.01;
range F1 73 series x 8: 12 losses), so this is not a blind prediction.

## Data
- **B (main).** All 870 TSB-AD-U series x 32 distinct detectors from the TSB-AD code at `2d7471e` = 27,840 pairs,
  with that code's best univariate settings. Exceptions: Sub_MCD uses period 1 because upstream fails at period 3;
  detectors without a published setting, such as IForest, use the function defaults. Four period variants of the
  same detectors are extra pairs and never enter a decision. List: `code/detectors.py`.
- **A (secondary).** Public scores of 12 detectors from the MSAD repository, every series with all 12 scores and
  both label classes. Scores are stored with two decimals, so A is a weak test of range F1.
- Raw sources of A and B overlap. We make no pooled significance statement and count shared labels.
- Limits per pair: 120 CPU seconds (180 for the first pair of a fresh process), 2 GB, one hour wall time. Pairs over
  a limit are failures and are not rerun. Wrong-length or non-finite scores are failures. Only pairs interrupted by
  the machine or tooling are rerun.
- **Earlier use.** 747 of the 870 series are named in files of our earlier studies; the other 123 are reported
  separately. For A, results without the 128 series measured earlier are reported separately.

## Quantities
- Range F1 (alpha 0.2, score > t): best over the TSB-AD default of 100 evenly spaced thresholds, against best over all.
- VUS-PR (original definition, widths 0..L): 250 rank-spaced thresholds, against all. L is the TSB-AD width of each
  series (main), 256 and 40.
- Loss = best all-threshold value minus the all-threshold value of the detector picked by the coarse value. Ties go to
  the first detector in list order; worst and best tie handling are also recorded.

## Decisions (not changed after seeing numbers)
1. **Bar for continuing the line of work.** Using all instead of 100 thresholds for range F1, either (a) the first
   place in mean rank on the 350 TSB-AD-U evaluation series changes, or (b) at least 10% of series, in at least three
   dataset groups, lose at least 0.01. (a) is decided on detectors that scored all 350 series; ranks with failures
   placed last are also reported.
2. The same measures on all 870 series, on VUS-PR and on A are description, not decisions.
3. Wording: at least 10% in three groups, "often"; 5 to 10%, "sometimes"; below 5%, "rare, the default grid is usually
   enough". 95% intervals resample dataset groups 2,000 times.
4. If only (a) passes and first and second place differ by less than 0.1 in mean rank, say so.

## Comparison with FastVUS
- FastVUS (autovus `638d6bf`) has another definition: buffers 0..L on each side, maximum on overlap, L+1 windows. Its
  L=128 and our L=256 have the same widest region. **A difference between the two values is a difference of
  definition, not an error.**
- Sample: 20 successful pairs from each length decile of B, 200 pairs, seed 20261225. One thread, warm, rotating
  order, median of three. FastVUS with 250, its default 2,000 and all thresholds (skipped and counted if its arrays
  would exceed 1.5 GB). The original implementation with 250 thresholds on the pairs up to 20,000 points, 40 pairs.
- "Faster than FastVUS" is used only if the lower end of the 95% interval of the median time ratio exceeds one in all
  three length terciles; otherwise it is stated by range. The laptop runs other jobs; load is recorded and CPU time is
  measured too.
- Value errors of FastVUS at 250 and 2,000 are measured against its own all-threshold value.

## Not said
"First", "we published first", "FastVUS is wrong". Weak results are called weak.

## Addenda
1. (25 Dec, before the benchmark touched real scores) `code/bench.py` frozen. Our code is compiled with Numba and
   FastVUS is NumPy, so time ratios are "between implementations".
2. (25 Dec, before the benchmark) `code/benchan.py` frozen. The unconditional word "faster" requires our all-threshold
   PR to beat FastVUS at 250, 2,000 and all thresholds in all terciles. Intervals resample series 2,000 times.
3. (26 Dec, before any metric on B was seen) Load from other jobs may raise CPU-limit failures. The decision keeps the
   original rule: no reruns. As a sensitivity check only, every pair with at most 130,400 points that failed on the CPU
   limit runs once more under load 4 with the same limits, and that result is reported next to the decision. If there
   is no time, we say it was not done. The benchmark starts only when the one-minute load is below 4.
4. (27 Dec, before any timing on real scores was seen) Conditional fallback. The load had been below 4 only for moments
   since 26 Dec. The registered benchmark waits until 28 Dec 09:00. If it has not started by then, the same 200 pairs
   run at load below 12 with CPU time as the main number and the method order reversed between runs, and the paper says
   that this was not the condition first registered. The rerun of addendum 3 runs only after the benchmark and only in
   quiet time. *(Outcome: the load fell and the registered benchmark ran on 27 Dec at 19:49. The fallback was not used. The
   rerun of addendum 3 finished on 28 Dec: 39 of 86 pairs succeeded and the decision did not change.)*
