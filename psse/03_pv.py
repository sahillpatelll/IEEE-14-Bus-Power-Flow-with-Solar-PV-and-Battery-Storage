"""Study 03: PV curve at bus 14 (constant power factor, slack picks up the extra MW)."""
import os
if "HERE" not in globals(): HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
exec(open(os.path.join(HERE, "lib14.py"), encoding="utf-8").read())
R = {}
def curve(f, sw, pre=None):
    out=[]; psspy.case(path(f))
    if pre: pre()
    solve_robust(sw); p=14.9; step=5.0; good=path("_pv_tmp.sav"); psspy.save(good)
    s=snap(); out.append((p,s["V"][14],s["V"][9],len(s["at_limit"]),s["at_limit"]))
    while step>0.05:
        psspy.case(good); k=(p+step)/14.9; scale_loads(k,only=(14,))
        r=solve(0,sw,99)
        if r: r=solve(0,sw,0)
        if r: psspy.case(good); scale_loads(k,only=(14,)); r=solve_robust(sw)
        s=snap()
        if r==0 and s["V"][14]>0.4 and s["mismatch"]<1.0:
            p+=step; psspy.save(good); out.append((p,s["V"][14],s["V"][9],len(s["at_limit"]),s["at_limit"]))
        else: step/=2
    return out
R["orig"]=curve("ieee14_01_base_rated.sav",0)
def sol():
    add_machine(14,"S",5.0,0.0,0.0,5.0,0.0,5.26)
R["orig_solar"]=curve("ieee14_01_base_rated.sav",0,sol)
R["final"]=curve("ieee14_04_final.sav",1)
if os.path.exists(path("_pv_tmp.sav")): os.remove(path("_pv_tmp.sav"))
dump("res_03.json", R)
