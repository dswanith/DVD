# 2_IDAC_S_IDAC

**FINAL.** Current DAC +/-31 x 60 uA with one 15 uA reference, enable and input pull-downs; S_IDAC switch to VCTRL. Complete layout (without its resistors and capacitors), DRC clean and LVS matched. Open: 15 to 16 glitch 16 / 44 / 7 mV against 4 mV; supply 160 uA against 150 uA.

## Results
```
{
 "TT": {
  "source": {
   "lsb_uA": 61.30888351473365,
   "full_uA": 1900.7878925931186,
   "dnl": 0.0005714676620696135,
   "inl": 0.002206257260327943,
   "monotonic": true
  },
  "sink": {
   "lsb_uA": 62.103682074080105,
   "full_uA": 1925.3460420408012,
   "dnl": 0.0011444850576676213,
   "inl": 0.0017353178884022468,
   "monotonic": true
  },
  "drift_pct": {
   "31": 0.6027972553135585,
   "1": 0.6088140430909772,
   "-1": 0.8137560241691211,
   "-31": 0.80703558037446
  },
  "leak_mid_nA": 3.9235918641989604,
  "leak_max_nA": 9.131126875295191,
  "wrong_sign_uA": 0.194496397793778,
  "idd_on_uA": 159.6684219945237,
  "idd_off_nA": 1535.2175214282443,
  "idd_float_nA": 1794.3523957689142,
  "leak_off_nA": 9.02434664449295,
  "leak_float_nA": 9.024346593082178,
  "float_pin_mV": 15.8461399692118
 },
 "SS": {
  "source": {
   "lsb_uA": 61.74781673298306,
   "full_uA": 1914.3811844801355,
   "dnl": 0.0006352107856164579,
   "inl": 0.002116657607997234,
   "monotonic": true
  },
  "sink": {
   "lsb_uA": 62.915946499242374,
   "full_uA": 1951.7364072331845,
   "dnl": 0.01460016114735363,
   "inl": 0.017370700880553563,
   "monotonic": true
  },
  "drift_pct": {
   "31": 7.138261944337931,
   "1": 7.174304460837922,
   "-1": 2.259123073210878,
   "-31": 2.312989160884238
  },
  "leak_mid_nA": 40.2577864554472,
  "leak_max_nA": 80.7898165417625,
  "wrong_sign_uA": 0.242949594221977,
  "idd_on_uA": 157.091359396027,
  "idd_off_nA": 1000.5539989788074,
  "idd_float_nA": 1143.4070485939674,
  "leak_off_nA": 78.4271636755687,
  "leak_float_nA": 78.4271632678309,
  "float_pin_mV": 14.4985998571007
 },
 "FF": {
  "source": {
   "lsb_uA": 62.34835842401021,
   "full_uA": 1933.1078295566683,
   "dnl": 0.0008080267056491675,
   "inl": 0.0031432539992216077,
   "monotonic": true
  },
  "sink": {
   "lsb_uA": 63.89943244542411,
   "full_uA": 1980.9983006670518,
   "dnl": 0.002274039791822169,
   "inl": 0.0018004742312197491,
   "monotonic": true
  },
  "drift_pct": {
   "31": 0.6496711877455041,
   "1": 0.6525228587713539,
   "-1": 1.1820329048445655,
   "-31": 1.1776681444664372
  },
  "leak_mid_nA": 0.252460441423847,
  "leak_max_nA": 2.70876893265627,
  "wrong_sign_uA": 0.316743842058399,
  "idd_on_uA": 168.42137939255633,
  "idd_off_nA": 3431.142786355384,
  "idd_float_nA": 4041.601036022867,
  "leak_off_nA": 2.72943003783498,
  "leak_float_nA": 2.72943003917881,
  "float_pin_mV": 21.5341050603326
 }
}
{
 "TT": {
  "full": {
   "settle_10pct_ns": 19.185858703888982,
   "peak_over_pct": 46.161812367054665,
   "error_mV_on_76p5": 97.53170952042862
  },
  "major": {
   "settle_10pct_ns": 25.285858703890028,
   "peak_over_pct": 272.78715973745346,
   "error_mV_on_76p5": -16.149452874002023
  },
  "flip": {
   "settle_10pct_ns": 3.8858587038880046,
   "peak_over_pct": 30.226008515975707,
   "error_mV_on_76p5": 68.10671755583681
  },
  "flip_skew": {
   "settle_10pct_ns": 3.8858587038880046,
   "peak_over_pct": 29.97377667811103,
   "error_mV_on_76p5": 70.67035818597041
  },
  "off": {
   "settle_10pct_ns": 0.5225312663739601,
   "peak_over_pct": 0.010496792509743497,
   "error_mV_on_76p5": 9.720867172238755
  },
  "one": {
   "settle_10pct_ns": 0.4413373597719783,
   "peak_over_pct": 135.31188441991213,
   "error_mV_on_76p5": -0.20321063863626507
  },
  "vcasn_move_mV": 0.0033526248079951415,
  "vcasp_move_mV": 33.659947477999,
  "startup_1pct_ns": 149.26561792780802,
  "off_kick_mV": 0.018332260590558924,
  "input_cap_fF": 9.116405000236732
 },
 "SS": {
  "full": {
   "settle_10pct_ns": 26.662928340280985,
   "peak_over_pct": 28.093801561807602,
   "error_mV_on_76p5": 59.218673356762665
  },
  "major": {
   "settle_10pct_ns": 38.76292834028203,
   "peak_over_pct": 57.365981917359164,
   "error_mV_on_76p5": -44.356707253223796
  },
  "flip": {
   "settle_10pct_ns": 4.862928340280007,
   "peak_over_pct": 16.543598592643345,
   "error_mV_on_76p5": 76.58465724067695
  },
  "flip_skew": {
   "settle_10pct_ns": 4.862928340280007,
   "peak_over_pct": 16.59276996424614,
   "error_mV_on_76p5": 78.96152730640047
  },
  "off": {
   "settle_10pct_ns": 0.9737333253530096,
   "peak_over_pct": 0.009332773226278991,
   "error_mV_on_76p5": 14.827336874961548
  },
  "one": {
   "settle_10pct_ns": 0.8305282577250068,
   "peak_over_pct": 70.54435837487108,
   "error_mV_on_76p5": -0.12282186025626228
  },
  "vcasn_move_mV": 0.0031566311869957175,
  "vcasp_move_mV": 34.379736727744024,
  "startup_1pct_ns": 430.249999999999,
  "off_kick_mV": 0.12101269495401468,
  "input_cap_fF": 8.658744990286465
 },
 "FF": {
  "full": {
   "settle_10pct_ns": 15.744766102662993,
   "peak_over_pct": 61.85493088881198,
   "error_mV_on_76p5": 109.34126225278959
  },
  "major": {
   "settle_10pct_ns": 23.544766102664028,
   "peak_over_pct": 603.9315367080073,
   "error_mV_on_76p5": -7.253555838700639
  },
  "flip": {
   "settle_10pct_ns": 3.2447661026620267,
   "peak_over_pct": 42.56196576960017,
   "error_mV_on_76p5": 65.11161066676478
  },
  "flip_skew": {
   "settle_10pct_ns": 3.2447661026620267,
   "peak_over_pct": 41.26624030924822,
   "error_mV_on_76p5": 67.60750064035771
  },
  "off": {
   "settle_10pct_ns": 0.41576619612095556,
   "peak_over_pct": 0.02871001863835341,
   "error_mV_on_76p5": 7.579559162863173
  },
  "one": {
   "settle_10pct_ns": 0.2793598400970154,
   "peak_over_pct": 200.0813013822897,
   "error_mV_on_76p5": 0.03619788947355245
  },
  "vcasn_move_mV": 0.004599750830003302,
  "vcasp_move_mV": 34.22565060149396,
  "startup_1pct_ns": 97.031743077328,
  "off_kick_mV": 0.0033066725499963923,
  "input_cap_fF": 9.760491549874079
 }
}
S_IDAC switch:
TT: on-resistance 64 ohm max, drop at 61 uA 3.9 mV, off leakage 0.51 uA max
SS: on-resistance 178 ohm max, drop at 61 uA 10.9 mV, off leakage 0.91 uA max
FF: on-resistance 31 ohm max, drop at 61 uA 1.9 mV, off leakage 0.24 uA max
```
