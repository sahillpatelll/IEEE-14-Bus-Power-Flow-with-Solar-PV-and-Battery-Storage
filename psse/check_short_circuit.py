"""Independent check of 06_short_circuit.py: no PSS/E, just numpy.

For a bolted three-phase fault with 1.0 pu voltage, I_fault = 1 / Z_kk, where Z = inverse of the
bus admittance matrix with each machine added as 1/(jX"d) to ground.

    python psse/check_short_circuit.py
"""
import csv, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
SBASE, N = 100.0, 14
XDPP = {1:(615.0,0.23), 2:(60.0,0.13), 3:(60.0,0.13), 6:(25.0,0.12), 8:(25.0,0.12)}   # bus: (MVA base, X"d pu)

def section(rows, name):
    """Data rows of one section of the RAW file."""
    start = next(i for i, r in enumerate(rows) if "BEGIN %s DATA" % name in r)
    stop = next(i for i, r in enumerate(rows) if "END OF %s DATA" % name in r)
    return [[c.strip() for c in r.split(",")] for r in rows[start+1:stop] if not r.startswith("@!")]

def ybus():
    rows = open(os.path.join(HERE, "ieee14_base.raw")).read().splitlines()
    branches = [(int(r[0]), int(r[1]), complex(float(r[3]), float(r[4]))) for r in section(rows, "BRANCH")]
    t = section(rows, "TRANSFORMER")                       # four rows per two-winding transformer
    branches += [(int(t[k][0]), int(t[k][1]), complex(float(t[k+1][0]), float(t[k+1][1]))) for k in range(0, len(t), 4)]
    Y = np.zeros((N, N), complex)
    for i, j, z in branches:
        Y[i-1,i-1] += 1/z; Y[j-1,j-1] += 1/z; Y[i-1,j-1] -= 1/z; Y[j-1,i-1] -= 1/z
    for b, (mva, x) in XDPP.items():
        Y[b-1,b-1] += 1/(1j*x*SBASE/mva)                   # X"d moved from the machine base to 100 MVA
    return Y

if __name__ == "__main__":
    Z = np.linalg.inv(ybus())
    psse = {int(r["bus"]): float(r["fault_MVA"]) for r in csv.DictReader(open(os.path.join(HERE, "results", "short_circuit.csv")))}
    print("bus   numpy MVA   PSS/E MVA")
    for b in range(1, N+1): print("%3d %11.1f %11.1f" % (b, SBASE/abs(Z[b-1,b-1]), psse[b]))
    print("largest difference: %.2f MVA" % max(abs(SBASE/abs(Z[b-1,b-1])-psse[b]) for b in psse))
