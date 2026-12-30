"""Study 04: 24-hour time series. Load, solar and battery profiles are ASSUMED shapes, not measured data."""
import os
if "HERE" not in globals(): HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
exec(open(os.path.join(HERE, "lib14.py"), encoding="utf-8").read())
X=[(14,"S"),(9,"B")]
LOAD=[.66,.63,.61,.60,.61,.65,.72,.79,.83,.86,.88,.90,.91,.92,.93,.95,.98,1.0,.99,.96,.91,.84,.76,.70]
SOL =[0,0,0,0,0,0,.05,.20,.42,.63,.80,.93,1.0,.97,.88,.73,.52,.27,.07,0,0,0,0,0]
BAT =[0,0,0,0,0,0,0,0,0,0,-8,-8,-8,-8,0,0,0,8,8,8,8,0,0,0]          # + discharging; 32 MWh cycle, losses ignored
R={}
def run(lab, f, ctrl):
    rows=[]; soc=0.0
    for h in range(24):
        psspy.case(path(f))
        if not ctrl: add_machine(14,"S",5.0,0.0,0.0,5.0,0.0,5.26)
        scale_loads(LOAD[h]); set_p(14,"S",5.0*SOL[h])
        if ctrl and SOL[h]==0: psspy.machine_chng_5(14,"S",[_i]*7,[_f,0.0,0.0,0.0]+[_f]*13,[_s,_s])   # no VARs from the inverters at night
        if ctrl: set_p(9,"B",float(BAT[h])); soc-=BAT[h]
        solve_robust(1 if ctrl else 0); s=snap(X); s.update(hour=h,load=259*LOAD[h],solar=5*SOL[h],batt=BAT[h] if ctrl else 0,soc=soc)
        rows.append(s)
    R[lab]=rows
    with open(path("timeseries_%s.csv"%lab),"w",newline="") as fh:
        w=csv.writer(fh); ks=sorted(rows[0]["Q"]); 
        w.writerow(["hour","load_MW","solar_MW","battery_MW","SOC_MWh","solved","slack_MW","loss_MW","shunt9_Mvar","shunt3_Mvar","shunt4_Mvar"]+["V%d"%b for b in BUSES]+["Q_"+k for k in ks]+["load%%_%s"%k for k in rows[0]["loading"]])
        for s in rows: w.writerow([s["hour"],round(s["load"],2),s["solar"],s["batt"],s["soc"],s["solved"],round(s["P"]["1_1"],2),round(s["loss"],3),s["shunt"].get(9,19.0),s["shunt"].get(3,0.0),s["shunt"].get(4,0.0)]+[round(s["V"][b],4) for b in BUSES]+[round(s["Q"].get(k,0),2) for k in ks]+[round(x,1) for x in s["loading"].values()])
run("original","ieee14_01_base_rated.sav",False)
run("controlled","ieee14_04_final.sav",True)
dump("res_04.json",R)
