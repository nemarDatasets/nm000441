"""d3-mrc-stepping (Oxford MRC BNDU / Cambium doi:10.5287/bodleian:M81wpxae8; Fischer, Brown, Tan) -> iEEG-BIDS DERIVATIVE.

Release (probe Job ieeg-b3w12-jsst-probe2-1008070908): 16 MAT v5 files P<n>_step_<sitting|standing>.mat, struct Data with
LFP.samplingRate=1000 and bipolar STN LFP vectors (L1L2 ...; 2-10 per file), bestChannels, evts.steps / evts.cuesVideoSteps
(times s, right, outlier, blockNr, soundOn). Description.txt: '1 Hz high-pass filtered', bipolar from monopolar contacts,
outliers 'mostly removed after visual inspection (resulting in gaps between consecutive heel strikes)' or tagged.
Fischer et al. 2018 (J Neurosci 38:5111): TMSi Porti at 2048 Hz, common average reference -> released at 1000 Hz.
=> filtered, re-referenced, resampled: DERIVATIVE. Signals are one vector per file (148-734 s); video cue times run
regularly through each ~40 s block across the whole file (no common-mode discontinuity), i.e. the gaps are removed heel-strike
events, not cut-out signal. Some channels contain exact-zero spans (P7, P12), reported per channel.
Units: not in Description.txt; Fischer et al. report these signals in µV -> µV.
Participants: Fischer et al. 2018 Table 1 IDs 1-13 = files P1-P13 (standing files exist exactly for the IDs marked '+',
octopolar contact labels exactly for the Boston Scientific IDs 3, 4, 8, 10, 11, soundOn blocks exactly for IDs 3-11 marked '*').
Usage: python b3w12_convert_stepping.py <work_dir> <bids_root>
"""
import glob, json, os, re, shutil, sys
import numpy as np
import scipy.io as sio

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from b3w3_common import wjson, write_vhdr, wtsv, scrub_mat_header, sha256_file  # noqa: E402

W, OUT = sys.argv[1], sys.argv[2]
XD = os.path.join(W, "extracted", "STN_LFPs_Stepping", "STN_LFPs_Stepping")
SRC = sorted(glob.glob(os.path.join(XD, "P*_step_*.mat")), key=lambda p: (int(re.search(r"P(\d+)_", p).group(1)), p))
assert len(SRC) == 16, SRC
# Fischer et al. 2018, Table 1 (UK cohort; IDs 1-13): age, sex, dominant hand, UPDRS-III OFF/ON (preoperative), disease duration,
# main symptom, levodopa equivalent dose, DBS lead
T1 = {1: (62, "M", "R", 27, 4, 12, "FOG", 955, "Medtronic 3389"),
      2: (60, "M", "R", 52, 30, 8, "FOG", 1282, "Medtronic 3389"),
      3: (59, "M", "R", 53, 18, 7, "Tremor, bradykinesia, dyskinesia", 1195, "Boston Scientific DB-2202"),
      4: (64, "F", "R", 66, 36, 16, "Rigidity, tremor, FOG", 1628, "Boston Scientific DB-2202"),
      5: (59, "M", "R", 36, 8, 14, "Fluctuations, tremor", 1062, "Medtronic 3389"),
      6: (56, "M", "L", 42, 26, 7, "Fluctuations, dyskinesia", 1365, "Medtronic 3389"),
      7: (62, "M", "R", 59, 15, 12, "Tremor, rigidity, dyskinesia, mild FOG", 1000, "Medtronic 3389"),
      8: (71, "M", "R", 36, 18, 15, "Tremor, FOG", 785, "Boston Scientific DB-2201"),
      9: (61, "M", "R", 33, 11, 9, "Rigidity", 1293, "Medtronic 3389"),
      10: (57, "M", "R", 49, 18, 12, "Tremor, FOG", 1881, "Boston Scientific DB-2201"),
      11: (59, "M", "R", 28, 8, 10, "Tremor, mild FOG", 1010, "Boston Scientific DB-2201"),
      12: (59, "M", "R", 23, 6, 22, "Fluctuations, mild FOG", 1658, "Medtronic 3389"),
      13: (65, "M", "R", 16, 8, 8, "Tremor", 1434, "Medtronic 3389")}


