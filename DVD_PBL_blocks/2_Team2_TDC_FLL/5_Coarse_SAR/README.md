# 5_Coarse_SAR

**DONE.** 5 bits in 6 windows using the frequency counter. The digital top still searches the band with fll_ctrl.v (TDC code).

## Results
```
rtl coarse:
RESULT corner=0 band=6 f_MHz=2378.8 error_MHz=-21.2 best_possible_MHz=21.2 ok=1 time_us=40.8
RESULT corner=1 band=25 f_MHz=2396.6 error_MHz=-3.4 best_possible_MHz=3.4 ok=1 time_us=40.8
RESULT corner=2 band=2 f_MHz=2371.8 error_MHz=-28.2 best_possible_MHz=28.2 ok=1 time_us=40.8
RESULT coarse_sar corners=3 fails=0
net coarse:
RESULT corner=0 band=6 f_MHz=2378.8 error_MHz=-21.2 best_possible_MHz=21.2 ok=1 time_us=40.8
RESULT corner=1 band=25 f_MHz=2396.6 error_MHz=-3.4 best_possible_MHz=3.4 ok=1 time_us=40.8
RESULT corner=2 band=2 f_MHz=2371.8 error_MHz=-28.2 best_possible_MHz=28.2 ok=1 time_us=40.8
RESULT coarse_sar corners=3 fails=0
```
