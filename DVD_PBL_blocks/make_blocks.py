"""One folder per box of the team block diagram, each with code/ schematics/ screenshots/ plots/ results/
(plus place_route/ and drc_lvs/ where they exist), then a zip. Re-run any time."""
import re
import glob, json, os, shutil, zipfile

SRC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'DVD_PBL_G90')
OUT = os.path.dirname(os.path.abspath(__file__))
T1, T2, T3 = '1_Team1_IDAC/', '2_Team2_TDC_FLL/', '3_Team3_SSPD_PhaseSync/'


def J(name):
    p = os.path.join(SRC, 'results', name)
    return json.load(open(p)) if os.path.exists(p) else None


def have(rel):
    return bool(glob.glob(os.path.join(SRC, rel)))


def sch(*c):
    return ' '.join('schematics/%s_%s.png' % (k, x) for x in c for k in ('sch', 'bw'))


def lay(*c):
    return ' '.join('screenshots/lay_%s.png' % x for x in c)


def net(*n):
    return ' '.join('netlists/%s.scs' % x for x in n)


def pr(*d):
    return ' '.join('openroad/results/%s/*' % x for x in d)


def cad(*d):
    """Cadence build of digital blocks: scripts, reports, netlist and layout picture."""
    q = 'cadence_digital/block_*.tcl cadence_digital/run_block.sh cadence_digital/sim_blocks.sh cadence_digital/cell_models.py cadence_digital/results/simb.txt'
    return ' '.join([q] + ['cadence_digital/results/%s/*.* screenshots/lay_%s_encounter.png' % (x, x) for x in d])


def c_sim(*names):
    """Incisive results of the routed netlists, next to the Verilog ones."""
    t = open(os.path.join(SRC, 'cadence_digital', 'results', 'simb.txt')).read()
    return '\n'.join('%s:\n%s' % (k + ' ' + n, '\n'.join(l for l in re.findall(r'== %s_%s\n(.*?)(?=\n==|\Z)' % (k, n), t, re.S)[0].split('\n') if 'window W' not in l))
                     for n in names for k in ('rtl', 'net'))


def rep(*c):
    return ' '.join('layout/reports/%s_%s/*' % (x, k) for x in c for k in ('drc', 'lvs'))


# ---- result lines, read from the result files so that nothing is typed by hand ----
def t_ref():
    d = J('diag_ref.json')
    return '\n'.join('%s: %.2f MHz, duty %.1f %%, rise %.0f ps' % (k, v['f_MHz'], v['duty_pct'], v['rise_ps'])
                     for k, v in d.items()) if d else 'No result.'


def t_pd():
    d = J('diag_pd.json')
    if not d:
        return 'No result: the phase-detector simulation did not finish.'
    s, g, v = d['sspd'], d['pg'], d['vic']
    return ('SSPD+QSSPD (100 fF): slope %.3f V/rad, peak %.3f V, lock point offset %d deg, region comparator correct at %s\n'
            'Pulse generator: %.0f fF delay capacitors; width TT/SS/FF %.2f / %.2f / %.2f ns (target 2 ns)\n'
            'V-to-I: bias %.1f uA; gain TT/SS/FF %.1f / %.1f / %.1f uA/rad (target 15.48; highest reached in the sweep %.1f)\n'
            'V-to-I offset current TT/SS/FF %.2f / %.2f / %.2f uA' %
            (s['slope_V_per_rad'], s['peak_diff_V'], s['lock_phase_offset_deg'], s['comparator_correct'], g['delay_cap_fF'],
             g['width_ns_TT'], g['width_ns_SS'], g['width_ns_FF'], v['chosen_ibias_uA'], v['gain_uA_per_rad_TT'],
             v['gain_uA_per_rad_SS'], v['gain_uA_per_rad_FF'], v['max_reached_uA_per_rad'], v['offset_uA_TT'],
             v['offset_uA_SS'], v['offset_uA_FF']))


def t_lf():
    d = J('diag_lf.json')
    return ('R1 1.90 kohm, 76.5 pF. Loop bandwidth %.2f MHz, phase margin %.0f deg (calculated with 15.48 uA/rad and 168 MHz/V)\n'
            'Preset to mid-rail TT/SS/FF %.0f / %.0f / %.0f ns; capacitance measured %.1f pF' %
            (d['loop_bandwidth_MHz'], d['phase_margin_deg'], d['preset_ns_TT'], d['preset_ns_SS'], d['preset_ns_FF'],
             d['C_measured_pF_TT']))