def zero_spans(x, minlen=50):
    z = np.concatenate([[0], (x == 0).astype(np.int8), [0]])
    d = np.diff(z)
    s, e = np.where(d == 1)[0], np.where(d == -1)[0]
    k = (e - s) >= minlen
    return list(zip(s[k].tolist(), (e - s)[k].tolist()))


rep = {"recordings": []}
os.makedirs(OUT, exist_ok=True)
SD = os.path.join(OUT, "sourcedata", "bndu")
os.makedirs(SD, exist_ok=True)
scrub = []
contacts = {}
for fn in SRC:
    m = re.search(r"P(\d+)_step_(sitting|standing)\.mat$", fn)
    pn, posture = int(m.group(1)), m.group(2)
    sub = "sub-%02d" % pn
    task = "step" + posture  # stepsitting / stepstanding
    M = sio.loadmat(fn, squeeze_me=True, struct_as_record=False)
    Dt = M["Data"]
    L = Dt.LFP
    fs = float(L.samplingRate)
    names = [n for n in L._fieldnames if n != "samplingRate"]
    X = np.vstack([np.asarray(getattr(L, n), dtype=np.float64).ravel() for n in names])
    best = [str(b) for b in np.atleast_1d(Dt.bestChannels)]
    stem = f"{sub}_task-{task}"
    D = os.path.join(OUT, sub, "ieeg")
    os.makedirs(D, exist_ok=True)
    np.ascontiguousarray(X.T.astype("<f4")).tofile(os.path.join(D, stem + "_ieeg.eeg"))
    write_vhdr(os.path.join(D, stem + "_ieeg"), len(names), fs, names, ["µV"] * len(names),
               comment="b3w12_convert_stepping.py: Data.LFP of %s, values unchanged as float32 µV" % os.path.basename(fn))
    back = np.fromfile(os.path.join(D, stem + "_ieeg.eeg"), dtype="<f4").reshape(-1, len(names)).T.astype(np.float64)
    rel = np.max(np.abs(back - X), axis=1) / np.maximum(np.max(np.abs(X), axis=1), 1e-30)
    rt = back.shape == X.shape and bool(np.all(rel < 1e-6))
    rows, zinfo = [], {}
    for i, n in enumerate(names):
        a, b = re.fullmatch(r"([LR]\d)([LR]\d)", n).groups()
        zs = zero_spans(X[i])
        zinfo[n] = dict(n=len(zs), total_s=round(sum(l for _, l in zs) / fs, 3))
        sd = "n/a"
        if zs:
            sd = "%d exact-zero spans >= 50 samples (%.1f s in total) as released" % (len(zs), zinfo[n]["total_s"])
        desc = "STN LFP bipolar %s-%s (%s hemisphere), computed by the authors from monopolar contacts" % (a, b, "left" if n[0] == "L" else "right")
        if n in best:
            desc += "; release bestChannels (highest 20-30 Hz step-related modulation)"
        rows.append([n, "DBS", "µV", 1.0, "n/a", fs, "left STN" if n[0] == "L" else "right STN", "good", sd, desc])
        for c in (a, b):
            contacts.setdefault(sub, set()).add(c)
    wtsv(os.path.join(D, stem + "_channels.tsv"), ["name", "type", "units", "low_cutoff", "high_cutoff", "sampling_frequency", "group", "status", "status_description", "description"], rows)
    ev = []
    for key, lab in (("steps", "heel_strike"), ("cuesVideoSteps", "video_cue")):
        e = getattr(Dt.evts, key)
        t = np.atleast_1d(np.asarray(e.times, dtype=float))
        r = np.atleast_1d(np.asarray(e.right)).astype(int)
        o = np.atleast_1d(np.asarray(e.outlier)).astype(int)
        bl = np.atleast_1d(np.asarray(e.blockNr, dtype=float))
        so = np.atleast_1d(np.asarray(e.soundOn)).astype(int) if hasattr(e, "soundOn") else None
        for k in range(t.size):
            ev.append([round(float(t[k]), 6), 0.0, "%s_%s" % (lab, "right" if r[k] else "left"), int(round(t[k] * fs)),
                       "n/a" if np.isnan(bl[k]) else int(bl[k]), int(o[k]), int(so[k]) if so is not None else "n/a"])
    ev.sort(key=lambda x: (x[0], x[2]))
    wtsv(os.path.join(D, stem + "_events.tsv"), ["onset", "duration", "trial_type", "sample", "block", "outlier", "sound_on"], ev)
    dur = X.shape[1] / fs
    wjson(os.path.join(D, stem + "_ieeg.json"), {
        "TaskName": task,
        "TaskDescription": ("Stepping in place while %s, synchronised to the heel strikes of a walking cartoon man shown in a looped video "
                            "(one right and one left step per 2 s cycle), in repeated blocks of ~40 s; in soundOn blocks a metronome sound marked each "
                            "video heel strike (Description.txt; Fischer et al. 2018)." % ("seated" if posture == "sitting" else "standing")),
        "Instructions": "Step onto the left and right plates with the left and right foot in synchrony with the footsteps of the man in the video, as precisely as possible.",
        "SamplingFrequency": fs, "PowerLineFrequency": 50,
        "SoftwareFilters": {"HighPass": {"CutoffHz": 1, "Description": "1 Hz high-pass by the authors (Description.txt)"},
                            "Rereferencing": {"Description": "bipolar: difference of neighbouring monopolar contacts (non-neighbouring where a contact was flat)"},
                            "Resampling": {"Description": "recorded at 2048 Hz (Fischer et al. 2018), released at 1000 Hz"}},
        "HardwareFilters": "n/a",
        "iEEGReference": "bipolar (neighbouring contacts of the same lead); monopolar recordings used a common reference (Cambium record), 'common average reference' in Fischer et al. 2018",
        "iEEGGround": "wrist (Cambium record)",
        "Manufacturer": "TMS International", "ManufacturersModelName": "Porti",
        "ElectrodeManufacturer": "Medtronic" if "Medtronic" in T1[pn][8] else "Boston Scientific",
        "ElectrodeManufacturersModelName": T1[pn][8].replace("Medtronic ", "").replace("Boston Scientific ", ""),
        "iEEGPlacementScheme": "bilateral STN DBS leads, externalised 3-7 days after surgery",
        "RecordingType": "continuous", "RecordingDuration": round(dur, 3),
        "DBSChannelCount": len(names), "ECOGChannelCount": 0, "SEEGChannelCount": 0, "EEGChannelCount": 0,
        "ElectricalStimulation": False,
    })
    rep["recordings"].append(dict(src=os.path.basename(fn), sub=sub, task=task, n_ch=len(names), labels=names, best=best, sfreq=fs, n_samples=int(X.shape[1]),
                                  duration_s=dur, n_steps=sum(1 for x in ev if x[2].startswith("heel")), n_cues=sum(1 for x in ev if x[2].startswith("video")),
                                  zero_spans=zinfo, max_rel_err=float(rel.max()), roundtrip_ok=rt))
    print(stem, len(names), X.shape[1], "ev", len(ev), "rt", rt, flush=True)
    dst = os.path.join(SD, os.path.basename(fn))
    b = open(fn, "rb").read()
    nb, ch = scrub_mat_header(b)
    open(dst, "wb").write(nb)
    scrub.append(dict(file=os.path.basename(fn), header_changed=ch, old_header=b[:116].decode("latin1").strip(), new_header=nb[:116].decode("latin1").strip(),
                      body_identical=b[116:] == nb[116:], src_sha256=sha256_file(fn), sourcedata_sha256=sha256_file(dst)))
