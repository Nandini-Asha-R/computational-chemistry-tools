import re, argparse
from pathlib import Path
import pandas as pd

def parse_orca(path: Path):
    text = path.read_text(encoding="utf-8", errors="ignore")
    energy = re.search(r"TOTAL SCF ENERGY\s*:\s*([-\d\.]+)", text)
    energy = float(energy.group(1)) if energy else None
    dip    = re.search(r"Total Dipole Moment\s*:\s*([-\d\.]+)", text)
    dip    = float(dip.group(1)) if dip else None
    homo = lumo = gap = None
    for line in text.splitlines():
        if "HOMO" in line:
            try: homo = float(line.split()[2])
            except: pass
        if "LUMO" in line:
            try: lumo = float(line.split()[2])
            except: pass
    if homo is not None and lumo is not None:
        gap = lumo - homo
    # frequencies
    freqs = [None,None,None]
    if "VIBRATIONAL FREQUENCIES" in text:
        block = text.split("VIBRATIONAL FREQUENCIES",1)[1].strip().splitlines()
        if block:
            try: freqs = [float(x) for x in block[0].split()[:3]]
            except: pass
    return {
        "program":"orca","file":path.name,"energy_au":energy,"dipole_debye":dip,
        "homo_ev":homo,"lumo_ev":lumo,"gap_ev":gap,
        "freq1_cm-1":freqs[0],"freq2_cm-1":freqs[1],"freq3_cm-1":freqs[2]
    }

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input", type=Path)
    ap.add_argument("--csv", type=Path, required=True)
    args = ap.parse_args()
    row = parse_orca(args.input)
    args.csv.parent.mkdir(parents=True, exist_ok=True)
    import pandas as pd
    pd.DataFrame([row]).to_csv(args.csv, index=False)
    print(f"Wrote {args.csv}")

if __name__ == "__main__":
    main()
