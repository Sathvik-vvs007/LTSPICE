"""
EC2L104 - Question 4: Physics Check

Automatically finds the three LTspice text files in the same folder as
this script, even if Windows has added suffixes such as (1) or (3).

Required files (base names):
    Q2 transfer data
    Q4 UA_UB_0
    Q4 mob_100

Install:
    pip install numpy matplotlib

Run:
    python Q4_physics_check.py
"""

from pathlib import Path
import re
import numpy as np
import matplotlib.pyplot as plt

FOLDER = Path(__file__).resolve().parent

NUMBER = re.compile(r"^[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?$")


def find_text_file(base_name):
    """Find a .txt file by base name, allowing Windows duplicate suffixes."""
    candidates = sorted(FOLDER.glob(f"{base_name}*.txt"))

    # Accept exact base name first, then names such as 'name (1).txt'.
    exact = FOLDER / f"{base_name}.txt"
    if exact.exists():
        return exact

    if candidates:
        return candidates[0]

    raise FileNotFoundError(
        f"Could not find '{base_name}.txt' in:\n{FOLDER}\n"
        "Check the file is in the same folder as this Python script."
    )


def read_ltspice_steps(file_path):
    """Read LTspice stepped data for Vds=50m and Vds=1.1."""
    steps = {}
    current_step = None
    x_values, y_values = [], []

    def save_step():
        if current_step is not None and x_values:
            steps[current_step] = (
                np.asarray(x_values, dtype=float),
                np.asarray(y_values, dtype=float),
            )

    with file_path.open("r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue

            if line.lower().startswith("step information:"):
                save_step()
                x_values, y_values = [], []
                low = line.lower()

                if "vds=50m" in low or "vds=0.05" in low:
                    current_step = "50mV"
                elif "vds=1.1" in low:
                    current_step = "1.1V"
                else:
                    current_step = None
                continue

            parts = re.split(r"\s+", line)
            if len(parts) >= 2 and NUMBER.match(parts[0]) and NUMBER.match(parts[1]):
                if current_step is not None:
                    x_values.append(float(parts[0]))
                    y_values.append(float(parts[1]))

    save_step()

    missing = {"50mV", "1.1V"} - set(steps)
    if missing:
        raise ValueError(
            f"{file_path.name} is missing data step(s): {sorted(missing)}. "
            "Expected Vds=50m and Vds=1.1."
        )

    return steps


def main():
    files = {
        "Original (nominal model)": find_text_file("Q2 transfer data"),
        "UA = UB = 0": find_text_file("Q4 UA_UB_0"),
        "VSAT x 100": find_text_file("Q4 mob_100"),
    }

    print("Files found:")
    for label, path in files.items():
        print(f"  {label}: {path.name}")

    datasets = {
        label: read_ltspice_steps(path)
        for label, path in files.items()
    }

    fig, axes = plt.subplots(2, 2, figsize=(13, 9))
    fig.suptitle(
        "Question 4: Physics Check - Transfer Characteristics",
        fontsize=14,
        fontweight="bold",
    )

    panels = [
        ("50mV", axes[0, 0], False, r"$V_{DS}=50$ mV"),
        ("50mV", axes[0, 1], True, r"$V_{DS}=50$ mV"),
        ("1.1V", axes[1, 0], False, r"$V_{DS}=1.1$ V"),
        ("1.1V", axes[1, 1], True, r"$V_{DS}=1.1$ V"),
    ]

    for step, ax, logarithmic, bias_title in panels:
        for label, dataset in datasets.items():
            vg, ids = dataset[step]
            if logarithmic:
                positive = ids > 0
                ax.semilogy(vg[positive], ids[positive],
                            linewidth=2, label=label)
            else:
                ax.plot(vg, ids, linewidth=2, label=label)

        scale = "Logarithmic" if logarithmic else "Linear"
        ax.set_title(f"{bias_title} - {scale} scale")
        ax.set_xlabel(r"Gate voltage, $V_G$ (V)")
        ax.set_ylabel(r"Drain current, $I_D$ (A)")
        ax.grid(True, which="both", linestyle=":", alpha=0.7)
        ax.legend(fontsize=9)

    fig.tight_layout(rect=[0, 0, 1, 0.95])

    output = FOLDER / "Q4_physics_check_overlay.png"
    fig.savefig(output, dpi=300, bbox_inches="tight")
    print(f"\nPlot saved successfully:\n{output}")
    plt.show()


if __name__ == "__main__":
    main()
