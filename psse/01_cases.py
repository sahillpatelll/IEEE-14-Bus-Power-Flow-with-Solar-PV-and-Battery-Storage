"""Study 01: ratings, 4-scenario validation, line 1-2 outage re-check, voltage control, switched shunt, solar VAR, battery."""
import os
if "HERE" not in globals(): HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
exec(open(os.path.join(HERE, "lib14.py"), encoding="utf-8").read())
R = {}
# --- base + ratings
read_base(); set_ratings(); solve_robust(); R["base"] = snap(); psspy.save(path("ieee14_01_base_rated.sav"))
# --- solar / battery scenarios (pandapower notebook repeated in PSS/E)
def scen(sol, bat):
    psspy.case(path("ieee14_01_base_rated.sav"))
    if sol: add_machine(14,"S",5.0,0.0,0.0,5.0,0.0,5.26)
    if bat is not None: add_machine(9,"B",bat,0.0,0.0,8.0,-8.0,8.0)
    solve_robust(); return snap([(14,"S"),(9,"B")])
R["scen_solar"]=scen(1,None); R["scen_dis"]=scen(1,8.0); R["scen_chg"]=scen(1,-8.0)
# --- line 1-2 outage: how much capacitor at bus 4 is really needed?
R["cap"] = {}
for c in (0,5,10,11,12,13,14,15,20,25,30,40,50,60,70,80):
    psspy.case(path("ieee14_01_base_rated.sav"))
    psspy.branch_chng_4(1,2,"1",[0]+[_i]*6,[_f]*12,[_f]*12,_s)
    if c: psspy.shunt_data_2(4,"1",1,[0.0,float(c)],_s)
    r = solve_robust(); R["cap"][c] = snap()
# --- voltage control: new setpoints only
psspy.case(path("ieee14_01_base_rated.sav")); set_vlimits()
NEWV = {1:1.045,2:1.025,3:0.99,6:1.04,8:1.04}
vset(NEWV); solve_robust(); R["vctrl"] = snap(); psspy.save(path("ieee14_02_vcontrol.sav"))
# --- switched shunt at bus 9 (same 19 Mvar total, 4 steps)
psspy.purgshunt(9,"1"); sw_shunt(9,4,4.75,1.03,1.01,19.0); solve_robust(); R["swsh"] = snap()
psspy.save(path("ieee14_03_swshunt.sav"))
R["swsh_load"] = {}
for k in (0.5,0.6,0.7,0.8,0.9,1.0,1.1,1.2):
    out = {}
    for lab,f in (("fixed","ieee14_02_vcontrol.sav"),("switched","ieee14_03_swshunt.sav")):
        psspy.case(path(f)); scale_loads(k); solve_robust(); out[lab] = snap()
    R["swsh_load"][k] = out
# --- study 2b: solar with reactive capability, in the original base
R["s2b"] = {}
for lab,qm,vs in (("unity",0.0,None),("var",1.64,1.042)):
    R["s2b"][lab] = {}
    for k in (0.8,0.9,1.0,1.1,1.2):
        psspy.case(path("ieee14_01_base_rated.sav")); add_machine(14,"S",5.0,qm,-qm,5.0,0.0,5.26,vs)
        scale_loads(k,only=(14,)); solve_robust(); R["s2b"][lab][k] = snap([(14,"S")])
dump("res_01.json", R)
