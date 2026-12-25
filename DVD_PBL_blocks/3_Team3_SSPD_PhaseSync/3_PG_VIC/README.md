# 3_PG_VIC

**SIMULATED ALONE.** Transistor pulse generator and V-to-I with output steering; V-to-I layout passes DRC and LVS. The closed-loop run still uses the behavioural pulse.

## Results
```
SSPD+QSSPD (100 fF): slope 0.535 V/rad, peak 0.537 V, lock point offset 30 deg, region comparator correct at 19 of 19 phases
Pulse generator: 169 fF delay capacitors; width TT/SS/FF 2.00 / 4.01 / 1.25 ns (target 2 ns)
V-to-I: bias 11.3 uA; gain TT/SS/FF 15.8 / 21.1 / 12.5 uA/rad (target 15.48; highest reached in the sweep 35.7)
V-to-I offset current TT/SS/FF 0.40 / 0.02 / 0.60 uA
```
