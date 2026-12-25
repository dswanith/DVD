# 6_Handover_controller

**DONE.** Lock after 8 in a row, unlock after N0 = 3. Needs the FLL dead zone at 2 codes (at 1 code the fast corner never locks).

## Results
```
handover handovers=7 relocks=6 worst_latency_ref_cycles=3 invariant_errors=0
System test (gate level):
TT: power_up: track=1 error=0 time_us=26.16 band=6 vctrl=0.726 f_MHz=2400.0 fcw=0 handovers=1 relocks=0
kick_-30MHz: track=1 error=0 time_us=2.35 band=6 vctrl=0.904 f_MHz=2400.0 fcw=0 handovers=2 relocks=1
kick_+45MHz: track=1 error=0 time_us=2.33 band=6 vctrl=0.637 f_MHz=2400.0 fcw=0 handovers=3 relocks=2
kick_-150MHz: track=1 error=0 time_us=3.30 band=8 vctrl=0.596 f_MHz=2400.0 fcw=0 handovers=4 relocks=3
SS: power_up: track=1 error=0 time_us=26.36 band=26 vctrl=0.168 f_MHz=2400.0 fcw=0 handovers=1 relocks=0
kick_-30MHz: track=1 error=0 time_us=3.38 band=28 vctrl=0.226 f_MHz=2400.0 fcw=0 handovers=2 relocks=1
kick_+45MHz: track=1 error=0 time_us=3.52 band=25 vctrl=0.139 f_MHz=2400.0 fcw=0 handovers=3 relocks=2
kick_-150MHz: track=0 error=1 time_us=54.00 band=31 vctrl=1.200 f_MHz=2362.3 fcw=0 handovers=3 relocks=3
FF: power_up: track=1 error=0 time_us=26.06 band=2 vctrl=0.712 f_MHz=2400.0 fcw=0 handovers=1 relocks=0
kick_-30MHz: track=1 error=0 time_us=2.30 band=2 vctrl=0.830 f_MHz=2400.0 fcw=0 handovers=2 relocks=1
kick_+45MHz: track=1 error=0 time_us=2.45 band=2 vctrl=0.652 f_MHz=2400.0 fcw=0 handovers=3 relocks=2
kick_-150MHz: track=1 error=0 time_us=7.55 band=3 vctrl=0.825 f_MHz=2400.0 fcw=0 handovers=4 relocks=3
```
