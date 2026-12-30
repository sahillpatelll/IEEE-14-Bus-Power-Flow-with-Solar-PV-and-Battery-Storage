"""Shared helpers for the IEEE 14-bus PSS/E studies (run inside PSS/E 36, or anywhere psspy is importable)."""
import os, csv, json, psspy
D = HERE                                         # folder holding these scripts; results are written here
BASE_RAW = os.path.join(D, "ieee14_base.raw")
_i, _f, _s = psspy.getdefaultint(), psspy.getdefaultreal(), psspy.getdefaultchar()
BUSES = list(range(1, 15))
LINES = [(1,2),(1,5),(2,3),(2,4),(2,5),(3,4),(4,5),(6,11),(6,12),(6,13),(9,10),(9,14),(10,11),(12,13),(13,14)]
XFMRS = [(4,7),(4,9),(5,6),(7,8),(7,9)]
BRANCHES = LINES + XFMRS
# MVA ratings published in PGLib-OPF case14_ieee (the original IEEE data has none)
RATE = {(1,2):472,(1,5):128,(2,3):145,(2,4):158,(2,5):161,(3,4):160,(4,5):664,(4,7):141,(4,9):53,(5,6):117,
        (6,11):134,(6,12):104,(6,13):201,(7,8):167,(7,9):267,(9,10):325,(9,14):99,(10,11):141,(12,13):99,(13,14):76}
LOADS = {2:(21.7,12.7),3:(94.2,19.0),4:(47.8,-3.9),5:(7.6,1.6),6:(11.2,7.5),9:(29.5,16.6),10:(9.0,5.8),
         11:(3.5,1.8),12:(6.1,1.6),13:(13.5,5.8),14:(14.9,5.0)}
ERR = []
def ck(name, ierr):
    if isinstance(ierr, tuple): ierr = ierr[0]
    if ierr: ERR.append((name, ierr))
    return ierr
def path(n): return os.path.join(D, n)
def read_base():
    ck("read", psspy.read(0, BASE_RAW))
    for b in (1,2,3,6,8):                       # Pmin was left at -9999 in the hand-built case
        ck("pmin", psspy.machine_chng_5(b, "1", [_i]*7, [_f]*5+[0.0]+[_f]*11, [_s,_s]))
def set_ratings():
    for i,j in LINES: ck("rate", psspy.branch_chng_4(i,j,"1",[_i]*7,[_f]*12,[float(RATE[i,j])]*3+[_f]*9,_s))
    for i,j in XFMRS: ck("rateT", psspy.two_winding_chng_6(i,j,"1",[_i]*16,[_f]*21,[float(RATE[i,j])]*3+[_f]*9,_s,_s))
def set_vlimits(hi=1.05, lo=0.95):
    for b in BUSES: ck("vlim", psspy.bus_chng_4(b,0,[_i]*4,[_f,_f,_f,hi,lo,hi,lo],_s))
def vset(d):
    for b,v in d.items(): ck("vset", psspy.plant_chng_4(b,0,[_i,_i],[v,_f]))
def add_machine(bus, mid, p, qmax, qmin, pmax, pmin, mbase, vs=None):
    """PQ-type source if qmax==qmin; otherwise it regulates vs at its own bus."""
    if psspy.busint(bus,"TYPE")[1] == 1: ck("type", psspy.bus_chng_4(bus,0,[2,_i,_i,_i],[_f]*7,_s))
    ck("plant", psspy.plant_data_4(bus,0,[0,0],[vs if vs else 1.0,100.0]))
    ck("mach", psspy.machine_data_5(bus,mid,[1]+[_i]*6,[p,0.0,qmax,qmin,pmax,pmin,mbase]+[_f]*10,[_s,_s]))
def set_p(bus, mid, p): ck("setp", psspy.machine_chng_5(bus,mid,[_i]*7,[p]+[_f]*16,[_s,_s]))
def sw_shunt(bus, n, step, hi, lo, init):
    ck("swsh", psspy.switched_shunt_data_6(bus,"1",[n]+[0]*7+[1,0,0,1,0]+[1]*8,[step]+[0.0]*7+[hi,lo,init,100.0],_s,_s))
def scale_loads(k, only=None):
    for b,(p,q) in LOADS.items():
        f = k if (only is None or b in only) else 1.0
        ck("load", psspy.load_chng_7(b,"1",[_i]*7,[p*f,q*f]+[_f]*6,_s,_s))
def solve(flat=1, sw=1, varlim=99):
    psspy.fnsl([0,0,0,0,sw,flat,varlim,0])
    return psspy.solved()
def solve_robust(sw=1):
    """Several starting points and Q-limit timings, so 'no solution' is not just one unlucky run."""
    for flat,varlim,s in ((1,99,sw),(1,0,sw),(1,2,sw),(0,99,sw),(4,0,sw),(1,99,2 if sw else 0),(0,0,sw)):
        r = solve(flat,s,varlim)
        if r == 0: return 0
    return r
MACH = [(1,"1"),(2,"1"),(3,"1"),(6,"1"),(8,"1")]
def snap(extra=()):
    v = {b: psspy.busdat(b,"PU")[1] for b in BUSES}
    a = {b: psspy.busdat(b,"ANGLED")[1] for b in BUSES}
    q, p, lim = {}, {}, []
    for b,m in list(MACH)+list(extra):
        e,pp = psspy.macdat(b,m,"P"); e2,qq = psspy.macdat(b,m,"Q")
        if e or e2: continue
        k = "%d_%s"%(b,m); p[k]=pp; q[k]=qq
        qx,qn = psspy.macdat(b,m,"QMAX")[1], psspy.macdat(b,m,"QMIN")[1]
        if qx-qn > 0.01 and b != 1:
            if qq > qx-0.02: lim.append("%d high"%b)
            elif qq < qn+0.02: lim.append("%d low"%b)
    f, ld = {}, {}
    for i,j in BRANCHES:
        e,x = psspy.brnmsc(i,j,"1","P")
        if e: continue
        f["%d-%d"%(i,j)] = x
        ld["%d-%d"%(i,j)] = max(psspy.brnmsc(i,j,"1","MVA")[1], psspy.brnmsc(j,i,"1","MVA")[1])/RATE[i,j]*100
    sh = {}
    for b in (3,4,9):
        e,x = psspy.swsdt1(b,"BINIT")
        if not e: sh[b] = x
    return dict(solved=psspy.solved(), mismatch=psspy.sysmsm(), V=v, A=a, P=p, Q=q, at_limit=lim, flow=f, loading=ld,
                shunt=sh, loss=psspy.systot("LOSS")[1].real, vmin=min(v.values()), vmin_bus=min(v,key=v.get),
                vmax=max(v.values()), vmax_bus=max(v,key=v.get), worst=max(ld,key=ld.get), worst_pct=max(ld.values()))
def dump(name, obj):
    with open(path(name),"w") as f: json.dump(dict(errors=ERR, data=obj), f, indent=1)