def t_sidac():
    d = J('diag_sidac.json')
    return '\n'.join('%s: on-resistance %.0f ohm max, drop at 61 uA %.1f mV, off leakage %.2f uA max' %
                     (c, d[c]['on_resistance_max_ohm'], d[c]['drop_at_61uA_max_mV'], d[c]['off_leakage_max_nA'] / 1000)
                     for c in ('TT', 'SS', 'FF'))


def t_div4():
    d = J('diag_div4.json')
    return '\n'.join('%s: output %.3f MHz, %.1f uA' % (c, d[c]['out_MHz'], d[c]['current_uA']) for c in ('TT', 'SS', 'FF'))


def t_vco2():
    d = J('vco2.json')
    if not d:
        return '2-stage sweep: no result.'
    return '2-stage VCO (latch ratio %.2f, %.0f fF load):\n' % (d['latch_ratio'], d['load_fF']) + '\n'.join(
        '  %s: %.2f to %.2f GHz, fine gain %.0f MHz/V' % (c, d['range_GHz_' + c][0], d['range_GHz_' + c][1],
                                                          d['kvco_MHz_per_V_' + c]) for c in ('TT', 'SS', 'FF'))


def t_log(rel, keep=''):
    p = os.path.join(SRC, rel)
    if not os.path.exists(p):
        return 'No log.'
    return '\n'.join(x for x in open(p).read().split('\n') if x.startswith('RESULT') and keep in x).replace('RESULT ', '')


