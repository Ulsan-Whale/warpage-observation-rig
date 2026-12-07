"""Normalized contact resistance and wall temperature scenarios; degrees Celsius."""
import csv
from pathlib import Path
from itertools import product
from scipy.optimize import brentq

def block(specimen, wall, resistance):
    radiation=((specimen+273.15)**4-(wall+273.15)**4)/((150+273.15)**4-298.15**4)
    return specimen+16*resistance*(0.5*(specimen-25)/125+0.5*radiation)

if __name__=='__main__':
    assert abs(block(150,25,1)-166)<1e-10
    with (Path(__file__).parent/'contact_wall.csv').open('w',newline='') as file:
        out=csv.writer(file)
        out.writerow(['wall_C','R_over_Rref','block_for_specimen300_C','specimen_at_block320_C'])
        for wall,r in product([25,100,200],[.5,1,2]):
            row=[wall,r,block(300,wall,r),brentq(lambda t:block(t,wall,r)-320,25,320)]
            out.writerow(row);print(*[round(v,1) for v in row])
