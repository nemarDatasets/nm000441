"""Exact-zero spans per nm000441 channel, checked against the sourcedata .mat files.

Usage: python 2026-10-22_zero-spans.py <nm000441 root>
"""

import csv
import hashlib
import json
import subprocess
import sys
from pathlib import Path

import mne
import numpy as np
import scipy.io

MIN_SPAN = 50
BOUND = 50.0
NEAR = 45.0


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while chunk := f.read(1 << 24):
            h.update(chunk)
    return h.hexdigest()


def git(root: Path, *args: str) -> str:
    out = subprocess.run(["git", "-C", root, *args], capture_output=True, text=True)
    return out.stdout.strip() if out.returncode == 0 else "n/a"


def annex_sha256(root: Path, path: Path) -> str:
    pointer = git(root, "cat-file", "-p", f"HEAD:{path.relative_to(root).as_posix()}")
    return pointer.rsplit("--", 1)[-1].split(".")[0]


def zero_spans(x: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Start and stop of exact-zero runs of at least MIN_SPAN samples."""
    edges = np.diff(np.r_[0, (x == 0).astype(np.int8), 0])
    starts, stops = np.flatnonzero(edges == 1), np.flatnonzero(edges == -1)
    keep = stops - starts >= MIN_SPAN
    return starts[keep], stops[keep]


def main(root: Path) -> None:
    print(f"mne {mne.__version__}, numpy {np.__version__}, scipy {scipy.__version__}")
    print(f"git HEAD of root: {git(root, 'rev-parse', 'HEAD')}")
    report = json.loads((root / "code/conversion_report.json").read_text())
    scrub = {r["file"]: r for r in report["sourcedata_scrub"]}
    vhdrs = sorted(root.glob("sub-*/ieeg/*_ieeg.vhdr"))
    print(f"{len(vhdrs)} recordings\n")
    print(
        "| BIDS .eeg | sha256 = annex key | source .mat | sha256 = annex key"
        " = conversion_report sourcedata_sha256 | body identical to release |"
    )
    print("|---|---|---|---|---|")
    recs = []
    for vhdr in vhdrs:
        sub, task = vhdr.name.split("_")[:2]
        mat = root / f"sourcedata/bndu/P{int(sub[4:])}_step_{task[9:]}.mat"
        eeg = vhdr.with_suffix(".eeg")
        e_ok = sha256(eeg) == annex_sha256(root, eeg)
        m_sha = sha256(mat)
        m_ok = m_sha == annex_sha256(root, mat) == scrub[mat.name]["sourcedata_sha256"]
        print(
            f"| {eeg.name} | {e_ok} | {mat.name} | {m_ok} | "
            f"{scrub[mat.name]['body_identical']} |"
        )
        raw = mne.io.read_raw_brainvision(vhdr, preload=True, verbose="error")
        # stored float32 value x resolution 1 µV
        x = raw.get_data(units="uV")
        lfp = scipy.io.loadmat(mat, squeeze_me=True, struct_as_record=False)["Data"].LFP
        tsv = vhdr.with_name(vhdr.name.replace("_ieeg.vhdr", "_channels.tsv"))
        with tsv.open(encoding="utf-8") as f:
            desc = {
                r["name"]: r["status_description"]
                for r in csv.DictReader(f, delimiter="\t")
            }
        rec = {"recording": f"{sub} {task[5:]}", "n_ch": len(raw.ch_names), "rows": []}
        for name, v in zip(raw.ch_names, x):
            src = np.asarray(getattr(lfp, name), dtype=np.float64).ravel()
            starts, stops = zero_spans(v)
            s_starts, s_stops = zero_spans(src)
            outside = np.ones(v.size, bool)
            for a, b in zip(starts, stops):
                outside[a:b] = False
            before = np.abs(v[starts[starts > 0] - 1])
            row = {
                "recording": rec["recording"],
                "channel": name,
                "spans": len(starts),
                "zero_s": (stops - starts).sum() / raw.info["sfreq"],
                "same_in_mat": np.array_equal(starts, s_starts)
                and np.array_equal(stops, s_stops),
                "max_outside": np.abs(v[outside]).max(),
                "interior": before.size,
                "after_near": int(((before >= NEAR) & (before <= BOUND)).sum()),
                "desc": desc[name],
            }
            rec["rows"].append(row)
        recs.append(rec)

    print(
        "\n| recording | channels | channels with spans | spans | zero s (sum over"
        " channels) | spans identical in .mat | channels > 50 µV |"
    )
    print("|---|---:|---:|---:|---:|---|---:|")
    for rec in recs:
        rows = rec["rows"]
        print(
            f"| {rec['recording']} | {rec['n_ch']} | {sum(r['spans'] > 0 for r in rows)} | "
            f"{sum(r['spans'] for r in rows)} | {sum(r['zero_s'] for r in rows):.1f} | "
            f"{all(r['same_in_mat'] for r in rows)} | "
            f"{sum(r['max_outside'] > BOUND for r in rows)} |"
        )

    affected = [r for rec in recs for r in rec["rows"] if r["spans"]]
    print(
        f"\nChannels with spans (n = {len(affected)}): max |value| outside spans, and"
        f" spans not at the file start that begin right after |value| in [{NEAR:g},"
        f" {BOUND:g}] µV"
    )
    print(
        "\n| recording | channel | spans | zero s | max abs outside (µV) | after 45-50 µV"
        " / not at start | channels.tsv status_description (main) |"
    )
    print("|---|---|---:|---:|---:|---:|---|")
    for r in affected:
        print(
            f"| {r['recording']} | {r['channel']} | {r['spans']} | {r['zero_s']:.3f} | "
            f"{r['max_outside']:.2f} | {r['after_near']}/{r['interior']} | {r['desc']} |"
        )
    hit = [rec for rec in recs if any(r["spans"] for r in rec["rows"])]
    others = [r for rec in recs if rec not in hit for r in rec["rows"]]
    print(
        f"\nSummary: {sum(r['spans'] for r in affected)} spans in {len(affected)}"
        f" channels of {len(hit)} recordings; max |value| outside spans"
        f" {min(r['max_outside'] for r in affected):.2f}-"
        f"{max(r['max_outside'] for r in affected):.2f} µV;"
        f" {sum(r['after_near'] for r in affected)} of"
        f" {sum(r['interior'] for r in affected)} spans not at the file start begin"
        f" after |value| in [{NEAR:g}, {BOUND:g}] µV. Other {len(recs) - len(hit)}"
        f" recordings: {sum(r['max_outside'] > BOUND for r in others)} of {len(others)}"
        f" channels exceed {BOUND:g} µV (max {max(r['max_outside'] for r in others):.0f}"
        " µV)."
    )


if __name__ == "__main__":
    main(Path(sys.argv[1]))
