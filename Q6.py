"""
Q6 - Approximate TCAD-SPICE matching.

Put these four two-column exports beside this script:
  tcad_id_vg.csv, spice_id_vg.csv
  tcad_id_vd.csv, spice_id_vd.csv

Column 1: swept voltage (V). Column 2: drain current ID (A).
CSV, tab, and whitespace-separated files are accepted.
Header/non-numeric lines are ignored.

Install: pip install numpy matplotlib
Run: python Q6_approximate_match.py
"""

from pathlib import Path
import re
import csv
import numpy as np
import matplotlib.pyplot as plt

FOLDER = Path(__file__).resolve().parent
FILES = {
    "tcad_vg": FOLDER / "tcad_id_vg.csv",
    "spice_vg": FOLDER / "spice_id_vg.csv",
    "tcad_vd": FOLDER / "tcad_id_vd.csv",
    "spice_vd": FOLDER / "spice_id_vd.csv",
}
NUMBER = re.compile(r"^[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?$")

# Fill in the actual values after tuning nfit in LTspice.
PARAMETER_ROWS = [
    ["nfit", "ENTER_PTM_VALUE", "ENTER_TUNED_VALUE"],
]


def read_xy(path):
    if not path.exists():
        raise FileNotFoundError(
            f"Missing {path.name}. Put all four data files beside this script."
        )
    xs, ys = [], []
    with path.open("r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            parts = re.split(r"[\s,;]+", line.strip())
            if len(parts) >= 2 and NUMBER.fullmatch(parts[0]) and NUMBER.fullmatch(parts[1]):
                xs.append(float(parts[0]))
                ys.append(float(parts[1]))
    if len(xs) < 2:
        raise ValueError(f"{path.name} needs at least two numeric voltage/current rows.")
    order = np.argsort(xs)
    return np.asarray(xs)[order], np.asarray(ys)[order]


def overlay(ax, tcad, spice, xlabel, title):
    ax.plot(tcad[0], tcad[1], "o", markersize=4, linestyle="None",
            label="TCAD (markers)")
    ax.plot(spice[0], spice[1], "-", linewidth=2, label="SPICE (line)")
    ax.set_xlabel(xlabel)
    ax.set_ylabel(r"Drain current, $I_D$ (A)")
    ax.set_title(title)
    ax.grid(True, linestyle=":", alpha=0.7)
    ax.legend()


def main():
    tcad_vg = read_xy(FILES["tcad_vg"])
    spice_vg = read_xy(FILES["spice_vg"])
    tcad_vd = read_xy(FILES["tcad_vd"])
    spice_vd = read_xy(FILES["spice_vd"])

    # Linear axes, as required by the assignment.
    fig, axes = plt.subplots(1, 2, figsize=(12, 5))
    overlay(
        axes[0], tcad_vg, spice_vg,
        r"Gate voltage, $V_G$ (V)",
        r"$I_D$-$V_G$ at $V_{DS}=0.4$ V",
    )
    overlay(
        axes[1], tcad_vd, spice_vd,
        r"Drain voltage, $V_D$ (V)",
        r"$I_D$-$V_D$ at $V_{GS}=0.9$ V",
    )
    fig.suptitle("Q6: Approximate TCAD-SPICE Matching")
    fig.tight_layout()

    image_path = FOLDER / "Q6_TCAD_SPICE_overlay.png"
    fig.savefig(image_path, dpi=300, bbox_inches="tight")
    print(f"Saved overlay: {image_path}")

    table_path = FOLDER / "Q6_parameter_comparison.csv"
    with table_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["Parameter", "PTM value", "Your tuned value"])
        writer.writerows(PARAMETER_ROWS)
    print(f"Saved parameter table template: {table_path}")
    plt.show()


if __name__ == "__main__":
    main()
