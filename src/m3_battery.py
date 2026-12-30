"""M3: 8 MW battery at bus 8, discharging and charging, without solar."""
import pandas as pd

from common import BATTERY_BUS, build, save

table = pd.DataFrame({
    "baseline_pu": build().res_bus.vm_pu,
    "discharge_pu": build(battery="discharge").res_bus.vm_pu,
    "charge_pu": build(battery="charge").res_bus.vm_pu,
})

print(table.round(4))
row = table.loc[BATTERY_BUS]
print(f"\nBus {BATTERY_BUS} discharging: {row.discharge_pu - row.baseline_pu:+.4f} pu")
print(f"Bus {BATTERY_BUS} charging:    {row.charge_pu - row.baseline_pu:+.4f} pu")
save(table, "m3_battery_voltages.csv")
