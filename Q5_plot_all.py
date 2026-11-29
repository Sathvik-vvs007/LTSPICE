"""
Question 5 - LTspice parametric variation plots
Reads the 84 exported .txt files from Q5_L_high_output.zip and creates:
  - ID-VG plots at VDS = 0.4 V
  - ID-VD plots at VGS = 1.1 V
for all 14 parameter variations.

Requirements:
    pip install numpy pandas matplotlib

Run:
    python Q5_plot_all.py
Keep Q5_L_high_output.zip in the same folder as this script.
"""

from pathlib import Path
from zipfile import ZipFile
import re

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

ZIP_FILE = Path(__file__).with_name("Q5_L_high_output.zip")
OUTPUT_DIR = Path(__file__).with_name("Q5_plots")

# Values are taken from the Question 5 table in the assignment.
PARAMETERS = {
    "VTH0": ("VTH0", ["0.30 V", "0.423 V", "0.55 V"]),
    "toxe": ("TOXE", ["1.5 nm", "1.85 nm", "2.5 nm"]),
    "L": ("L (drawn)", ["55 nm", "65 nm", "100 nm"]),
    "XL": ("XL", ["-35 nm", "-30 nm", "-15 nm"]),
    "Lint": ("LINT", ["2 nm", "5.25 nm", "8 nm"]),
    "W": ("W (drawn)", ["0.5 µm", "1 µm", "2 µm"]),
    "Wint": ("WINT", ["0 nm", "5 nm", "40 nm"]),
    "Ndep": ("NDEP", ["1.5×10¹⁸ cm⁻³", "2.54×10¹⁸ cm⁻³", "4×10¹⁸ cm⁻³"]),
    "Nsd": ("NSD", ["5×10¹⁹ cm⁻³", "2×10²⁰ cm⁻³", "5×10²⁰ cm⁻³"]),
    "XJ": ("XJ", ["10 nm", "19.6 nm", "30 nm"]),
    "Ngate": ("NGATE", ["1×10¹⁹ cm⁻³", "2×10²⁰ cm⁻³", "1×10²¹ cm⁻³"]),
    "U0": ("U0", ["300 cm²/V·s", "491 cm²/V·s", "700 cm²/V·s"]),
    "Vsat": ("VSAT", ["0.8×10⁷ cm/s", "1.24×10⁷ cm/s", "2×10⁷ cm/s"]),
    "rdsw": ("RDSW", ["50 Ω·µm", "165 Ω·µm", "400 Ω·µm"]),
}

LEVELS = ["low", "nominal", "high"]

def find_member(names, parameter_key, level, output=False):
    """Find a file while tolerating the extra dot in Q5_XJ._nominal.txt."""
    suffix = "_output.txt" if output else ".txt"
    expected = f"Q5_{parameter_key}_{level}{suffix}"
    if expected in names:
        return expected

    # XJ nominal was exported with an extra dot in the supplied archive.
    if parameter_key == "XJ" and level == "nominal":
        alternative = f"Q5_XJ._nominal{suffix}"
        if alternative in names:
            return alternative

    # Case-insensitive fallback for harmless filename case differences.
    matches = [n for n in names if Path(n).name.lower() == expected.lower()]
    if matches:
        return matches[0]
    raise FileNotFoundError(f"Missing expected file: {expected}")

def read_xy(zip_file, member):
    """Read two-column LTspice text export (header + tab/space separated data)."""
    with zip_file.open(member) as stream:
        df = pd.read_csv(stream, sep=r"\s+", engine="python")
    if df.shape[1] < 2:
        raise ValueError(f"{member} does not contain two data columns.")
    x = pd.to_numeric(df.iloc[:, 0], errors="coerce")
    y = pd.to_numeric(df.iloc[:, 1], errors="coerce")
    valid = x.notna() & y.notna()
    x = x[valid].to_numpy(dtype=float)
    y = y[valid].to_numpy(dtype=float)
    if len(x) == 0:
        raise ValueError(f"No numeric data found in {member}.")
    return x, y

def main():
    if not ZIP_FILE.exists():
        raise FileNotFoundError(
            f"Cannot find {ZIP_FILE.name}. Put the ZIP file in the same folder as this script."
        )

    OUTPUT_DIR.mkdir(exist_ok=True)
    with ZipFile(ZIP_FILE) as archive:
        names = set(archive.namelist())
        total_plots = 0

        for key, (display_name, value_labels) in PARAMETERS.items():
            fig, axes = plt.subplots(1, 2, figsize=(13, 5.2))
            fig.suptitle(f"Question 5: Effect of {display_name}", fontsize=14)

            for level, value_label in zip(LEVELS, value_labels):
                # Regular files: ID versus VG, at VDS = 0.4 V.
                vg_file = find_member(names, key, level, output=False)
                vg, id_vg = read_xy(archive, vg_file)
                axes[0].plot(vg, id_vg, linewidth=2, label=f"{level}: {value_label}")

                # *_output files: ID versus VD, at VGS = 1.1 V.
                vd_file = find_member(names, key, level, output=True)
                vd, id_vd = read_xy(archive, vd_file)
                axes[1].plot(vd, id_vd, linewidth=2, label=f"{level}: {value_label}")

            axes[0].set_title(r"$I_D$-$V_G$ (at $V_{DS}=0.4$ V)")
            axes[0].set_xlabel(r"$V_G$ (V)")
            axes[0].set_ylabel(r"$I_D$ (A)")
            axes[1].set_title(r"$I_D$-$V_D$ (at $V_{GS}=1.1$ V)")
            axes[1].set_xlabel(r"$V_D$ (V)")
            axes[1].set_ylabel(r"$I_D$ (A)")

            for ax in axes:
                ax.grid(True, which="both", linestyle=":", alpha=0.7)
                ax.legend(fontsize=8)
                ax.ticklabel_format(axis="y", style="sci", scilimits=(0, 0))

            fig.tight_layout()
            safe_key = re.sub(r"[^A-Za-z0-9_-]+", "_", key)
            output_path = OUTPUT_DIR / f"Q5_{safe_key}_plots.png"
            fig.savefig(output_path, dpi=300, bbox_inches="tight")
            plt.close(fig)
            total_plots += 1
            print(f"Saved: {output_path.name}")

    print(f"\nDone. Created {total_plots} figures (two plots per figure) in: {OUTPUT_DIR}")

if __name__ == "__main__":
    main()