for t in ("Description.txt", "License.txt", "getTrialsMatrix.m", "plot_beta_power.m"):
    shutil.copy(os.path.join(XD, t), os.path.join(SD, t))
rep["sourcedata_scrub"] = scrub
subs = sorted({r["sub"] for r in rep["recordings"]})
# per-subject electrodes / coordsystem (subject-level, no session)
for sub in subs:
    pn = int(sub[4:])
    D = os.path.join(OUT, sub, "ieeg")
    con = sorted(contacts[sub], key=lambda c: (c[0], int(c[1:])))
    man, mod = T1[pn][8].split(" ", 1) if T1[pn][8].startswith("Medtronic") else ("Boston Scientific", T1[pn][8].split()[-1])
    wtsv(os.path.join(D, f"{sub}_space-Other_electrodes.tsv"), ["name", "x", "y", "z", "size", "group", "hemisphere", "region_stated", "manufacturer", "model"],
         [[c, "n/a", "n/a", "n/a", "n/a", "left STN" if c[0] == "L" else "right STN", c[0], "subthalamic nucleus (DBS target stated in the record and paper; not localised)", man, mod] for c in con])
    wjson(os.path.join(D, f"{sub}_space-Other_electrodes.json"), {"SpatialReference": "none: no electrode coordinates are included in the source release (x, y, z = n/a)", 
        "hemisphere": {"Description": "Hemisphere of the lead (L/R from the release channel names)"},
        "region_stated": {"Description": "Target nucleus stated by the source; no coordinates are released"},
        "manufacturer": {"Description": "Lead manufacturer, Fischer et al. 2018 Table 1"}, "model": {"Description": "Lead model, Fischer et al. 2018 Table 1"}})
    wjson(os.path.join(D, f"{sub}_space-Other_coordsystem.json"), {"iEEGCoordinateSystem": "Other", "iEEGCoordinateUnits": "n/a",
                                                                  "iEEGCoordinateSystemDescription": "No contact coordinates are released. Contacts named as in the release bipolar labels (1-4 for quadripolar, 1-8 for octopolar leads); listed with x, y, z = n/a."})
    wtsv(os.path.join(OUT, sub, f"{sub}_scans.tsv"), ["filename", "acq_time"],
         sorted([[f"ieeg/{r['sub']}_task-{r['task']}_ieeg.vhdr", "n/a"] for r in rep["recordings"] if r["sub"] == sub]))
