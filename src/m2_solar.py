"""M2: add 5 MW of solar at bus 13 and compare with the baseline."""
import pandas as pd

from common import SOLAR_BUS, build, save

base, solar = build(), build(solar=True)
table = pd.DataFrame({"baseline_pu": base.res_bus.vm_pu, "solar_pu": solar.res_bus.vm_pu})
table["change_pu"] = table.solar_pu - table.baseline_pu

print(table.round(4))
print(f"\nBus {SOLAR_BUS}: {table.baseline_pu[SOLAR_BUS]:.4f} -> {table.solar_pu[SOLAR_BUS]:.4f} pu")
print(f"Slack output: {base.res_ext_grid.p_mw.sum():.2f} -> {solar.res_ext_grid.p_mw.sum():.2f} MW")
save(table, "m2_solar_voltages.csv")
