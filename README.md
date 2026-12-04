[![DOI](https://img.shields.io/badge/DOI-10.82901%2Fnemar.nm000441-blue)](https://doi.org/10.82901/nemar.nm000441)

# STN LFPs from Parkinson's patients during stepping in place

## What this dataset is

BIDS (derivative) iEEG dataset: STN LFPs from Parkinson's patients during stepping in place. This deposit contains 13 participant(s); 16 iEEG recording(s); task(s): stepsitting, stepstanding. Source record: https://data.mrc.ox.ac.uk/data-set/stn-lfps-parkinsons-patients-during-stepping-place.
Local field potentials from the subthalamic nucleus (STN) of 13 patients with Parkinson's disease, recorded a few days after
DBS surgery while the leads were externalised. Patients stepped in place while seated (and three of them also while
standing), synchronising their steps to a walking cartoon man in a looped video. In some blocks a metronome sound marked each
video heel strike (soundOn). Heel strikes were recorded with foot pedals or force plates. The data were first analysed in
Fischer et al. (2018); decoding analyses are in Tan et al. (2018).

THIS IS A DERIVATIVE DATASET. The authors recorded monopolar LFPs at 2048 Hz (TMSi Porti, common reference, ground at the
wrist), built bipolar signals from neighbouring contacts, high-pass filtered them at 1 Hz and released them at 1000 Hz.
Channels with strong artefacts were excluded by the authors, so the number of bipolar channels differs between patients.
The values are repackaged unchanged.


## Citation and contact

Petra Fischer, Peter Brown, Huiling Tan. "STN LFPs from Parkinson's patients during stepping in place". https://data.mrc.ox.ac.uk/data-set/stn-lfps-parkinsons-patients-during-stepping-place. This deposit is a signal-identical BIDS conversion of that release.

## Source
- Fischer P, Brown P, Tan H. "STN LFPs from Parkinson's patients during stepping in place". University of Oxford (MRC Brain
  Network Dynamics Unit data sharing platform), 2019. doi:10.5287/bodleian:M81wpxae8
- Fischer P, Chen CC, Chang YJ, Yeh CH, Pogosyan A, Herz DM, Cheeran B, Green AL, Aziz TZ, Hyam J, Little S, Foltynie T,
  Limousin P, Zrinzo L, Hasegawa H, Samuel M, Ashkan K, Brown P, Tan H (2018). Alternating Modulation of Subthalamic Nucleus
  Beta Oscillations during Stepping. J Neurosci 38(22):5111-5121. doi:10.1523/JNEUROSCI.3596-17.2018
- Tan H, Fischer P, Shah SA, Vidaurre D, Woolrich M, Brown P (2018). Decoding Movement States in Stepping Cycles Based on
  Subthalamic LFPs in Parkinsonian Patients. Conf Proc IEEE Eng Med Biol Soc 2018:1384-1387.
- Funding (record): Medical Research Council (MR/P012272/1, MC_UU_12024/1), Parkinson's UK, The Monument Trust.

## Licence
CC BY-NC-SA 4.0. The sources disagree (checked Oct 2026):
- License.txt inside the released zip (copy in sourcedata/bndu/) is the CC BY-NC-SA 4.0 legal code; its first line reads
  "Attribution-NonCommercial-ShareAlike 4.0 International".
- The archive record that the DOI resolves to (Oxford University Research Archive, doi:10.5287/bodleian:M81wpxae8) states under
  "Terms of use": "Licence: CC Attribution-NonCommercial-ShareAlike (CC BY-NC-SA)"; its DataCite metadata gives the
  rights as "Bespoke licence" with the URI https://creativecommons.org/licenses/by-nc-sa/4.0/legalcode.txt.
- The MRC BNDU data-sharing page of the dataset (https://data.mrc.ox.ac.uk/data-set/stn-lfps-parkinsons-patients-during-stepping-place) states under "Terms":
  "Attribution-ShareAlike 4.0 International (CC BY-SA 4.0)".
We apply CC-BY-NC-SA-4.0, backed by the archive's verbatim `sourcedata/bndu/License.txt` (SHA-256 `9f2cdcf76f541eec5fd87d1a192aff4795c6d0ed787c24626957d7437d31f9fa`) and ORA record metadata (`doi:10.5287/bodleian:M81wpxae8`, URI `https://creativecommons.org/licenses/by-nc-sa/4.0/legalcode.txt`).

## Contents
- 13 patients (`sub-01`..`sub-13` = release P1..P13), 16 recordings, 2.06 h at 1000 Hz:
  `task-stepsitting` for every patient and `task-stepstanding` for sub-11, sub-12 and sub-13.
- Each file is one continuous signal of 148-734 s that covers all stepping blocks (~40 s each) and the pauses between them.
  The release removed outlier heel strikes from the event lists ('gaps between consecutive heel strikes'); the signal itself
  was not cut. The video cues are spaced regularly inside every block, and no discontinuity common to all channels was found.
- Channels: bipolar STN LFPs (type DBS, µV), labelled as released (e.g. L1L2 = left contacts 1 and 2; L1L3, L3L6, R5R6 where
  a contact in between was flat). Release `bestChannels` (highest 20-30 Hz step-related modulation) are marked in
  channels.tsv. Units: Description.txt does not state them; Fischer et al. (2018) report these signals in µV.
- Exact-zero spans of at least 50 samples occur in three recordings: sub-07 stepsitting (63 spans in 5 of 6 channels, 83.1 s
  summed over channels), sub-12 stepsitting (21 spans in 5 of 5 channels, 4.5 s) and sub-12 stepstanding (8 spans in 2 of 5
  channels, 2.3 s); counts and durations per channel are in channels.tsv (status_description). They are identical, span for
  span, in the released .mat files. Outside the spans these 12 channels stay within +/-50 µV (max 49.75-50.00 µV), and 80 of
  the 90 spans not at the file start begin right after a sample of 45-50 µV, while 33 of the 79 channels in the other 13
  recordings exceed 50 µV (up to 371 µV). This suggests the authors set stretches beyond +/-50 µV to zero; the release does
  not document it.
- events.tsv: patient heel strikes (`heel_strike_right/left`) and video heel-strike cues (`video_cue_right/left`), with the
  release's block number, outlier tag (1 = exclude) and soundOn flag. The authors advise against analysing power below 10 Hz
  (more prone to artefacts).
- electrodes.tsv: the contacts used by the bipolar channels, with x, y, z = n/a, hemisphere, target (STN) and lead model.
  No coordinates are released.
- participants.tsv: age, sex, dominant hand, preoperative UPDRS-III OFF/ON, disease duration, main symptom, levodopa
  equivalent dose and lead model from Fischer et al. (2018) Table 1. We matched Table 1 ID n to release file Pn. Three
  checks agree with this: standing recordings exist exactly for IDs 11-13 (marked '+'), octopolar contact labels (5-8) occur
  exactly for the Boston Scientific IDs 3, 4, 8, 10 and 11, and soundOn blocks occur exactly for IDs 3-11 (marked '*').
  The one exception: the P12 standing file has soundOn blocks although Table 1 lists standing as soundOff only.
  Medication: patients took their usual dopaminergic medication; recorded 3-7 days after surgery (paper).

## sourcedata/bndu
Description.txt, License.txt, the two MATLAB scripts and the 16 original .mat files. The only change is the MAT header
'Created on' date (file export, 2019-02), whose day is set to 01. The data bytes are unchanged (checked). SHA-256 of the
original and edited files: code/conversion_report.json.

## Privacy
No names, hospital identifiers or recording dates are in the release.

## Ethics

The study was approved by the local ethics committee and patients gave informed written consent before the recording.

Source (verbatim, Participants, UK cohort): Fischer P et al. (2018), Alternating modulation of subthalamic nucleus beta oscillations during stepping, J Neurosci, doi:10.1523/JNEUROSCI.3596-17.2018 (PMC5977446; the paper cited by the source Description.txt: Fischer et al., JNeurosci, 2018).

## Licence and ethics status (2026-12-02)

- Licence recorded for this deposit: CC-BY-NC-SA-4.0 (matching the open licence stated by the source record).
- Ethics approvals recorded in dataset_description.json: The study was approved by the local ethics committee and patients gave informed written consent before the recording..

## At a glance

- 13 participant(s); task(s): stepsitting, stepstanding (conversion is signal-identical; details in Conversion below).

## Conversion

Converted to BIDS iEEG (`DatasetType`: `derivative`) using Authors' processing, b3w12_convert_stepping.py without altering the underlying signal values. Sidecar sampling frequency: 1000.0 Hz.