P = []
for sub in subs:
    pn = int(sub[4:])
    a = T1[pn]
    P.append([sub, "P%d" % pn, a[0], a[1], a[2], "Parkinson's disease", a[3], a[4], a[5], a[6], a[7], a[8]])
wtsv(os.path.join(OUT, "participants.tsv"), ["participant_id", "source_id", "age", "sex", "handedness", "diagnosis", "updrs3_off", "updrs3_on",
                                             "disease_duration", "main_symptom", "ledd", "dbs_lead"], P)
wjson(os.path.join(OUT, "participants.json"), {
    "source_id": {"Description": "Patient id in the release file names (P<n>) = ID in Fischer et al. 2018 Table 1"},
    "age": {"Description": "Age (Fischer et al. 2018 Table 1)", "Units": "year"},
    "sex": {"Description": "Sex (Table 1)", "Levels": {"M": "male", "F": "female"}},
    "handedness": {"Description": "Dominant hand (Table 1)", "Levels": {"R": "right", "L": "left"}},
    "diagnosis": {"Description": "Parkinson's disease (record)"},
    "updrs3_off": {"Description": "UPDRS-III OFF levodopa, obtained preoperatively, not at the recording (Table 1)"},
    "updrs3_on": {"Description": "UPDRS-III ON levodopa, obtained preoperatively (Table 1)"},
    "disease_duration": {"Description": "Disease duration (Table 1)", "Units": "year"},
    "main_symptom": {"Description": "Main symptom (Table 1; FOG = freezing of gait)"},
    "ledd": {"Description": "Levodopa equivalent dose (Table 1; Tomlinson et al. 2010)", "Units": "mg/day"},
    "dbs_lead": {"Description": "DBS lead model (Table 1)"}})
