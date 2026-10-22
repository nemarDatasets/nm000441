# Receipt: README: exact-zero spans per recording and the +/-50 µV bound

**Claim**: exact-zero spans (>= 50 samples) occur in 3 recordings (sub-07 stepsitting 63 spans / 83.1 s, sub-12 stepsitting 21 / 4.5 s, sub-12 stepstanding 8 / 2.3 s), identical in the released .mat files. The 12 affected channels stay within +/-50 µV outside the spans, and 80 of the 90 spans not at the file start begin right after a 45-50 µV sample.

**PR**: nemarDatasets/nm000441#1, receipt on top of head `d9c8d61a`.

## Source
- NEMAR nm000441 `origin/main` `f02e57b1b7506a67c42cd9d6ca078f5b882d0a4d`: all 16 `sub-*/ieeg/*_ieeg.{vhdr,eeg}` and their `channels.tsv`; each `.eeg` sha256 = its git-annex key.
- Release: MRC BNDU / Cambium doi:10.5287/bodleian:M81wpxae8, the 16 `P<n>_step_<sitting|standing>.mat` in `sourcedata/bndu/`. Each file's sha256 = its git-annex key = `sourcedata_sha256` in `code/conversion_report.json`, whose `sourcedata_scrub` records the original sha256 and that only the MAT header date changed (`body_identical`).

## Method
- Reader: MNE 1.13.2 `read_raw_brainvision`, `get_data(units="uV")` (stored float32 values, resolution 1 µV). Release files read with scipy 1.18.1 `loadmat` (`Data.LFP.<channel>`).
- Span: a run of exactly 0.0 lasting at least 50 samples (50 ms at 1000 Hz); found in the BIDS signal and in the .mat signal, and compared start and stop sample for sample.
- Outside the spans: max |value| per channel; a channel "exceeds 50 µV" when that max is > 50.
- Edge rule: a span starting at sample 0 has no preceding sample and is left out of the "begins right after" count; for every other span, |value| of the sample just before it is tested against [45, 50] µV. 92 spans in total, 2 of them at sample 0 (sub-07 R1R2, sub-07 R2R3), so 90 are tested.

## Result
| BIDS .eeg | sha256 = annex key | source .mat | sha256 = annex key = conversion_report sourcedata_sha256 | body identical to release |
|---|---|---|---|---|
| sub-01_task-stepsitting_ieeg.eeg | True | P1_step_sitting.mat | True | True |
| sub-02_task-stepsitting_ieeg.eeg | True | P2_step_sitting.mat | True | True |
| sub-03_task-stepsitting_ieeg.eeg | True | P3_step_sitting.mat | True | True |
| sub-04_task-stepsitting_ieeg.eeg | True | P4_step_sitting.mat | True | True |
| sub-05_task-stepsitting_ieeg.eeg | True | P5_step_sitting.mat | True | True |
| sub-06_task-stepsitting_ieeg.eeg | True | P6_step_sitting.mat | True | True |
| sub-07_task-stepsitting_ieeg.eeg | True | P7_step_sitting.mat | True | True |
| sub-08_task-stepsitting_ieeg.eeg | True | P8_step_sitting.mat | True | True |
| sub-09_task-stepsitting_ieeg.eeg | True | P9_step_sitting.mat | True | True |
| sub-10_task-stepsitting_ieeg.eeg | True | P10_step_sitting.mat | True | True |
| sub-11_task-stepsitting_ieeg.eeg | True | P11_step_sitting.mat | True | True |
| sub-11_task-stepstanding_ieeg.eeg | True | P11_step_standing.mat | True | True |
| sub-12_task-stepsitting_ieeg.eeg | True | P12_step_sitting.mat | True | True |
| sub-12_task-stepstanding_ieeg.eeg | True | P12_step_standing.mat | True | True |
| sub-13_task-stepsitting_ieeg.eeg | True | P13_step_sitting.mat | True | True |
| sub-13_task-stepstanding_ieeg.eeg | True | P13_step_standing.mat | True | True |

