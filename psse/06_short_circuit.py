"""Study 06: three-phase bolted fault at every bus (PSS/E activity ASCC). Needs 01_cases.py to have been run first.

Machine subtransient reactances are typical assumed values: the IEEE 14-bus data has none.
Results are in per unit and MVA. 'flat' = classical assumptions (1.0 pu voltage, no load, no charging or
shunts, nominal taps). 'prefault' = solved power-flow voltages with loads, charging, shunts and taps kept.
"""
import os, csv
if "HERE" not in globals(): HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
exec(open(os.path.join(HERE, "lib14.py"), encoding="utf-8").read())
import pssarrays
SBASE = 100.0
XDPP = {1:(615.0,0.23), 2:(60.0,0.13), 3:(60.0,0.13), 6:(25.0,0.12), 8:(25.0,0.12)}   # bus: (MVA base, X"d pu)
FLAT = dict(voltop=1, volts=1.0, tpunty=1, lnchrg=1, shntop=1, loadop=1, machpq=1)
def prepare(out=None):
    ck("case", psspy.case(path("ieee14_01_base_rated.sav")))
    for b,(mb,x) in XDPP.items():
        ck("mbase", psspy.machine_chng_5(b,"1",[_i]*7,[_f]*6+[mb,0.0,x]+[_f]*8,[_s,_s]))
    if out in LINES: ck("trip", psspy.branch_chng_4(out[0],out[1],"1",[0]+[_i]*6,[_f]*12,[_f]*12,_s))
    elif out: ck("tripT", psspy.two_winding_chng_6(out[0],out[1],"1",[0]+[_i]*15,[_f]*21,[_f]*12,_s,_s))
    elif solve_robust(): ERR.append(("solve", "base"))      # outage runs use flat conditions, so no solution is needed
    ck("newseq", psspy.newseq())
    for b,(mb,x) in XDPP.items():
        ck("seq", psspy.seq_machine_data_4(b,"1",[_i],[0.0,x]+[_f]*9))
def faults(**opt):
    r = pssarrays.ascc_currents(0, 1, flt3ph=1, **opt)
    if r.ierr: ERR.append(("ascc", r.ierr)); return {}
    out = {}
    for n,b in enumerate(r.fltbus):              # results are indexed by position, not by bus number
        i, z = complex(r.flt3ph[n].ia1), complex(r.thevz[n].z1)
        out[b] = dict(i_pu=abs(i), mva=abs(i)*SBASE, r=z.real, x=z.imag)
    return out
ck("bsys", psspy.bsys(0,0,[0.0,0.0],0,[],14,BUSES,0,[],0,[]))
_u, _c = psspy.short_circuit_units()[1], psspy.short_circuit_coordinates()[1]
psspy.short_circuit_units(0); psspy.short_circuit_coordinates(0)
R = {}
try:
    prepare(); R["V"] = {b: psspy.busdat(b,"PU")[1] for b in BUSES}
    R["flat"] = faults(**FLAT); R["prefault"] = faults()
    R["outage"] = {}
    for i,j in BRANCHES:
        if (i,j) == (7,8): continue              # bus 8 would be islanded with its own machine
        prepare((i,j)); R["outage"]["%d-%d"%(i,j)] = {b: v["mva"] for b,v in faults(**FLAT).items()}
finally:
    psspy.short_circuit_units(_u); psspy.short_circuit_coordinates(_c)
dump("res_06.json", R)
with open(path("short_circuit.csv"), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["bus","fault_MVA","fault_pu","R_th_pu","X_th_pu","fault_MVA_prefault","worst_outage","fault_MVA_worst_outage"])
    for b in BUSES:
        a, p = R["flat"][b], R["prefault"][b]
        o = min(R["outage"], key=lambda k: R["outage"][k][b])
        w.writerow([b,"%.1f"%a["mva"],"%.4f"%a["i_pu"],"%.5f"%a["r"],"%.5f"%a["x"],"%.1f"%p["mva"],"line "+o if tuple(map(int,o.split("-"))) in LINES else "transformer "+o,"%.1f"%R["outage"][o][b]])
