# IEEE 14-Bus Power Flow with Solar PV and Battery Storage

A power systems study modeling the IEEE 14-bus test system in
[pandapower](https://www.pandapower.org/): run AC power flow, integrate a solar
PV plant and a battery, and analyze the impact on bus voltages and system
loading.

**Tools:** Python · pandapower · matplotlib · Siemens PSS/E 36 (psspy)



---

## Repository structure

```
├── README.md
├── requirements.txt
├── 14BusSys.ipynb         # exploratory notebook
├── src/
│   ├── common.py          # shared setup: builds and solves each scenario
│   ├── m1_baseline.py     # baseline power flow + bus voltages
│   ├── m2_solar.py        # add 5 MW solar (sgen) at bus 13, compare
│   ├── m3_battery.py      # battery at bus 8: discharge vs. charge
│   └── m4_visualize.py    # voltage-profile plot across all scenarios
├── figures/
│   └── voltage_profile.png
├── results/               # generated output tables
└── psse/                  # PSS/E model, psspy studies, results and figures
```

---

## Concepts

- A **bus** is one electrical node with a single voltage (magnitude + angle).
- Each bus has four quantities (`|V|`, angle, `P`, `Q`); power flow **fixes two
  and solves for the other two**, by bus type:
  - **Slack**: `|V|`, angle fixed; solves `P`, `Q`. Balances the whole system.
  - **PV (generator)**: `P`, `|V|` fixed; solves `Q`, angle.
  - **PQ (load)**: `P`, `Q` fixed; solves `|V|`, angle.
- **Power flow** finds the voltage at every bus so power balances everywhere;
  line flows and losses then follow.

---

## Milestones

### M1 — Baseline (`src/m1_baseline.py`)
Load IEEE 14-bus, solve, read results. Network: 14 buses, 11 loads (PQ),
4 generators (PV), 1 slack, 15 lines, 5 transformers; total load ≈ 259 MW.
The slack supplies ≈ 232 MW, with ≈ 13.4 MW of line losses. Bus angles grow
more negative with distance from the slack — power flows "downhill" in angle.

### M2 — Solar PV (`src/m2_solar.py`)
Add a 5 MW solar plant at **bus 13**, modeled as an `sgen` (injects real power,
does not regulate voltage — matches a solar inverter). **Result:** bus 13
voltage rises 1.0355 → 1.0403; neighboring buses rise slightly; the slack's
output drops (solar covers local load, unloading the system). The effect is
largest at the injection bus and fades with electrical distance.

### M3 — Battery storage (`src/m3_battery.py`)
Add a battery (`storage` element) at **bus 8** (a heavily-loaded 29.5 MW bus
whose voltage is free to move). The battery is **two-way** — the sign of
`p_mw` sets its role:
- discharging (`p_mw < 0`) injects power → bus 8 voltage **rises**;
- charging (`p_mw > 0`) draws power → bus 8 voltage **falls**.
Same device, opposite effects. This is the basis for time-shifting energy:
charge when there's surplus (midday solar), discharge at peak demand (evening).

### M4 — Visualization (`src/m4_visualize.py`)
Voltage profile across all 14 buses for four scenarios (baseline, +solar,
+solar/battery discharge, +solar/battery charge), with the ±5% limit band.
The scenario lines fan out precisely at buses 8 and 13 — the device locations —
showing the local nature of the impact. See `figures/voltage_profile.png`.

---

## How to run

```bash
pip install -r requirements.txt

python src/m1_baseline.py
python src/m2_solar.py
python src/m3_battery.py
python src/m4_visualize.py     # writes figures/voltage_profile.png
```

(The `numba` warning from pandapower is harmless; it just notes the optional
speedup isn't installed.)

---

## PSS/E extension (`psse/`)

The same system rebuilt in **Siemens PSS/E 36** and studied with `psspy` scripts.

| Study | Result |
|---|---|
| Validation against pandapower | Every bus voltage within 0.0001 pu; 13.4 MW losses in both |
| Voltage control | All 14 buses inside 0.95–1.05 pu (9 were above 1.05) |
| N-1 (20 branches + 4 machines) | Original: 23 of 24 outages solve. Controlled: 24 of 24, with voltages 0.964–1.045 pu |
| PV curve at bus 14 | Collapse point moves from about 83 MW to 92 MW |
| 24-hour time series | Bus-hours above 1.05 pu fall from 224 of 336 to 0; losses rise about 4% |
| Transient stability (first pass) | Critical clearing time about 0.35 s for a fault at bus 2 |
| Short circuit (three-phase) | Fault level from 3,350 MVA at bus 1 down to 320 MVA at bus 14; matches an independent Z-bus calculation |

Bus numbers in this section use **IEEE numbering (1–14)**. The pandapower sections use 0–13,
so solar at pandapower bus 13 is IEEE bus 14, and the battery at bus 8 is IEEE bus 9.

### Voltage control
Generator setpoints were lowered, the fixed 19 Mvar capacitor at bus 9 became a 4-step switched
shunt, and the solar plant was given ±1.64 Mvar of reactive capability.

![Voltage profile before and after](psse/figures/voltage_profile.png)

### Critical contingency: line 1–2
With line 1–2 out, the original case has no solution within the machines' reactive limits.
Capacitors restore voltage but leave line 1–5 at about twice its rating. The fix is redispatch:
raising bus 2 from 40 to 140 MW and discharging the battery brings line 1–5 to 92%.

![Line 1-5 loading against bus 2 generation](psse/figures/redispatch_line_1-2.png)

### Voltage stability and time series
![PV curve at bus 14](psse/figures/pv_curve_bus14.png)
![24-hour time series](psse/figures/timeseries_24h.png)

### Short circuit
A bolted three-phase fault at every bus, solved with the PSS/E activity `ASCC` under classical assumptions
(1.0 pu voltage, no load, no charging or shunts, nominal taps), then repeated with each of 19 branches out
of service. `psse/check_short_circuit.py` rebuilds the bus impedance matrix in numpy and gets the same
answer at all 14 buses.

![Fault level at each bus](psse/figures/short_circuit.png)

- Bus 1 is strongest because the largest machine sits there. Bus 14 is weakest: it has no machine nearby
  and connects through two high-impedance lines.
- The 5 MW solar plant at bus 14 has a short-circuit ratio of about 64, or 30 with line 9–14 out. Below about 3
  is usually called weak, so this plant connects to a strong point for its size.
- Results are in MVA because the case file gives buses 6 and 9–14 a 0.208 kV base, which makes kA values unrealistic there.

### Assumptions
- Branch ratings are from [PGLib-OPF](https://github.com/power-grid-lib/pglib-opf) `case14_ieee`; the original IEEE data has none.
- The 24-hour load, solar and battery profiles are assumed shapes, not measured data. Battery losses are ignored.
- The dynamics run uses classical machine models (no exciter or governor) with representative parameters.
- Fault levels depend on assumed machine data: X"d of 0.23 pu on 615 MVA at bus 1, 0.13 pu on 60 MVA at buses 2 and 3,
  and 0.12 pu on 25 MVA at buses 6 and 8. Raising or lowering all of them by 25% moves bus 1 by −18% or +30%, but bus 14 by only −3% or +4%.
- Only three-phase faults are covered. Line-to-ground faults need zero-sequence data. Fault current from the solar and battery inverters is not included.

### Files and how to run
| Path | Contents |
|---|---|
| `psse/ieee14_base.raw` | Validated base case |
| `psse/cases/ieee14_controlled.raw` | Final case with voltage control, solar, battery and contingency capacitors |
| `psse/01_cases.py` to `06_short_circuit.py` | The studies; `lib14.py` holds shared helpers |
| `psse/check_short_circuit.py` | Checks the fault levels with numpy; runs without PSS/E |
| `psse/results/` | N-1 summary, PV curve, hourly time-series and fault-level CSVs |

Needs PSS/E 36 (the free Xplore edition is enough). In its Python command line:

```python
HERE = r"C:\path\to\psse"; exec(open(HERE + r"\run_all.py", encoding="utf-8").read())
```

---

## Key takeaway

Placing generation close to load raises local voltage and relieves the
transmission system; a battery adds *time-shifting* on top — storing surplus and
releasing it at peak. This is a small-scale version of a real planning question
grid operators (e.g. ERCOT) ask about siting distributed and inverter-based
resources.

## Possible next steps

- Line-to-ground faults, with zero-sequence data.
- Detailed dynamics: exciter, governor and inverter models.
- Inverter control and fault ride-through studies in PSCAD.
- Measured load and solar profiles in place of the assumed ones.