| recording | channels | channels with spans | spans | zero s (sum over channels) | spans identical in .mat | channels > 50 µV |
|---|---:|---:|---:|---:|---|---:|
| sub-01 stepsitting | 6 | 0 | 0 | 0.0 | True | 0 |
| sub-02 stepsitting | 5 | 0 | 0 | 0.0 | True | 4 |
| sub-03 stepsitting | 8 | 0 | 0 | 0.0 | True | 8 |
| sub-04 stepsitting | 4 | 0 | 0 | 0.0 | True | 4 |
| sub-05 stepsitting | 6 | 0 | 0 | 0.0 | True | 2 |
| sub-06 stepsitting | 6 | 0 | 0 | 0.0 | True | 1 |
| sub-07 stepsitting | 6 | 5 | 63 | 83.1 | True | 0 |
| sub-08 stepsitting | 10 | 0 | 0 | 0.0 | True | 5 |
| sub-09 stepsitting | 6 | 0 | 0 | 0.0 | True | 0 |
| sub-10 stepsitting | 2 | 0 | 0 | 0.0 | True | 2 |
| sub-11 stepsitting | 7 | 0 | 0 | 0.0 | True | 5 |
| sub-11 stepstanding | 7 | 0 | 0 | 0.0 | True | 2 |
| sub-12 stepsitting | 5 | 5 | 21 | 4.5 | True | 0 |
| sub-12 stepstanding | 5 | 2 | 8 | 2.3 | True | 0 |
| sub-13 stepsitting | 6 | 0 | 0 | 0.0 | True | 0 |
| sub-13 stepstanding | 6 | 0 | 0 | 0.0 | True | 0 |

| recording | channel | spans | zero s | max abs outside (µV) | after 45-50 µV / not at start | channels.tsv status_description (main) |
|---|---|---:|---:|---:|---:|---|
| sub-07 stepsitting | L2L3 | 8 | 6.020 | 49.99 | 8/8 | 8 exact-zero spans >= 50 samples (6.0 s in total) as released |
| sub-07 stepsitting | L3L4 | 9 | 13.364 | 50.00 | 9/9 | 9 exact-zero spans >= 50 samples (13.4 s in total) as released |
| sub-07 stepsitting | R1R2 | 11 | 19.857 | 50.00 | 9/10 | 11 exact-zero spans >= 50 samples (19.9 s in total) as released |
| sub-07 stepsitting | R2R3 | 18 | 25.302 | 50.00 | 15/17 | 18 exact-zero spans >= 50 samples (25.3 s in total) as released |
| sub-07 stepsitting | R3R4 | 17 | 18.528 | 50.00 | 16/17 | 17 exact-zero spans >= 50 samples (18.5 s in total) as released |
| sub-12 stepsitting | L1L2 | 7 | 1.537 | 49.97 | 6/7 | 7 exact-zero spans >= 50 samples (1.5 s in total) as released |
| sub-12 stepsitting | L2L3 | 3 | 0.670 | 49.92 | 2/3 | 3 exact-zero spans >= 50 samples (0.7 s in total) as released |
| sub-12 stepsitting | L3L4 | 5 | 1.166 | 49.98 | 4/5 | 5 exact-zero spans >= 50 samples (1.2 s in total) as released |
| sub-12 stepsitting | R2R3 | 3 | 0.592 | 50.00 | 2/3 | 3 exact-zero spans >= 50 samples (0.6 s in total) as released |
| sub-12 stepsitting | R3R4 | 3 | 0.581 | 49.88 | 2/3 | 3 exact-zero spans >= 50 samples (0.6 s in total) as released |
| sub-12 stepstanding | L1L2 | 4 | 1.201 | 49.75 | 4/4 | 4 exact-zero spans >= 50 samples (1.2 s in total) as released |
| sub-12 stepstanding | L2L3 | 4 | 1.112 | 49.98 | 3/4 | 4 exact-zero spans >= 50 samples (1.1 s in total) as released |

Summary: 92 spans in 12 channels of 3 recordings; max |value| outside spans 49.75-50.00 µV; 80 of 90 spans not at the file start begin after |value| in [45, 50] µV. Other 13 recordings: 33 of 79 channels exceed 50 µV (max 371 µV).

## Coverage
16 of 16 recordings (all 95 channels, every sample), each compared with its release .mat file.

## Reproduce
```
uv run --no-project --with mne==1.13.2 --with scipy python code/receipts/2026-10-22_zero-spans.py <nm000441 root>
```
Run on 2026-10-22 (Slurm job 13448451) on a clone of `origin/main` `f02e57b` with the annexed recordings and source .mat files fetched from NEMAR (checksums verified against the annex keys).
