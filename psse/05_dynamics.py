"""Study 05: first transient-stability run. Classical machines (GENCLS: no exciter, no governor); H and x'd are representative textbook values."""
import os
if "HERE" not in globals(): HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
exec(open(os.path.join(HERE, "lib14.py"), encoding="utf-8").read())
MB={1:(615.0,0.2995),2:(60.0,0.185),3:(60.0,0.185),6:(25.0,0.232),8:(25.0,0.232)}
R={"log":[]}
def log(n,e): R["log"].append([n,str(e)])
def sim(fault_bus, trip, tclear, tend=3.0):
    log("case",psspy.case(path("ieee14_01_base_rated.sav")))
    for b,(mb,xd) in MB.items(): psspy.machine_chng_5(b,"1",[_i]*7,[_f]*6+[mb,0.0,xd]+[_f]*8,[_s,_s])
    solve()
    log("cong",psspy.cong(0))
    log("conl1",psspy.conl(0,1,1,[0,0],[100.0,0.0,0.0,100.0])); log("conl2",psspy.conl(0,1,2,[0,0],[100.0,0.0,0.0,100.0])); log("conl3",psspy.conl(0,1,3,[0,0],[100.0,0.0,0.0,100.0]))
    log("ordr",psspy.ordr(0)); log("fact",psspy.fact()); log("tysl",psspy.tysl(0))
    log("dyre",psspy.dyre_new([1,1,1,1],path("machines.dyr"),"","",""))
    psspy.delete_all_plot_channels()
    log("relang",psspy.set_relang(1,1,"1"))
    n=0; names=[]
    for b in (2,3,6,8): log("ch",psspy.machine_array_channel([-1,1,b],"1","ANG%d"%b)); names.append("ang%d"%b)
    for b in (2,4,14): log("chv",psspy.voltage_channel([-1,-1,-1,b],"V%d"%b)); names.append("v%d"%b)
    log("param",psspy.dynamics_solution_param_2([99]+[_i]*7,[1.0,0.0001,0.004166,0.016]+[_f]*4))
    log("strt",psspy.strt_2([0,0],path("dyn.out")))
    rows=[]
    def go(t0,t1):
        k=0
        while t0+0.02*k < t1-1e-6:
            k+=1; t=min(t0+0.02*k,t1); e=psspy.run(0,t,0,0,0)
            vals=[psspy.chnval(i+1)[1] for i in range(len(names))]
            rows.append([t]+vals)
            if any(v is None or abs(v)>500 for v in vals[:4]): return False
        return True
    ok=go(0.0,0.1)
    log("fault",psspy.dist_3phase_bus_fault(fault_bus,0,1,0.0,[0.0,-2.0E11])); ok=ok and go(0.1,0.1+tclear)
    log("clear",psspy.dist_clear_fault(1))
    if trip: log("trip",psspy.dist_branch_trip(trip[0],trip[1],"1"))
    ok=ok and go(0.1+tclear,tend)
    stable = ok and max(abs(v) for r in rows for v in r[1:5])<180
    return dict(names=names,rows=rows,stable=bool(stable),tclear=tclear)
try:
    R["t100"]=sim(2,(2,4),0.10)
    lo,hi=0.05,1.5; R["scan"]=[]
    if R["t100"]["stable"]: lo=0.10
    while hi-lo>0.01:
        m=(lo+hi)/2; s=sim(2,(2,4),m); R["scan"].append([m,s["stable"]])
        if s["stable"]: lo=m; R["last_stable"]=s
        else: hi=m; R["first_unstable"]=s
    R["cct"]=[lo,hi]
except Exception:
    import traceback; R["exc"]=traceback.format_exc()
R["log"]=R["log"][:60]
dump("res_05.json",R)
