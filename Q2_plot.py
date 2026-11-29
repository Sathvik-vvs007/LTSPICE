
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# Find the exported data file in the same folder as this script
file_path = Path(__file__).with_name("Q2 transfer data.txt")

# Separate the two LTspice sweep sections
curves = {}
current_step = None

with open(file_path, "r") as file:
    for line in file:
        line = line.strip()

        if line.startswith("Step Information:"):
            if "50m" in line:
                current_step = "VDS = 50 mV"
                curves[current_step] = {"Vg": [], "Id": []}
            elif "Vds=1.1" in line:
                current_step = "VDS = 1.1 V"
                curves[current_step] = {"Vg": [], "Id": []}
            continue

        if current_step is None or not line:
            continue

        parts = line.split()

        # Skip headers and other non-numeric lines
        if len(parts) != 2:
            continue

        try:
            vg, id_current = map(float, parts)
        except ValueError:
            continue

        curves[current_step]["Vg"].append(vg)
        curves[current_step]["Id"].append(id_current)

# Convert the data into DataFrames
df_50mV = pd.DataFrame(curves["VDS = 50 mV"])
df_1p1V = pd.DataFrame(curves["VDS = 1.1 V"])

# Plot 1: Linear scale
plt.figure(figsize=(8, 5))
plt.plot(df_50mV["Vg"], df_50mV["Id"] * 1e6,
         label="VDS = 50 mV")
plt.plot(df_1p1V["Vg"], df_1p1V["Id"] * 1e6,
         label="VDS = 1.1 V")

plt.xlabel("Gate Voltage Vg (V)")
plt.ylabel("Drain Current Id (µA)")
plt.title("NMOS Transfer Characteristics - Linear Scale")
plt.grid(True)
plt.legend()
plt.tight_layout()
plt.savefig("S2_transfer_linear.png", dpi=300)
plt.show()

# Plot 2: Logarithmic scale
plt.figure(figsize=(8, 5))
plt.semilogy(df_50mV["Vg"], df_50mV["Id"],
             label="VDS = 50 mV")
plt.semilogy(df_1p1V["Vg"], df_1p1V["Id"],
             label="VDS = 1.1 V")

plt.xlabel("Gate Voltage Vg (V)")
plt.ylabel("Drain Current Id (A, log scale)")
plt.title("NMOS Transfer Characteristics - Logarithmic Scale")
plt.grid(True, which="both")
plt.legend()
plt.tight_layout()
plt.savefig("S2_transfer_log.png", dpi=300)
plt.show()

# Print key current values
for name, df in curves.items():
    print(f"\n{name}")
    print(f"IOFF at Vg = 0 V:  {df['Id'][0] * 1e6:.6f} µA")
    print(f"ION at Vg = 1.1 V: {df['Id'][-1] * 1e6:.6f} µA")