# folder: (state, note, result text, files)
B = {
 T3 + '1_Ref_BUF': ('DONE', 'AC-coupled self-biased inverter chain, 40 MHz sine to square. No layout (has R and C).', t_ref,
     sch('ref_buf') + ' screenshots/wave_ref_buf.png figures/diag_ref.png results/diag_ref.json '
     'scripts/diag.py scripts/gen_diag.py ' + net('diag_ref_*')),
 T3 + '2_SSPD_QSSPD': ('SIMULATED ALONE', 'Four 100 fF samplers (I and Q) and a region comparator. The closed-loop run in '
     '0_Whole_system still uses the earlier I-only sampler.', t_pd,
     sch('sspd_iq', 'saff') + ' screenshots/wave_sspd.png figures/diag_pd.png results/diag_pd.json scripts/diag.py '
     + net('diag_sspd')),
 T3 + '3_PG_VIC': ('SIMULATED ALONE', 'Transistor pulse generator and V-to-I with output steering; V-to-I layout passes DRC '
     'and LVS. The closed-loop run still uses the behavioural pulse.', t_pd,
     sch('pg', 'vic') + ' screenshots/wave_pg.png ' + lay('vic') + ' figures/diag_pd.png results/diag_pd.json '
     'scripts/diag.py ' + net('diag_pg_*', 'diag_vic_*') + ' ' + rep('vic')),
 T3 + '4_Loop_filter': ('DONE', 'Value as in the diagram.', t_lf,
     sch('loop_filter') + ' screenshots/wave_loopfilter_1k9.png screenshots/wave_loopfilter.png figures/diag_lf.png '
     'results/diag_lf.json scripts/diag.py scripts/extra.py ' + net('diag_lf_*')),
 T3 + '5_VCO_buffer': ('DONE, two versions', 'The diagram\'s 2-stage ring was built and swept. The 4-stage version is the '
     'one with phase noise, Monte Carlo, layout and the closed-loop run.', t_vco2,
     sch('sro_v', 'stage') + ' screenshots/wave_vco2.png screenshots/wave_osc.png ' +
     lay('stage', 'inv', 'tapinv') + ' figures/vco2_tuning.png figures/osc_*.png results/vco2.json results/sro_sweep.txt '
     'results/pnoise.json results/mc_osc.json scripts/vco2.py scripts/sro.py ' + net('vco2_TT_8_60_12') + ' ' +
     rep('stage', 'inv', 'tapinv')),
 T3 + '6_Handover_controller': ('DONE', 'Lock after 8 in a row, unlock after N0 = 3. Needs the FLL dead zone at 2 codes '
     '(at 1 code the fast corner never locks). Built in Cadence.', lambda: c_sim('blocks', 'system_TT', 'system_SS', 'system_FF'),
     'rtl/handover_fsm.v rtl/dig_top.v rtl/tb_blocks.v rtl/tb_system_*.v ' + cad('handover_fsm')),
 T1 + '1_idac_ctrl': ('FINAL', 'Verilog revision 3: the force-test fault is fixed. Random test of 200,000 cycles in two clocking styles passes on the '
     'Verilog and on the routed netlist. Built in Cadence (RTL Compiler, Encounter, 45 nm cells): 150 MHz met at the slow corner.', lambda: open(os.path.join(SRC, 'cadence_digital', 'results', 'sim.txt')).read(),
     'rtl/idac_ctrl.v rtl/idac_err_dec.v rtl/tb_idac.v rtl/tb_idac_guard.v logs/rtl_irun.log '
     'schematics/logic_idac_*.png scripts/sheets_logic.py scripts/sheets_gates.py '
     + 'cadence_digital/*.tcl cadence_digital/*.sh cadence_digital/dec_wrap.v cadence_digital/*.py cadence_digital/results/m150/*.* cadence_digital/results/sim.txt screenshots/lay_idac_ctrl_encounter.png ' + sch('g_dffr', 'g_xor2', 'g_mux2', 'g_nand2', 'g_nor2', 'g_inv') + ''),
 T1 + '2_IDAC_S_IDAC': ('FINAL', 'Current DAC +/-31 x 60 uA with one 15 uA reference, enable and input pull-downs; S_IDAC switch to VCTRL. Complete '
     'layout (without its resistors and capacitors), DRC clean and LVS matched. Open: 15 to 16 glitch 16 / 44 / 7 mV against 4 mV; supply 160 uA against 150 uA.',
     lambda: open(os.path.join(SRC, 'results', 'idac2_dc.json')).read() + '\n' + open(os.path.join(SRC, 'results', 'idac2_tran.json')).read() + '\nS_IDAC switch:\n' + t_sidac(),
     sch('idac_top', 'idac_bias', 'idac_bit', 's_idac') + ' screenshots/lay_idac_*.png screenshots/lay_s_idac.png screenshots/wave_sidac.png '
     'figures/idac2_*.png figures/diag_sidac.png results/idac2_*.json results/idac2_*.csv results/diag_sidac.json '
     'IDAC_report/IDAC_Report.pdf IDAC_report/IDAC_Report.md scripts/idac2.py scripts/idac2_size.py scripts/idac2_char.py scripts/idac2_figs.py '
     'scripts/sheets_idac.py scripts/draft.py scripts/layout_idac.py layout/reports_final/*/* layout/reports_final/*.cdl netlists/id2_*.scs'),
 T2 + '1_Divider_div32': ('DONE', 'TSPC divide-by-32 with layout.', lambda: open(os.path.join(SRC, 'results', 'div32.txt')).read().strip(),
     sch('div32', 'tspc2') + ' ' + lay('div32', 'tspc2') + ' screenshots/wave_div32.png results/div32.txt scripts/div.py ' + rep('div32', 'tspc2')),
 T2 + '2_div2_div2_update_clock': ('DONE', 'Two TSPC stages, 75 MHz to 18.75 MHz. The digital top still uses the slot '
     'counter tdc_slot.v for the same update rate; it was built in Cadence and a false window pulse was fixed.', t_div4,
     sch('tspc2') + ' screenshots/wave_div4.png figures/diag_div4.png results/diag_div4.json scripts/diag.py rtl/tdc_slot.v '
     + net('diag_div4_*') + ' rtl/tb_slot.v ' + cad('tdc_slot')),
 T2 + '3_SRO_TDC': ('DONE', '12.5 ps on the F_DIV window, 10-bit code. Read-out (150 MHz met) and calibration built in Cadence.',
     lambda: open(os.path.join(SRC, 'results', 'tdc.txt')).read().strip() + '\n\n' + c_sim('blocks'),
     sch('ring7', 'saff') + ' ' + lay('saff') + ' screenshots/wave_saff.png figures/tdc_ring.png results/tdc.txt results/tdc_corners.json '
     'results/mc_tdc.json results/mc_saff.json scripts/tdc.py rtl/tdc_readout.v rtl/tdc_cal.v logs/gls_blocks.log ' + rep('saff') + ' rtl/tb_blocks.v ' + cad('tdc_readout', 'tdc_cal')),
 T2 + '4_Freq_counter': ('DONE', 'W = 16 to 1024 reference cycles; tested together with the coarse SAR. The digital top '
     'does not use it yet. Built in Cadence.', lambda: t_log('logs/blk_coarse.log', 'window'),
     'rtl/freq_counter.v rtl/tb_coarse.v logs/blk_coarse.log ' + cad('freq_counter')),
 T2 + '5_Coarse_SAR': ('DONE', '5 bits in 6 windows using the frequency counter. The digital top still searches the band '
     'with fll_ctrl.v (TDC code).', lambda: c_sim('coarse'),
     'rtl/coarse_sar.v rtl/freq_counter.v rtl/tb_coarse.v rtl/fll_ctrl.v logs/blk_coarse.log ' + cad('coarse_sar', 'fll_ctrl')),
}

