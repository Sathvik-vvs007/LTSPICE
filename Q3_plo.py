
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# Load the LTspice export
file_path = Path(__file__).with_name("Q3 output data.txt")

# Read the four stepped curves
curves = {}
current_vgs = None

with open(file_path, "r") as file:
    for line in file:
        line = line.strip()

        if line.startswith("Step Information:"):
            text = line.lower()

            if "vgs=300m" in text:
                current_vgs = 0.3
            elif "vgs=600m" in text:
                current_vgs = 0.6
            elif "vgs=900m" in text:
                current_vgs = 0.9
            elif "vgs=1.5" in text:
                current_vgs = 1.5

            if current_vgs is not None:
                curves[current_vgs] = {"Vds": [], "Id": []}
            continue

        if current_vgs is None:
            continue

        parts = line.split()
        if len(parts) != 2:
            continue

        try:
            vds, id_current = map(float, parts)
        except ValueError:
            continue

        curves[current_vgs]["Vds"].append(vds)
        curves[current_vgs]["Id"].append(id_current)

# Plot output characteristics
plt.figure(figsize=(8, 5))

for vgs, values in sorted(curves.items()):
    plt.plot(
        values["Vds"],
        np.array(values["Id"]) * 1e6,
        label=f"VGS = {vgs} V"
    )

plt.xlabel("Drain-Source Voltage VDS (V)")
plt.ylabel("Drain Current ID (µA)")
plt.title("NMOS Output Characteristics")
plt.grid(True)
plt.legend()
plt.tight_layout()
plt.savefig("S3_output_characteristics.png", dpi=300)
plt.show()



# Output resistance at VGS = 1.5 V and VDS = 1.0 V
vgs = 1.5
vds = np.array(curves[vgs]["Vds"])
id_current = np.array(curves[vgs]["Id"])

# Numerical output conductance: gds = dID/dVDS
gds = np.gradient(id_current, vds)

# Use the data point nearest VDS = 1.0 V
idx = np.argmin(np.abs(vds - 1.0))

gds_at_1V = gds[idx]
ro_ohms = 1 / gds_at_1V

# Normalize by effective width
weff_um = 0.99
ro_kohm_um = ro_ohms / 1e3 * weff_um

print(f"VDS used: {vds[idx]:.3f} V")
print(f"gds: {gds_at_1V:.6e} S")
print(f"ro: {ro_ohms / 1e3:.3f} kOhm")
print(f"Width-normalized ro: {ro_kohm_um:.3f} kOhm·µm")



