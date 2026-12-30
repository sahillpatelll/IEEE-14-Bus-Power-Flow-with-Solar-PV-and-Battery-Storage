"""Shared setup for the IEEE 14-bus studies. Bus numbers follow pandapower (0-13)."""
from pathlib import Path

import pandapower as pp
import pandapower.networks as pn

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "results"
FIGURES = ROOT / "figures"
SOLAR_BUS, SOLAR_MW = 13, 5
BATTERY_BUS, BATTERY_MW, BATTERY_MWH = 8, 8, 32


def solve(net):
    pp.runpp(net, numba=False)
    return net


def build(solar=False, battery=None):
    """Return a solved case. battery: None, "discharge" or "charge"."""
    net = pn.case14()
    if solar:
        pp.create_sgen(net, SOLAR_BUS, p_mw=SOLAR_MW, name="Solar")
    if battery:
        # pandapower storage sign: negative p_mw discharges (injects power), positive charges
        p_mw = {"discharge": -BATTERY_MW, "charge": BATTERY_MW}[battery]
        pp.create_storage(net, BATTERY_BUS, p_mw=p_mw, max_e_mwh=BATTERY_MWH, name="Battery")
    return solve(net)


def save(df, name):
    RESULTS.mkdir(exist_ok=True)
    df.round(4).to_csv(RESULTS / name, index_label="bus")
    print(f"Saved results/{name}")
