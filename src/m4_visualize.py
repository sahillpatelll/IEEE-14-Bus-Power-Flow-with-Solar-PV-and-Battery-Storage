"""M4: voltage profile across all buses for the four scenarios."""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from common import BATTERY_BUS, FIGURES, SOLAR_BUS, build

scenarios = [
    ("Baseline", "o-", build()),
    (f"+ Solar (bus {SOLAR_BUS})", "s-", build(solar=True)),
    (f"+ Solar + Battery DISCHARGE (bus {BATTERY_BUS})", "^-", build(solar=True, battery="discharge")),
    (f"+ Solar + Battery CHARGE (bus {BATTERY_BUS})", "v-", build(solar=True, battery="charge")),
]

plt.figure(figsize=(10, 6))
for label, style, net in scenarios:
    plt.plot(net.res_bus.index, net.res_bus.vm_pu, style, label=label)
    print(f"{label:<42} slack = {net.res_ext_grid.p_mw.sum():.2f} MW")

plt.axhline(1.05, color="red", ls="--", lw=1, label="limits (0.95-1.05)")
plt.axhline(0.95, color="red", ls="--", lw=1)
plt.xlabel("Bus number (pandapower, 0-13)")
plt.ylabel("Voltage (pu)")
plt.title("IEEE 14-Bus Voltage Profile: Solar + Battery Scenarios")
plt.xticks(range(14))
plt.grid(True, alpha=0.3)
plt.legend()
plt.tight_layout()

FIGURES.mkdir(exist_ok=True)
plt.savefig(FIGURES / "voltage_profile.png", dpi=130)
print("Saved figures/voltage_profile.png")
