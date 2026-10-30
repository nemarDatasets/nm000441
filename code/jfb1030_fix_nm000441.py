"""jfb1030 licence-evidence fix for the MRC BNDU STN datasets nm000440 / nm000441 (external review by J. Gadonneix, Oct 2026).
Idempotent; run from the dataset root: python code/jfb1030_fix_<nm>.py
The licence stays CC-BY-NC-SA-4.0 (dataset_description.json unchanged). The README 'Licence' paragraph is replaced by one that
quotes every source checked in Oct 2026 (the earlier text called the BY-SA page the 'Cambium record page', but the archive record
itself says BY-NC-SA); the converter's README template gets the same text. Evidence copies: S5-G2 licence/ (HTML of both pages).
"""
import os, sys

ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), ".."))
os.chdir(ROOT)
NM, DOI, MRCURL, CONV = "nm000441", "10.5287/bodleian:M81wpxae8", "https://data.mrc.ox.ac.uk/data-set/stn-lfps-parkinsons-patients-during-stepping-place", "code/b3w12_convert_stepping.py"
changed = []
OLD = """CC BY-NC-SA 4.0. The Cambium record page and its download form state CC BY-SA 4.0, but the License.txt inside the released zip
is the CC BY-NC-SA 4.0 legal code. We apply the more restrictive of the two (BY-NC-SA). The release's License.txt is in
sourcedata/bndu/.
"""
NEW = f"""CC BY-NC-SA 4.0. The sources disagree (checked Oct 2026):
- License.txt inside the released zip (copy in sourcedata/bndu/) is the CC BY-NC-SA 4.0 legal code; its first line reads
  "Attribution-NonCommercial-ShareAlike 4.0 International".
- The archive record that the DOI resolves to (Oxford University Research Archive, doi:{DOI}) states under
  "Terms of use": "Licence: CC Attribution-NonCommercial-ShareAlike (CC BY-NC-SA)"; its DataCite metadata gives the
  rights as "Bespoke licence" with the URI https://creativecommons.org/licenses/by-nc-sa/4.0/legalcode.txt.
- The MRC BNDU data-sharing page of the dataset ({MRCURL}) states under "Terms":
  "Attribution-ShareAlike 4.0 International (CC BY-SA 4.0)".
We apply CC BY-NC-SA 4.0, the licence of the released files and of the archive record (and the more restrictive one: no
commercial use). Only the data owners can reconcile the MRC BNDU page with it.
"""
rd = open("README", encoding="utf-8").read()
if NEW not in rd:
    assert OLD in rd, "README licence anchor not found"
    open("README", "w", encoding="utf-8").write(rd.replace(OLD, NEW, 1)); changed.append("README")
src = open(CONV, encoding="utf-8").read()
if NEW not in src:
    assert OLD in src, "converter licence anchor not found"
    open(CONV, "w", encoding="utf-8").write(src.replace(OLD, NEW, 1)); changed.append(CONV)
ch = open("CHANGES", encoding="utf-8").read()
bullet = ("  - (Oct 2026, external review by J. Gadonneix) README 'Licence': quotes the three sources (zip License.txt and the ORA archive "
          "record/DataCite: CC BY-NC-SA 4.0; MRC BNDU data-sharing page: CC BY-SA 4.0); the earlier text attributed BY-SA to the archive record. "
          f"Licence unchanged (CC-BY-NC-SA-4.0); converter README template aligned (code/jfb1030_fix_{NM}.py).")
if bullet not in ch:
    lines = ch.split("\n"); i = 1
    while i < len(lines) and lines[i].startswith("  "):
        i += 1
    lines.insert(i, bullet); open("CHANGES", "w", encoding="utf-8").write("\n".join(lines)); changed.append("CHANGES")
print("changed:", changed if changed else "nothing (already applied)")
