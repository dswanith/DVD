# 3_SRO_TDC

**DONE.** 12.5 ps on the F_DIV window, 10-bit code. Read-out (150 MHz met) and calibration built in Cadence.

## Results
```
SAFF {'edges': 9, 'correct': 9, 'max_ck_to_q_ps': np.float64(76.12060163447138)}
TT I=  8 uA f=269 MHz Vxt=0.44
TT I= 14 uA f=423 MHz Vxt=0.47
TT I= 20 uA f=564 MHz Vxt=0.50
TT I= 28 uA f=737 MHz Vxt=0.53
TT I= 40 uA f=974 MHz Vxt=0.58
TT I= 56 uA f=1256 MHz Vxt=0.62
TT I= 80 uA f=1629 MHz Vxt=0.69
TT I=112 uA f=2056 MHz Vxt=0.76
SS I=  8 uA f=246 MHz Vxt=0.46
SS I= 14 uA f=377 MHz Vxt=0.52
SS I= 20 uA f=494 MHz Vxt=0.57
SS I= 28 uA f=633 MHz Vxt=0.62
SS I= 40 uA f=818 MHz Vxt=0.68
SS I= 56 uA f=1031 MHz Vxt=0.76
SS I= 80 uA f=1301 MHz Vxt=0.86
SS I=112 uA f=1598 MHz Vxt=0.97
FF I=  8 uA f=262 MHz Vxt=0.45
FF I= 14 uA f=426 MHz Vxt=0.47
FF I= 20 uA f=578 MHz Vxt=0.49
FF I= 28 uA f=770 MHz Vxt=0.51
FF I= 40 uA f=1038 MHz Vxt=0.54
FF I= 56 uA f=1368 MHz Vxt=0.57
FF I= 80 uA f=1814 MHz Vxt=0.61
FF I=112 uA f=2342 MHz Vxt=0.66
TT trim currents: I_L=23.3 uA, dI=33.6 uA (f range 269..2056 MHz)
{'tout_ps': 400.0, 'codes': [513, 513, 514, 512, 514], 'mean': 513.2}
{'tout_ps': 408.0, 'codes': [524, 524, 522, 524, 524], 'mean': 523.6}
{'tout_ps': 416.667, 'codes': [534, 535, 535, 534, 534], 'mean': 534.4}
{'tout_ps': 425.0, 'codes': [545, 546, 544, 546, 546], 'mean': 545.4}
{'tout_ps': 434.0, 'codes': [557, 556, 558, 556, 557], 'mean': 556.8}

rtl blocks:
RESULT tdc_readout checks=3002 errors=0
RESULT handover handovers=7 relocks=6 worst_latency_ref_cycles=3 invariant_errors=0
RESULT watchdog track=0 state=2 (track must be 0)
net blocks:
RESULT tdc_readout checks=3002 errors=0
RESULT handover handovers=7 relocks=6 worst_latency_ref_cycles=3 invariant_errors=0
RESULT watchdog track=0 state=2 (track must be 0)
```
