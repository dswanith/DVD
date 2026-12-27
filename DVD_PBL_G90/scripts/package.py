"""Sort the deliverables into one folder per block and zip the project."""
import glob, os, shutil, zipfile
from g90 import ROOT

BLOCKS = {
    '1_Oscillator_SRO': dict(
        about='4-stage current-fed ring, 5-bit band switching plus fine control. See REPORT.md sections 2 and 3.',
        files=['screenshots/sch_stage.png', 'screenshots/sch_sro_v.png', 'screenshots/sch_inv.png', 'screenshots/sch_tapinv.png', 'screenshots/lay_stage.png', 'screenshots/lay_inv.png',
               'screenshots/lay_tapinv.png', 'results/mc_osc.json', 'figures/osc_*.png',
               'screenshots/wave_osc.png', 'results/sro_sweep.txt', 'results/ring_limit.json', 'results/pnoise.json',
               'results/sro_tune*.txt', 'results/sro_sweep_v1.txt', 'scripts/sro.py']),
    '2_TDC': dict(
        about='7-stage switched ring, sense-amplifier flip-flops, readout and calibration Verilog.',
        files=['screenshots/sch_ring7.png', 'screenshots/sch_saff.png', 'screenshots/wave_saff.png', 'screenshots/lay_saff.png', 'results/mc_saff.json',
               'results/mc_tdc.json', 'figures/tdc_ring.png', 'results/tdc.txt',
               'results/tdc_corners.json', 'scripts/tdc.py', 'rtl/tdc_readout.v', 'rtl/tdc_cal.v', 'rtl/tdc_slot.v']),
    '3_FLL_IDAC_Divider': dict(
        about='Divide-by-32, 5-bit plus sign current DAC, loop filter, and the two FLL controllers.',
        files=['screenshots/sch_tspc2.png', 'screenshots/sch_div32.png', 'screenshots/sch_unit_*.png', 'screenshots/sch_drv_*.png',
               'screenshots/sch_idac_core.png', 'screenshots/sch_loop_filter.png', 'screenshots/wave_div32.png',
               'screenshots/wave_idac.png', 'screenshots/lay_tspc2.png', 'screenshots/lay_div32.png', 'screenshots/lay_unit_*.png',
               'screenshots/lay_drv_*.png', 'results/mc_idac.json', 'figures/idac_compliance.png', 'screenshots/wave_loopfilter.png', 'results/div32.txt', 'results/idac.txt',
               'results/extra_blocks.txt', 'scripts/div.py', 'scripts/idac.py', 'rtl/idac_ctrl.v', 'rtl/idac_err_dec.v',
               'rtl/fll_ctrl.v', 'rtl/tb_idac.v']),
    '4_Handover_and_System': dict(
        about='Handover FSM, digital top, whole-system test. The phase detector (sspd) is a placeholder for Team 3.',
        files=['rtl/handover_fsm.v', 'rtl/dig_top.v', 'rtl/tb_blocks.v', 'rtl/tb_system_*.v', 'results/system.txt',
               'screenshots/sch_sspd.png', 'scripts/system.py', 'results/loop_*', 'figures/closed_loop.png', 'logs/gls_*.log', 'scripts/loop.py', 'scripts/fll_beh.va']),
    '6_Analog_Layout_DRC_LVS': dict(
        about='Script-generated GPDK090 layouts of 10 cells with Assura DRC and LVS reports.',
        files=['scripts/layout.py', 'screenshots/lay_*.png'], trees=['layout/reports']),
    '5_Synthesis_PlaceRoute': dict(
        about='OpenROAD, sky130hd. One folder per design: netlist, DEF, reports, layout pictures.',
        files=['openroad/run_flow.sh', 'openroad/install.sh', 'openroad/def2gds.py', 'openroad/gls.sh', 'openroad/gls_prep.py'],
        trees=['openroad/results', 'openroad/results_150MHz']),
}


def main():
    out = os.path.join(ROOT, 'blocks')
    shutil.rmtree(out, ignore_errors=True)      # only this script's own output folder
    for name, b in BLOCKS.items():
        d = os.path.join(out, name)
        os.makedirs(d)
        for pat in b['files']:
            hits = glob.glob(os.path.join(ROOT, pat))
            if not hits:
                print('missing:', pat)
            for f in hits:
                shutil.copy(f, d)
        for t in b.get('trees', []):
            shutil.copytree(os.path.join(ROOT, t), os.path.join(d, os.path.basename(t)))
        open(os.path.join(d, 'README.txt'), 'w').write(b['about'] + '\n')
    z = os.path.join(os.path.dirname(ROOT), 'Zips', 'DVD_PBL_G90_final.zip')
    with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED, strict_timestamps=False) as zf:
        for r, dirs, files in os.walk(ROOT):
            dirs[:] = [x for x in dirs if x not in ('__pycache__', 'raw_tmp', 'preview')]
            for f in files:
                zf.write(os.path.join(r, f), os.path.relpath(os.path.join(r, f), os.path.dirname(ROOT)))
    print(z, round(os.path.getsize(z) / 1e6, 1), 'MB')


if __name__ == '__main__':
    main()
