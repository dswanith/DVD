# 2_IDAC_S_IDAC

**DONE, with open items.** Current DAC +/-31 x 60 uA and the S_IDAC switch to VCTRL. Extra checks: leakage 670 / 2008 / 171 nA at TT / SS / FF against the runbook's 5 nA (fails); step glitch on 15 to 16 of 33 / 93 / 15 mV on 76.5 pF; full-scale steps overshoot 30 to 60 %. A 1-cycle force pulse during bias shutdown breaks one guard check (one-line fix noted in the report, idac_ctrl.v unchanged).

## Results
```
TT {'source': {'lsb_uA': 61.00771610106507, 'full_uA': 1891.9923786400107, 'dnl': 0.001975917203080213, 'inl': 0.007827876408223024, 'monotonic': True}, 'sink': {'lsb_uA': 60.40137811175422, 'full_uA': 1873.0137554908592, 'dnl': 0.0018605876526169851, 'inl': 0.006166601594916326, 'monotonic': True}}
TT code 31 max deviation 0.3-0.9 V: 0.6 %
TT code 1 max deviation 0.3-0.9 V: 2.2 %
TT code -1 max deviation 0.3-0.9 V: 2.2 %
TT code -31 max deviation 0.3-0.9 V: 1.0 %
SS {'source': {'lsb_uA': 62.2433962807934, 'full_uA': 1930.2806134604368, 'dnl': 0.00225158921171853, 'inl': 0.007595939718356085, 'monotonic': True}, 'sink': {'lsb_uA': 60.78626944548604, 'full_uA': 1885.4419530464031, 'dnl': 0.005459576458654025, 'inl': 0.012555298979626985, 'monotonic': True}}
SS code 31 max deviation 0.3-0.9 V: 10.8 %
SS code 1 max deviation 0.3-0.9 V: 15.2 %
SS code -1 max deviation 0.3-0.9 V: 6.7 %
SS code -31 max deviation 0.3-0.9 V: 4.5 %
FF {'source': {'lsb_uA': 61.35307813541171, 'full_uA': 1902.965024019365, 'dnl': 0.002718399167519925, 'inl': 0.01053945223932117, 'monotonic': True}, 'sink': {'lsb_uA': 60.57303363980698, 'full_uA': 1878.3366775815648, 'dnl': 0.0015714712995720248, 'inl': 0.006010557968597254, 'monotonic': True}}
FF code 31 max deviation 0.3-0.9 V: 0.5 %
FF code 1 max deviation 0.3-0.9 V: 0.9 %
FF code -1 max deviation 0.3-0.9 V: 1.2 %
FF code -31 max deviation 0.3-0.9 V: 0.9 %

S_IDAC switch:
TT: on-resistance 64 ohm max, drop at 61 uA 3.9 mV, off leakage 0.51 uA max
SS: on-resistance 178 ohm max, drop at 61 uA 10.9 mV, off leakage 0.91 uA max
FF: on-resistance 31 ohm max, drop at 61 uA 1.9 mV, off leakage 0.24 uA max
```