evj = {"trial_type": {"Description": "Event type", "Levels": {
    "heel_strike_right": "patient's right heel strike (Data.evts.steps, right=1; foot pedals or force plates)",
    "heel_strike_left": "patient's left heel strike (Data.evts.steps, right=0)",
    "video_cue_right": "right heel strike of the cartoon man in the video (Data.evts.cuesVideoSteps, right=1; light-sensor trigger)",
    "video_cue_left": "left heel strike of the cartoon man in the video (Data.evts.cuesVideoSteps, right=0)"}},
    "sample": {"Description": "round(onset x 1000), 0-based"},
    "block": {"Description": "Data.evts.*.blockNr: stepping block (~40 s each); n/a where the release has NaN"},
    "outlier": {"Description": "Data.evts.*.outlier: 1 = exclude (coincides with artefacts), as tagged by the authors", "Levels": {"0": "keep", "1": "outlier"}},
    "sound_on": {"Description": "Data.evts.steps.soundOn: 1 = metronome sound with each video heel strike; n/a for video cues", "Levels": {"0": "sound off", "1": "sound on"}}}
for task in sorted({r["task"] for r in rep["recordings"]}):
    wjson(os.path.join(OUT, f"task-{task}_events.json"), evj)
os.makedirs(os.path.join(OUT, "code"), exist_ok=True)
for fn in (os.path.abspath(__file__), os.path.join(os.path.dirname(os.path.abspath(__file__)), "b3w3_common.py")):
    shutil.copy(fn, os.path.join(OUT, "code", os.path.basename(fn)))
