"""Rev.C conditional two-node thermal network; SI units except Celsius and time in seconds."""
import csv,itertools,math
from pathlib import Path
from scipy.integrate import solve_ivp
P=100
A=0.060**2
L=0.010
C1=0.060**2*.020*2700*900
C2=0.100**2*.006*2700*900
cases={'PEEK plate':(.32*A/L),'MACOR plate':(1.46*A/L),'MACOR feet + insulation':(1.46*4*.008**2+.045*(A-4*.008**2))/L}
def simulate(g,bolt,h,eps,base_h):
    # Base rejects heat through an assumed effective area of 0.020 m2.
    # Block sides and top exchange heat with a fixed 25 C environment.
    def rhs(t,T):
        b,s=T
        down=(g+bolt)*(b-s)
        loss=.0084*(h*(b-25)+eps*5.670374419e-8*((b+273.15)**4-298.15**4))
        return [(P-down-loss)/C1,(down-base_h*.02*(s-25))/C2]
    def threshold(t,T):return T[0]-300
    threshold.terminal=True
    sol=solve_ivp(rhs,[0,7200],[25,25],events=threshold,rtol=1e-8,atol=1e-9,max_step=10)
    b,s=sol.y[:,-1]
    return [bool(sol.t_events[0].size),sol.t[-1]/60,b,s,(g+bolt)*(b-s)]
if __name__=='__main__':
    dest=Path(__file__).parent
    with (dest/'results.csv').open('w',newline='') as fh:
        out=csv.writer(fh);out.writerow(['design','G_material_W_K','G_bolt_W_K','h_block_W_m2K','emissivity','h_base_effective_W_m2K','reached_block_300','time_or_stop_min','block_C','base_C','downward_heat_W'])
        for name,g in cases.items():
            for bolt,h,eps,bh in itertools.product([0,.04,.08],[5,8,10],[.1,.3,.6],[8,12,20]):
                out.writerow([name,g,bolt,h,eps,bh,*simulate(g,bolt,h,eps,bh)])
            print(name,g,simulate(g,0,8,.1,12),simulate(g,.08,8,.1,12))
