"""Effective steady-state sensitivity. Calibrated to one Rev.B 2D result."""
import csv
from pathlib import Path
ambient=25.
def required_block(target,radiation_fraction):
    rad=((target+273.15)**4-(ambient+273.15)**4)/((150+273.15)**4-(ambient+273.15)**4)
    linear=(target-ambient)/(150-ambient)
    return target+16*((1-radiation_fraction)*linear+radiation_fraction*rad)
with (Path(__file__).parent/'specimen.csv').open('w',newline='') as fh:
    w=csv.writer(fh);w.writerow(['target_specimen_C','assumed_radiative_fraction_at_150','required_block_C'])
    for target in [150,145.8,300]:
        for f in [0,.5,1]:
            v=required_block(target,f);w.writerow([target,f,v]);print(target,f,round(v,2))
