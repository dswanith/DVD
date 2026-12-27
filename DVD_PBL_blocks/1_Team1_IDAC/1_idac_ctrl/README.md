# 1_idac_ctrl

**FINAL.** Verilog revision 3: the force-test fault is fixed. Random test of 200,000 cycles in two clocking styles passes on the Verilog and on the routed netlist. Built in Cadence (RTL Compiler, Encounter, 45 nm cells): 150 MHz met at the slow corner.

## Results
```
TOOL:	irun	10.20-s100
== m150_guard_always
RESULT guard MODE_A=1 cycles=200000 async_resets_applied=8 outputs_nonzero_before_final_reset=1
RESULT guard checks G1=199957 G2=80440 G3=56054 G5=88650 G6=6247 exact_decode=143359 hold=0 failures=0
== m150_guard_pulsed
RESULT guard MODE_A=0 cycles=200000 async_resets_applied=8 outputs_nonzero_before_final_reset=0
RESULT guard checks G1=199957 G2=32933 G3=80690 G5=72387 G6=6366 exact_decode=59160 hold=58928 failures=0
== m150_loop
RESULT err_dec checks=20000 errors=0
RESULT loop gain_sel=0 df=-75 MHz lock_updates=8 lock_ns=427 final_err=2.5 MHz vctrl=1.116 stuck=0
RESULT loop gain_sel=0 df=-37 MHz lock_updates=51 lock_ns=2720 final_err=-5.7 MHz vctrl=0.809 stuck=0
RESULT loop gain_sel=0 df=-20 MHz lock_updates=11 lock_ns=587 final_err=5.1 MHz vctrl=0.767 stuck=0
RESULT loop gain_sel=0 df=20 MHz lock_updates=8 lock_ns=427 final_err=-5.1 MHz vctrl=0.433 stuck=0
RESULT loop gain_sel=0 df=37 MHz lock_updates=33 lock_ns=1760 final_err=-6.9 MHz vctrl=0.307 stuck=0
RESULT loop gain_sel=0 df=75 MHz lock_updates=10 lock_ns=533 final_err=-2.5 MHz vctrl=0.084 stuck=0
RESULT loop gain_sel=2 df=-75 MHz lock_updates=10 lock_ns=533 final_err=0.2 MHz vctrl=1.102 stuck=0
RESULT loop gain_sel=2 df=-37 MHz lock_updates=8 lock_ns=427 final_err=0.6 MHz vctrl=0.851 stuck=0
RESULT loop gain_sel=2 df=-20 MHz lock_updates=8 lock_ns=427 final_err=-1.2 MHz vctrl=0.725 stuck=0
RESULT loop gain_sel=2 df=20 MHz lock_updates=8 lock_ns=427 final_err=1.2 MHz vctrl=0.475 stuck=0
RESULT loop gain_sel=2 df=37 MHz lock_updates=8 lock_ns=427 final_err=-0.6 MHz vctrl=0.349 stuck=0
RESULT loop gain_sel=2 df=75 MHz lock_updates=8 lock_ns=427 final_err=-0.2 MHz vctrl=0.098 stuck=0
RESULT closed_loop cases=12 fails=0
== m75_guard_always
RESULT guard MODE_A=1 cycles=200000 async_resets_applied=8 outputs_nonzero_before_final_reset=1
RESULT guard checks G1=199957 G2=80440 G3=56054 G5=88650 G6=6247 exact_decode=143359 hold=0 failures=0
== m75_guard_pulsed
RESULT guard MODE_A=0 cycles=200000 async_resets_applied=8 outputs_nonzero_before_final_reset=0
RESULT guard checks G1=199957 G2=32933 G3=80690 G5=72387 G6=6366 exact_decode=59160 hold=58928 failures=0
== m75_loop
RESULT err_dec checks=20000 errors=0
RESULT loop gain_sel=0 df=-75 MHz lock_updates=8 lock_ns=427 final_err=2.5 MHz vctrl=1.116 stuck=0
RESULT loop gain_sel=0 df=-37 MHz lock_updates=51 lock_ns=2720 final_err=-5.7 MHz vctrl=0.809 stuck=0
RESULT loop gain_sel=0 df=-20 MHz lock_updates=11 lock_ns=587 final_err=5.1 MHz vctrl=0.767 stuck=0
RESULT loop gain_sel=0 df=20 MHz lock_updates=8 lock_ns=427 final_err=-5.1 MHz vctrl=0.433 stuck=0
RESULT loop gain_sel=0 df=37 MHz lock_updates=33 lock_ns=1760 final_err=-6.9 MHz vctrl=0.307 stuck=0
RESULT loop gain_sel=0 df=75 MHz lock_updates=10 lock_ns=533 final_err=-2.5 MHz vctrl=0.084 stuck=0
RESULT loop gain_sel=2 df=-75 MHz lock_updates=10 lock_ns=533 final_err=0.2 MHz vctrl=1.102 stuck=0
RESULT loop gain_sel=2 df=-37 MHz lock_updates=8 lock_ns=427 final_err=0.6 MHz vctrl=0.851 stuck=0
RESULT loop gain_sel=2 df=-20 MHz lock_updates=8 lock_ns=427 final_err=-1.2 MHz vctrl=0.725 stuck=0
RESULT loop gain_sel=2 df=20 MHz lock_updates=8 lock_ns=427 final_err=1.2 MHz vctrl=0.475 stuck=0
RESULT loop gain_sel=2 df=37 MHz lock_updates=8 lock_ns=427 final_err=-0.6 MHz vctrl=0.349 stuck=0
RESULT loop gain_sel=2 df=75 MHz lock_updates=8 lock_ns=427 final_err=-0.2 MHz vctrl=0.098 stuck=0
RESULT closed_loop cases=12 fails=0
== rtl_guard_always
RESULT guard MODE_A=1 cycles=200000 async_resets_applied=8 outputs_nonzero_before_final_reset=1
RESULT guard checks G1=199957 G2=80440 G3=56054 G5=88650 G6=6247 exact_decode=143359 hold=0 failures=0
== rtl_guard_pulsed
RESULT guard MODE_A=0 cycles=200000 async_resets_applied=8 outputs_nonzero_before_final_reset=0
RESULT guard checks G1=199957 G2=32933 G3=80690 G5=72387 G6=6366 exact_decode=59160 hold=58928 failures=0
== rtl_loop
RESULT err_dec checks=20000 errors=0
RESULT loop gain_sel=0 df=-75 MHz lock_updates=8 lock_ns=427 final_err=2.5 MHz vctrl=1.116 stuck=0
RESULT loop gain_sel=0 df=-37 MHz lock_updates=51 lock_ns=2720 final_err=-5.7 MHz vctrl=0.809 stuck=0
RESULT loop gain_sel=0 df=-20 MHz lock_updates=11 lock_ns=587 final_err=5.1 MHz vctrl=0.767 stuck=0
RESULT loop gain_sel=0 df=20 MHz lock_updates=8 lock_ns=427 final_err=-5.1 MHz vctrl=0.433 stuck=0
RESULT loop gain_sel=0 df=37 MHz lock_updates=33 lock_ns=1760 final_err=-6.9 MHz vctrl=0.307 stuck=0
RESULT loop gain_sel=0 df=75 MHz lock_updates=10 lock_ns=533 final_err=-2.5 MHz vctrl=0.084 stuck=0
RESULT loop gain_sel=2 df=-75 MHz lock_updates=10 lock_ns=533 final_err=0.2 MHz vctrl=1.102 stuck=0
RESULT loop gain_sel=2 df=-37 MHz lock_updates=8 lock_ns=427 final_err=0.6 MHz vctrl=0.851 stuck=0
RESULT loop gain_sel=2 df=-20 MHz lock_updates=8 lock_ns=427 final_err=-1.2 MHz vctrl=0.725 stuck=0
RESULT loop gain_sel=2 df=20 MHz lock_updates=8 lock_ns=427 final_err=1.2 MHz vctrl=0.475 stuck=0
RESULT loop gain_sel=2 df=37 MHz lock_updates=8 lock_ns=427 final_err=-0.6 MHz vctrl=0.349 stuck=0
RESULT loop gain_sel=2 df=75 MHz lock_updates=8 lock_ns=427 final_err=-0.2 MHz vctrl=0.098 stuck=0
RESULT closed_loop cases=12 fails=0

```
