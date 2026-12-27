# Work sorted by the team block diagram

Each block folder: README.md (state and results), code/, schematics/, screenshots/, plots/, results/, and cadence_results/ or drc_lvs/ where they apply.
Every block is done in Cadence. Only the assembled digital top is in OpenROAD: 0_Whole_system/openroad_dig_top.
All schematics are transistor-level drawings from Virtuoso (library DVD_PBL_FINAL): sch_ in colour, bw_ in black.

| Block | State | Note |
|---|---|---|
| 3_Team3_SSPD_PhaseSync/1_Ref_BUF | DONE | AC-coupled self-biased inverter chain, 40 MHz sine to square. No layout (has R and C). |
| 3_Team3_SSPD_PhaseSync/2_SSPD_QSSPD | SIMULATED ALONE | Four 100 fF samplers (I and Q) and a region comparator. The closed-loop run in 0_Whole_system still uses the earlier I-only sampler. |
| 3_Team3_SSPD_PhaseSync/3_PG_VIC | SIMULATED ALONE | Transistor pulse generator and V-to-I with output steering; V-to-I layout passes DRC and LVS. The closed-loop run still uses the behavioural pulse. |
| 3_Team3_SSPD_PhaseSync/4_Loop_filter | DONE | Value as in the diagram. |
| 3_Team3_SSPD_PhaseSync/5_VCO_buffer | DONE, two versions | The diagram's 2-stage ring was built and swept. The 4-stage version is the one with phase noise, Monte Carlo, layout and the closed-loop run. |
| 3_Team3_SSPD_PhaseSync/6_Handover_controller | DONE | Lock after 8 in a row, unlock after N0 = 3. Needs the FLL dead zone at 2 codes (at 1 code the fast corner never locks). Built in Cadence. |
| 1_Team1_IDAC/1_idac_ctrl | FINAL | Verilog revision 3: the force-test fault is fixed. Random test of 200,000 cycles in two clocking styles passes on the Verilog and on the routed netlist. Built in Cadence (RTL Compiler, Encounter, 45 nm cells): 150 MHz met at the slow corner. |
| 1_Team1_IDAC/2_IDAC_S_IDAC | FINAL | Current DAC +/-31 x 60 uA with one 15 uA reference, enable and input pull-downs; S_IDAC switch to VCTRL. Complete layout (without its resistors and capacitors), DRC clean and LVS matched. Open: 15 to 16 glitch 16 / 44 / 7 mV against 4 mV; supply 160 uA against 150 uA. |
| 2_Team2_TDC_FLL/1_Divider_div32 | DONE | TSPC divide-by-32 with layout. |
| 2_Team2_TDC_FLL/2_div2_div2_update_clock | DONE | Two TSPC stages, 75 MHz to 18.75 MHz. The digital top still uses the slot counter tdc_slot.v for the same update rate; it was built in Cadence and a false window pulse was fixed. |
| 2_Team2_TDC_FLL/3_SRO_TDC | DONE | 12.5 ps on the F_DIV window, 10-bit code. Read-out (150 MHz met) and calibration built in Cadence. |
| 2_Team2_TDC_FLL/4_Freq_counter | DONE | W = 16 to 1024 reference cycles; tested together with the coarse SAR. The digital top does not use it yet. Built in Cadence. |
| 2_Team2_TDC_FLL/5_Coarse_SAR | DONE | 5 bits in 6 windows using the frequency counter. The digital top still searches the band with fll_ctrl.v (TDC code). |
