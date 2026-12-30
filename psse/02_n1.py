"""Study 02: final controlled case, then automated N-1 (20 branches + 4 machines) on the original and final cases."""
import os
if "HERE" not in globals(): HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
exec(open(os.path.join(HERE, "lib14.py"), encoding="utf-8").read())
X = [(14,"S"),(9,"B")]
R = {}
# final case = voltage control + bus 9 switched shunt + solar with +/-1.64 Mvar + 8 MW battery (idle) + one 25 Mvar contingency bank at bus 3 and one at bus 4
psspy.case(path("ieee14_03_swshunt.sav"))
add_machine(14,"S",5.0,1.64,-1.64,5.0,0.0,5.26,1.008)
add_machine(9,"B",0.0,0.0,0.0,8.0,-8.0,8.0)
sw_shunt(3,1,25.0,1.03,0.985,0.0); sw_shunt(4,1,25.0,1.03,0.985,0.0)
solve_robust(); R["final"] = snap(X); psspy.save(path("ieee14_04_final.sav")); psspy.rawd_2(0,1,[1,1,1,0,0,0,0],0,path("ieee14_04_final.raw"))
def bank(b): psspy.switched_shunt_chng_6(b,"1",[_i]*21,[_f]*10+[25.0,_f],_s,_s)
def solve_ctg(final):
    r = solve_robust()
    if final:
        for b in (4,3):
            if r == 0: break
            bank(b); r = solve_robust()
    return r
def outage(kind, a, b):
    if kind == "L": psspy.branch_chng_4(a,b,"1",[0]+[_i]*6,[_f]*12,[_f]*12,_s)
    if kind == "T":
        psspy.two_winding_chng_6(a,b,"1",[0]+[_i]*15,[_f]*21,[_f]*12,_s,_s)
        if (a,b) == (7,8):                               # bus 8 hangs off 7-8 only, so its condenser goes with it
            psspy.machine_chng_5(8,"1",[0]+[_i]*6,[_f]*17,[_s,_s]); psspy.bus_chng_4(8,0,[4,_i,_i,_i],[_f]*7,_s)
    if kind == "G": psspy.machine_chng_5(a,b,[0]+[_i]*6,[_f]*17,[_s,_s])
CTG = [("L",i,j) for i,j in LINES]+[("T",i,j) for i,j in XFMRS]+[("G",b,"1") for b in (2,3,6,8)]
def sn(iso):
    global BUSES
    keep = BUSES
    if iso: BUSES = [b for b in BUSES if b != 8]
    s = snap(X); BUSES = keep; return s
for lab,f in (("orig","ieee14_01_base_rated.sav"),("final","ieee14_04_final.sav")):
    R["n1_"+lab] = {}
    for c in CTG:
        psspy.case(path(f)); outage(*c); solve_ctg(lab=="final")
        R["n1_"+lab]["%s %s-%s"%c if c[0]!="G" else "Machine %d"%c[1]] = sn(c==("T",7,8))
# corrective redispatch for the line 1-2 outage
R["redisp"] = {}
for bat in (0.0,8.0):
    for p2 in (40,60,80,100,120,130,140):
        psspy.case(path("ieee14_04_final.sav")); outage("L",1,2); set_p(2,"1",float(p2)); set_p(9,"B",bat); solve_ctg(True)
        R["redisp"]["%d_%d"%(p2,bat)] = snap(X)
dump("res_02.json", R)
