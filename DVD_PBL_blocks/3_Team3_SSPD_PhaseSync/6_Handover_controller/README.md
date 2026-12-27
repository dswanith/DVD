# 6_Handover_controller

**DONE.** Lock after 8 in a row, unlock after N0 = 3. Needs the FLL dead zone at 2 codes (at 1 code the fast corner never locks). Built in Cadence.

## Results
```
rtl blocks:
RESULT tdc_readout checks=3002 errors=0
RESULT handover handovers=7 relocks=6 worst_latency_ref_cycles=3 invariant_errors=0
RESULT watchdog track=0 state=2 (track must be 0)
net blocks:
RESULT tdc_readout checks=3002 errors=0
RESULT handover handovers=7 relocks=6 worst_latency_ref_cycles=3 invariant_errors=0
RESULT watchdog track=0 state=2 (track must be 0)
rtl system_TT:
RESULT power_up: track=1 error=0 time_us=26.11 band=6 vctrl=0.726 f_MHz=2400.0 fcw=533 handovers=1 relocks=0
RESULT kick_-30MHz: track=1 error=0 time_us=2.30 band=6 vctrl=0.904 f_MHz=2400.0 fcw=533 handovers=2 relocks=1
RESULT kick_+45MHz: track=1 error=0 time_us=2.30 band=6 vctrl=0.637 f_MHz=2400.0 fcw=533 handovers=3 relocks=2
RESULT kick_-150MHz: track=1 error=0 time_us=3.27 band=8 vctrl=0.596 f_MHz=2400.0 fcw=533 handovers=4 relocks=3

net system_TT:
RESULT power_up: track=1 error=0 time_us=26.11 band=6 vctrl=0.726 f_MHz=2400.0 fcw=533 handovers=1 relocks=0
RESULT kick_-30MHz: track=1 error=0 time_us=2.30 band=6 vctrl=0.904 f_MHz=2400.0 fcw=533 handovers=2 relocks=1
RESULT kick_+45MHz: track=1 error=0 time_us=2.35 band=6 vctrl=0.637 f_MHz=2400.0 fcw=533 handovers=3 relocks=2
RESULT kick_-150MHz: track=1 error=0 time_us=3.33 band=8 vctrl=0.596 f_MHz=2400.0 fcw=533 handovers=4 relocks=3
rtl system_SS:
RESULT power_up: track=1 error=0 time_us=26.36 band=26 vctrl=0.168 f_MHz=2400.0 fcw=523 handovers=1 relocks=0
RESULT kick_-30MHz: track=1 error=0 time_us=3.33 band=28 vctrl=0.226 f_MHz=2400.0 fcw=523 handovers=2 relocks=1
RESULT kick_+45MHz: track=1 error=0 time_us=3.52 band=25 vctrl=0.139 f_MHz=2400.0 fcw=523 handovers=3 relocks=2
RESULT kick_-150MHz: track=0 error=1 time_us=54.00 band=31 vctrl=1.200 f_MHz=2362.3 fcw=523 handovers=3 relocks=3
net system_SS:
RESULT power_up: track=1 error=0 time_us=26.36 band=26 vctrl=0.168 f_MHz=2400.0 fcw=523 handovers=1 relocks=0
RESULT kick_-30MHz: track=1 error=0 time_us=3.37 band=28 vctrl=0.226 f_MHz=2400.0 fcw=523 handovers=2 relocks=1
RESULT kick_+45MHz: track=1 error=0 time_us=3.58 band=25 vctrl=0.139 f_MHz=2400.0 fcw=523 handovers=3 relocks=2
RESULT kick_-150MHz: track=0 error=1 time_us=54.08 band=31 vctrl=1.200 f_MHz=2362.3 fcw=523 handovers=3 relocks=3
rtl system_FF:
RESULT power_up: track=1 error=0 time_us=26.09 band=2 vctrl=0.712 f_MHz=2400.0 fcw=529 handovers=1 relocks=0
RESULT kick_-30MHz: track=1 error=0 time_us=2.25 band=2 vctrl=0.830 f_MHz=2400.0 fcw=529 handovers=2 relocks=1
RESULT kick_+45MHz: track=1 error=0 time_us=2.40 band=2 vctrl=0.652 f_MHz=2400.0 fcw=529 handovers=3 relocks=2
RESULT kick_-150MHz: track=1 error=0 time_us=7.83 band=3 vctrl=0.825 f_MHz=2400.0 fcw=529 handovers=4 relocks=3
net system_FF:
RESULT power_up: track=1 error=0 time_us=26.09 band=2 vctrl=0.712 f_MHz=2400.0 fcw=529 handovers=1 relocks=0
RESULT kick_-30MHz: track=1 error=0 time_us=2.45 band=2 vctrl=0.830 f_MHz=2400.0 fcw=529 handovers=2 relocks=1
RESULT kick_+45MHz: track=1 error=0 time_us=2.45 band=2 vctrl=0.652 f_MHz=2400.0 fcw=529 handovers=3 relocks=2
RESULT kick_-150MHz: track=1 error=0 time_us=7.58 band=3 vctrl=0.825 f_MHz=2400.0 fcw=529 handovers=4 relocks=3
```