KIND = {'.v': 'code', '.py': 'code', '.va': 'code', '.sh': 'code', '.scs': 'code'}


def place(d, pat, path):
    name, ext = os.path.basename(path), os.path.splitext(path)[1]
    if pat.startswith('openroad'):
        return os.path.join(d, 'place_route', os.path.basename(os.path.dirname(path)))
    if pat.startswith('cadence_digital'):
        return os.path.join(d, 'cadence_results', '' if 'sim' in pat else os.path.basename(os.path.dirname(path))) if 'results' in pat else os.path.join(d, 'cadence_scripts')
    if pat.endswith('.cdl'):
        return os.path.join(d, 'drc_lvs')
    if pat.startswith('layout/reports'):
        return os.path.join(d, 'drc_lvs', os.path.basename(os.path.dirname(path)))
    if pat.startswith('IDAC_report/fig'):
        return os.path.join(d, 'plots')
    if pat.startswith('IDAC_report'):
        return os.path.join(d, 'report')
    if pat.startswith('schematics'):
        return os.path.join(d, 'schematics')
    if pat.startswith('screenshots'):
        return os.path.join(d, 'screenshots')
    if pat.startswith('figures'):
        return os.path.join(d, 'plots')
    return os.path.join(d, KIND.get(ext, 'results'))


for t in (T1, T2, T3, '0_Whole_system'):
    shutil.rmtree(os.path.join(OUT, t), ignore_errors=True)      # only this script's own output
rows, missing = [], []
for name, (state, note, result, files) in B.items():
    d = os.path.join(OUT, *name.split('/'))
    os.makedirs(d, exist_ok=True)
    count = {}
    for pat in files.split():
        hits = [h for h in glob.glob(os.path.join(SRC, pat)) if os.path.isfile(h)]
        if not hits:
            missing.append((name, pat))
        for h in hits:
            sub = place(d, pat, h)
            os.makedirs(sub, exist_ok=True)
            shutil.copy(h, sub)
            key = os.path.relpath(sub, d).split(os.sep)[0]
            count[key] = count.get(key, 0) + 1
    try:
        text = result()
    except Exception as e:
        text = 'No result (%r).' % e
    open(os.path.join(d, 'README.md'), 'w', encoding='utf-8').write(
        '# %s\n\n**%s.** %s\n\n## Results\n```\n%s\n```\n' % (name.split('/')[-1], state, note, text))
    rows.append('| %s | %s | %s |' % (name, state, note))
    print('%-46s %s' % (name, ' '.join('%s:%d' % kv for kv in sorted(count.items()))))

system = os.path.join(OUT, '0_Whole_system')
os.makedirs(system, exist_ok=True)
for f in ('REPORT.pdf', 'figures/closed_loop.png', 'results/system.txt', 'rtl/dig_top.v', 'netlists/loop_TT.scs',
          'scripts/loop.py', 'scripts/fll_beh.va'):
    shutil.copy(os.path.join(SRC, f), system)
shutil.copytree(os.path.join(SRC, 'openroad', 'results', 'dig_top'), os.path.join(system, 'openroad_dig_top'))
open(os.path.join(OUT, 'INDEX.md'), 'w', encoding='utf-8').write(
    '# Work sorted by the team block diagram\n\nEach block folder: README.md (state and results), code/, schematics/, '
    'screenshots/, plots/, results/, and cadence_results/ or drc_lvs/ where they apply.\nEvery block is done in Cadence. Only the assembled digital top is in OpenROAD: 0_Whole_system/openroad_dig_top.\n'
    'All schematics are transistor-level drawings from Virtuoso (library DVD_PBL_FINAL): sch_ in colour, bw_ in black.\n\n'
    '| Block | State | Note |\n|---|---|---|\n' + '\n'.join(rows) + '\n')

z = os.path.join(os.path.dirname(OUT), 'Zips', 'DVD_PBL_blocks.zip')
with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED) as zf:
    for r, dirs, files in os.walk(OUT):
        for f in files:
            if f != 'make_blocks.py':
                zf.write(os.path.join(r, f), os.path.relpath(os.path.join(r, f), os.path.dirname(OUT)))
print('missing:', missing)
print(z, round(os.path.getsize(z) / 1e6, 1), 'MB')
