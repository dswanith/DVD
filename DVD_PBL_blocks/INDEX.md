# Work sorted by the team block diagram

Each block folder: README.md (state and results), code/, schematics/, screenshots/, plots/, results/, and place_route/ or drc_lvs/ where they apply.
REPORT.pdf in 0_Whole_system was written before this block-by-block round.

| Block | State | Note |
|---|---|---|
| 3_Team3_SSPD_PhaseSync/1_Ref_BUF | DONE | AC-coupled self-biased inverter chain, 40 MHz sine to square. No layout (has R and C). |
| 3_Team3_SSPD_PhaseSync/2_SSPD_QSSPD | SIMULATED ALONE | Four 100 fF samplers (I and Q) and a region comparator. The closed-loop run in 0_Whole_system still uses the earlier I-only sampler. |
| 3_Team3_SSPD_PhaseSync/3_PG_VIC | SIMULATED ALONE | Transistor pulse generator and V-to-I with output steering; V-to-I layout passes DRC and LVS. The closed-loop run still uses the behavioural pulse. |
| 3_Team3_SSPD_PhaseSync/4_Loop_filter | DONE | Value as in the diagram. The schematic view still shows R1 = 2 kohm. |
| 3_Team3_SSPD_PhaseSync/5_VCO_buffer | DONE, two versions | The diagram's 2-stage ring was built and swept. The 4-stage version is the one with phase noise, Monte Carlo, layout and the closed-loop run. |
| 3_Team3_SSPD_PhaseSync/6_Handover_controller | DONE | Lock after 8 in a row, unlock after N0 = 3. Needs the FLL dead zone at 2 codes (at 1 code the fast corner never locks). |
| 1_Team1_IDAC/1_idac_ctrl | DONE | Verilog; RTL and gate-level tests; placed and routed. |
| 1_Team1_IDAC/2_IDAC_S_IDAC | DONE, with open items | Current DAC +/-31 x 60 uA and the S_IDAC switch to VCTRL. Extra checks: leakage 670 / 2008 / 171 nA at TT / SS / FF against the runbook's 5 nA (fails); step glitch on 15 to 16 of 33 / 93 / 15 mV on 76.5 pF; full-scale steps overshoot 30 to 60 %. A 1-cycle force pulse during bias shutdown breaks one guard check (one-line fix noted in the report, idac_ctrl.v unchanged). |
| 2_Team2_TDC_FLL/1_Divider_div32 | DONE | TSPC divide-by-32 with layout. |
| 2_Team2_TDC_FLL/2_div2_div2_update_clock | DONE | Two TSPC stages, 75 MHz to 18.75 MHz. The digital top still uses the slot counter tdc_slot.v for the same update rate. |
| 2_Team2_TDC_FLL/3_SRO_TDC | DONE | 12.5 ps on the F_DIV window, 10-bit code. |
| 2_Team2_TDC_FLL/4_Freq_counter | DONE | W = 16 to 1024 reference cycles; tested together with the coarse SAR. The digital top does not use it yet. |
| 2_Team2_TDC_FLL/5_Coarse_SAR | DONE | 5 bits in 6 windows using the frequency counter. The digital top still searches the band with fll_ctrl.v (TDC code). |
