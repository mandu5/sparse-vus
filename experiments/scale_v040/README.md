# Threshold grids at benchmark scale (v0.4.0)

[PROTOCOL.md](PROTOCOL.md) was fixed before any metric was computed. `FROZEN.sha256` lists the hashes recorded at
that time; `shasum -a 256 -c FROZEN.sha256` in the repository’s `experiments/scale_v040` directory checks the source copies. The first frozen protocol text,
before its four addenda, has SHA-256 `cfcb1f0ec1e33888de4da388093d1263138ab03bb46c86ebb95225599c66d327`.
The scheduler that paused the jobs while the laptop was busy is specific to that machine and is not included.

Outputs are in [`results/scale_v040`](../../results/scale_v040). Per-pair records (`evalA`, `evalB`, `gen`, `bench`)
are release assets. Raw series and scores are not redistributed.

```bash
W=$PWD/work            # code/, src/TSB-AD (commit 2d7471e), data/U/TSB-AD-U/*.csv, dl/msad/TSB.zip, prior/
python code/gen.py $W $W/data/U/TSB-AD-U $W/runs/scores $W/runs/gen.jsonl 120   # scores, several CPU days
python code/evalrun.py $W B $W/runs/evalB.jsonl
python code/evalrun.py $W A $W/runs/evalA.jsonl
python code/analyze.py $W                       # registered analysis, runs/summary.json
python code/describe.py $W; python code/when.py $W; python code/finer.py $W run; python code/finer.py $W analyze   # written after seeing the registered result
python code/bench.py $W runs/bench.jsonl; python code/benchan.py runs/bench.jsonl runs/bench_summary.json
```

`gen.py` starts the detector process with `$W/venv_det/bin/python`, an environment with TSB-AD's own requirements.
`describe.py`, `when.py`, `finer.py` and `benchmore.py` are exploratory. `bench_busy.py` and `benchan_busy.py` are the
fallback of addendum 4; the registered benchmark ran, so they were not used.
`sensitivity_summary.json` is the output of the same `analyze.py` after the rerun of addendum 3, and `sensitivity_pairs.json` lists its pairs.
The records archive includes `eva350.txt` (evaluation filenames from TSB-AD revision `2d7471e`), the two prior-use
lists, `sensitivity_gen.jsonl.gz` (86 attempts) and `sensitivity_eval.jsonl.gz` (39 recovered pairs). Add those
evaluations to `evalB` only for the sensitivity analysis. Selection excludes the four period variants.
The timing sample includes 14 pairs from these variants. Bootstrap intervals use seed 20261225 and 2,000 draws
of dataset groups for selection or series within each length tercile for timing.
