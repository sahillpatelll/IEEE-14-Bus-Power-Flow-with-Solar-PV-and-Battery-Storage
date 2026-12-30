"""M1: baseline power flow and bus voltages."""
from common import build, save

net = build()
load = net.load.p_mw.sum()
slack = net.res_ext_grid.p_mw.sum()
losses = net.res_line.pl_mw.sum() + net.res_trafo.pl_mw.sum()

print(net.res_bus[["vm_pu", "va_degree"]].round(4))
print(f"\nTotal load {load:.1f} MW | slack output {slack:.1f} MW | losses {losses:.1f} MW")
save(net.res_bus, "m1_baseline_buses.csv")
