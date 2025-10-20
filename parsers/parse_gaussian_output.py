import re, argparse
from pathlib import Path
import pandas as pd

NUM = re.compile(r"[-+]?\d*\.\d+|[-+]?\d+")

def _numbers(s: str):
    return [float(x) for x in NUM.findall(s)]

def parse_gaussian(path: Path):
    text = path.read_text(encoding="utf-8", errors="ignore")

    energy = None
    dipole = None
    homo = lumo = gap = None
    freq1 = freq2 = freq3 = None

    for line in text.splitlines():
        line_stripped = line.strip()

        # Energy (a.u.)
        if "SCF Done:" in line_stripped:
            nums = _numbers(line_stripped)
            if nums:
                energy = nums[0]  # first number after E(...) =

        # Dipole (Debye) – "Tot=   0.4567"
        if "Dipole moment" in line_stripped or "Tot=" in line_stripped:
            if "Tot=" in line:
                try:
                    dipole = float(line.split("Tot=")[1].split()[0])
                except Exception:
                    pass

        # Eigenvalues (take last occupied as HOMO, first virtual as LUMO)
        if line_stripped.lower().startswith("alpha  occ. eigenvalues"):
            occ_vals = _numbers(line_stripped)
            if occ_vals:
                homo = occ_vals[-1]
        if line_stripped.lower().startswith("alpha virt. eigenvalues"):
            virt_vals = _numbers(line_stripped)
            if virt_vals:
                lumo = virt_vals[0]

        # Frequencies --  312.3  1020.5  1505.7
        if line_stripped.startswith("Frequencies --"):
            vals = _numbers(line_stripped)
            if len(vals) >= 1: freq1 = vals[0]
            if len(vals) >= 2: freq2 = vals[1]
            if len(vals) >= 3: freq3 = vals[2]
            # Usually sufficient to read just the first frequencies line

    if homo is not None and lumo is not None:
        gap = lumo - homo

    return {
        "program": "gaussian",
        "file": path.name,
        "energy_au": energy,
        "dipole_debye": dipole,
        "homo_ev": homo,
        "lumo_ev": lumo,
        "gap_ev": gap,
        "freq1_cm-1": freq1,
        "freq2_cm-1": freq2,
        "freq3_cm-1": freq3,
    }

def main():
    ap = argparse.ArgumentParser(description="Parse Gaussian output (.log)")
    ap.add_argument("input", type=Path)
    ap.add_argument("--csv", type=Path, required=True)
    args = ap.parse_args()

    row = parse_gaussian(args.input)
    args.csv.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame([row]).to_csv(args.csv, index=False)
    print(f"Wrote {args.csv}")

if __name__ == "__main__":
    main()