json.dump(rep, open(os.path.join(OUT, "code", "conversion_report.json"), "w"), indent=1)
hrs = sum(r["duration_s"] for r in rep["recordings"]) / 3600
DOI = "10.5287/bodleian:M81wpxae8"
URL = "https://data.mrc.ox.ac.uk/data-set/stn-lfps-parkinsons-patients-during-stepping-place"
wjson(os.path.join(OUT, "dataset_description.json"), {
    "Name": "STN LFPs from Parkinson's disease patients during stepping in place (Fischer et al. 2018; derivative, bipolar, 1000 Hz)",
    "BIDSVersion": "1.10.0", "DatasetType": "derivative", "License": "CC-BY-NC-SA-4.0",
    "Authors": ["Petra Fischer", "Peter Brown", "Huiling Tan"],
    "Acknowledgements": "Data collected and shared by the MRC Brain Network Dynamics Unit, University of Oxford (Tan Group).",
    "HowToAcknowledge": "Cite the dataset (Fischer P, Brown P, Tan H. University of Oxford, 2019, doi:10.5287/bodleian:M81wpxae8) and Fischer P, et al. (2018) Alternating Modulation of Subthalamic Nucleus Beta Oscillations during Stepping. J Neurosci 38(22):5111-5121, doi:10.1523/JNEUROSCI.3596-17.2018.",
    "Funding": ["Medical Research Council (MR/P012272/1, MC_UU_12024/1)", "Parkinson's UK", "The Monument Trust"],
    "ReferencesAndLinks": ["https://doi.org/" + DOI, "https://doi.org/10.1523/JNEUROSCI.3596-17.2018",
                           "Tan H, Fischer P, Shah SA, Vidaurre D, Woolrich M, Brown P (2018). Decoding Movement States in Stepping Cycles Based on Subthalamic LFPs in Parkinsonian Patients. Conf Proc IEEE Eng Med Biol Soc 2018:1384-1387.", URL],
    "Keywords": ["subthalamic nucleus", "local field potential", "beta oscillations", "stepping", "gait", "Parkinson's disease", "deep brain stimulation"],
    "SourceDatasets": [{"DOI": "doi:" + DOI, "URL": URL, "Version": "2019 release (STN_LFPs_Stepping.zip)"}],
    "GeneratedBy": [{"Name": "Authors' processing", "Description": "TMSi Porti monopolar recordings at 2048 Hz re-referenced to bipolar neighbouring-contact pairs, 1 Hz high-pass filtered and released at 1000 Hz; artefact-contaminated bipolar channels excluded; outlier steps removed or tagged (Description.txt; Fischer et al. 2018)."},
                    {"Name": "b3w12_convert_stepping.py", "Description": "Repackaging to BrainVision float32 µV with values unchanged; heel-strike and video-cue events with block, outlier and soundOn columns; code in code/."}],
})
nzs = sorted({r["sub"] for r in rep["recordings"] if any(v["n"] for v in r["zero_spans"].values())})
open(os.path.join(OUT, "README"), "w").write(f"""# STN LFPs from Parkinson's disease patients during stepping in place (Fischer et al. 2018) - DERIVATIVE

Local field potentials from the subthalamic nucleus (STN) of 13 patients with Parkinson's disease, recorded a few days after
DBS surgery while the leads were externalised. Patients stepped in place while seated (and three of them also while
standing), synchronising their steps to a walking cartoon man in a looped video. In some blocks a metronome sound marked each
video heel strike (soundOn). Heel strikes were recorded with foot pedals or force plates. The data were first analysed in
Fischer et al. (2018); decoding analyses are in Tan et al. (2018).

THIS IS A DERIVATIVE DATASET. The authors recorded monopolar LFPs at 2048 Hz (TMSi Porti, common reference, ground at the
wrist), built bipolar signals from neighbouring contacts, high-pass filtered them at 1 Hz and released them at 1000 Hz.
Channels with strong artefacts were excluded by the authors, so the number of bipolar channels differs between patients.
The values are repackaged unchanged.

## Source
- Fischer P, Brown P, Tan H. "STN LFPs from Parkinson's patients during stepping in place". University of Oxford (MRC Brain
  Network Dynamics Unit data sharing platform), 2019. doi:{DOI}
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
We apply CC BY-NC-SA 4.0, the licence of the released files and of the archive record (and the more restrictive one: no
commercial use). Only the data owners can reconcile the MRC BNDU page with it.

## Contents
- {len(subs)} patients (`sub-01`..`sub-13` = release P1..P13), {len(rep['recordings'])} recordings, {hrs:.2f} h at 1000 Hz:
  `task-stepsitting` for every patient and `task-stepstanding` for sub-11, sub-12 and sub-13.
- Each file is one continuous signal of 148-734 s that covers all stepping blocks (~40 s each) and the pauses between them.
  The release removed outlier heel strikes from the event lists ('gaps between consecutive heel strikes'); the signal itself
  was not cut. The video cues are spaced regularly inside every block, and no discontinuity common to all channels was found.
- Channels: bipolar STN LFPs (type DBS, µV), labelled as released (e.g. L1L2 = left contacts 1 and 2; L1L3, L3L6, R5R6 where
  a contact in between was flat). Release `bestChannels` (highest 20-30 Hz step-related modulation) are marked in
  channels.tsv. Units: Description.txt does not state them; Fischer et al. (2018) report these signals in µV.
- Exact-zero spans of at least 50 samples, as released (probably artefact handling by the authors), occur in {', '.join(nzs) or 'no recording'};
  counts and durations per channel are in channels.tsv (status_description). The affected channels also have values bounded
  at about +/-50 µV.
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
""")
open(os.path.join(OUT, "CHANGES"), "w").write("1.0.0 2026-10-08\n  - Repackaging of Cambium doi:10.5287/bodleian:M81wpxae8 (derivative) for NEMAR.\n")
open(os.path.join(OUT, ".bidsignore"), "w").write("code/\n")
print(json.dumps({"recordings": len(rep["recordings"]), "subjects": len(subs), "hours": hrs, "rt_all": all(r["roundtrip_ok"] for r in rep["recordings"]),
                  "scrub_ok": all(s["body_identical"] for s in scrub), "zero_span_subs": nzs}))
print("CONVERT_DONE")
