"""Runs every study in order.

In the PSS/E 36 command line (Python):
    HERE = r"C:\\path\\to\\psse"; exec(open(HERE + r"\\run_all.py", encoding="utf-8").read())
"""
import os, traceback
if "HERE" not in globals(): HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
for _n in ("01_cases.py", "02_n1.py", "03_pv.py", "04_timeseries.py", "05_dynamics.py", "06_short_circuit.py"):
    try: exec(open(os.path.join(HERE, _n), encoding="utf-8").read())
    except Exception:
        with open(os.path.join(HERE, "err_%s.txt" % _n), "w") as _f: _f.write(traceback.format_exc())
