"""Full-system RTL simulation in Incisive. The analog parts are behavioural models filled with
Spectre-measured numbers: oscillator f(band) and K_VCO, SRO-T f(I), IDAC LSB current."""
import json, os, re, subprocess, sys
import numpy as np
from g90 import *

res = lambda f: os.path.join(ROOT, 'results', f)
sweep = json.load(open(res('sro_sweep.json')))
tdc = json.load(open(res('tdc.json')))
idac = json.load(open(res('idac.json')))


def tables(cn):
    mid = round(0.6 * CORNERS[cn][2], 3)
    band = sorted({r['code']: r['f'] for r in sweep if r['corner'] == cn and abs(r['vc'] - mid) < 1e-3}.items())
    codes, f = zip(*band)
    full = np.interp(range(32), codes, f) / 1e6
    # K_VCO from the points measured at one band with different VCTRL
    for c in (8, 31, 4, 16):
        pts = sorted((r['vc'], r['f']) for r in sweep if r['corner'] == cn and r['code'] == c)
        if len(pts) >= 2:
            kv = np.polyfit(*zip(*pts), 1)[0] / 1e6
            break
    il, di = tdc['trim']['il_uA'], tdc['trim']['di_uA']
    cur = np.array([r[0] * 1e6 for r in tdc['fi_' + cn]])
    fr = np.array([r[1] / 1e6 for r in tdc['fi_' + cn]])
    trim = lambda t: 1 + 0.025 * (t - 16)
    fl = [float(np.interp(il * trim(t), cur, fr)) for t in range(32)]
    fh = [float(np.interp(il * 1.0 + di * trim(t), cur, fr)) for t in range(32)]
    lsb = (idac[cn]['source']['lsb_uA'] + idac[cn]['sink']['lsb_uA']) / 2
    return full, kv, fl, fh, lsb * 1e-6 * 53.333e-9 / 76.5e-12


def tb(cn):
    full, kv, fl, fh, dv = tables(cn)
    init = ''.join('    band[%d] = %.2f; fl[%d] = %.2f; fh[%d] = %.2f;\n' % (i, full[i], i, fl[i], i, fh[i]) for i in range(32))
    return '''`timescale 1ns/1ps
module tb_system;
  real band[0:31], fl[0:31], fh[0:31];
  real KV = %.2f, DV = %.6f, v = 0.6, kick = 0.0, f = 2400.0, acc = 0.0, cacc = 0.0;
  reg ref_clk = 0, fdiv = 0, rst_n = 0, enable = 0, com = 0, strobe_d = 0;
  reg [6:0] q = 0; reg [9:0] ca = 0, cb = 0; reg [15:0] states = 0;
  wire strobe, tdc_in, vpreset, idac_en, r1_byp, ssl_en, locked, track, error;
  wire [4:0] trim_l, trim_d, coarse, up, dn; wire [7:0] nh, nr;
  dig_top dut(.ref_clk(ref_clk), .fdiv(fdiv), .rst_n(rst_n), .enable(enable), .strobe_d(strobe_d), .tap_q(q),
    .cnt_a(ca), .cnt_b(cb), .cal_states(states), .strobe(strobe), .tdc_in(tdc_in), .trim_l(trim_l), .trim_d(trim_d),
    .coarse(coarse), .vpreset(vpreset), .up(up), .dn(dn), .idac_en(idac_en), .r1_byp(r1_byp), .ssl_en(ssl_en),
    .com_qsspd(com), .locked(locked), .track(track), .error(error), .n_handover(nh), .n_relock(nr));
  always #12.5 ref_clk = ~ref_clk;
  function real fvco(input dummy); fvco = band[coarse] + KV * (v - 0.6) + kick; endfunction
  // divider output follows the oscillator
  // guard: before reset the band is unknown, which must not make a zero-delay clock
  always begin f = fvco(0); if (!(f > 500.0 && f < 8000.0)) f = 2400.0; #(16000.0 / f) fdiv = ~fdiv; end
  initial begin #900000 $display("RESULT global_timeout state=%%0d coarse=%%0d", dut.state, coarse); $finish; end
  // IDAC integrates into the 76.5 pF filter; SSL holds the phase-locked voltage
  always @(posedge fdiv) begin
    if (vpreset) v = 0.6;
    else if (!ssl_en) v = v + DV * ($itor(up) - $itor(dn)) / 4.0;
    if (v > 1.2) v = 1.2; if (v < 0.0) v = 0.0;
  end
  always @(posedge ref_clk) begin
    if (ssl_en) begin
      if (fvco(0) - 2400.0 < 12.0 && fvco(0) - 2400.0 > -12.0) v = v + 0.2 * (2400.0 - fvco(0)) / KV;
    end
    com <= ssl_en && (fvco(0) - 2400.0 > 12.0 || fvco(0) - 2400.0 < -12.0);
  end
  // calibration path: ring state counter seen by the reference clock
  always @(negedge ref_clk) begin
    cacc = cacc + 14.0 * (tdc_in ? fh[trim_d] : fl[trim_l]) * 0.025;
    states = $rtoi(cacc);
  end
  // TDC sampling: states advanced over one update = 14*(f_L*128 + (f_H-f_L)*16)/f_vco
  integer tot, ph, cyc, k;
  always @(posedge strobe) begin
    acc = acc + 14.0 * (fl[trim_l] * 128.0 + (fh[trim_d] - fl[trim_l]) * 16.0) / fvco(0);
    tot = $rtoi(acc) %% 14336; ph = tot %% 14; cyc = tot / 14;
    for (k = 0; k < 7; k = k + 1) q[k] = ((ph <= 7) ? (k < ph) : (k >= ph - 7)) ^ (k[0]);
    ca = cyc; cb = cyc + (ph >= 7);
    #3 strobe_d = 1; #3 strobe_d = 0;
  end
  real t0; integer ok;
  task wait_track(input real limit_us);
    begin
      t0 = $realtime; ok = 0;
      fork : w
        begin wait (track); ok = 1; disable w; end
        begin #(limit_us * 1000.0) disable w; end
        begin wait (error); disable w; end
      join
    end
  endtask
  task report(input [255:0] what);
    $display("RESULT %%0s: track=%%0d error=%%0d time_us=%%0.2f band=%%0d vctrl=%%0.3f f_MHz=%%0.1f fcw=%%0d handovers=%%0d relocks=%%0d",
             what, track, error, ($realtime - t0) / 1000.0, coarse, v, fvco(0), dut.fcw_eff, nh, nr);
  endtask
  initial begin
%s    #100 rst_n = 1; #100 enable = 1;
    wait_track(150.0); report("power_up");
    if (ok) begin
      #3000 kick = -30.0; #200; wait_track(60.0); report("kick_-30MHz");
      #3000 kick = kick + 45.0; #200; wait_track(60.0); report("kick_+45MHz");
      #3000 kick = kick - 150.0; #200; wait_track(80.0); report("kick_-150MHz");
    end
    $finish;
  end
endmodule
''' % (kv, dv, init)


if __name__ == '__main__':
    O = ['-o', 'BatchMode=yes', '-o', 'LogLevel=ERROR']
    rtl = os.path.join(ROOT, 'rtl')
    out = []
    for cn in sys.argv[1:] or ['TT', 'FF', 'SS']:
        open(os.path.join(rtl, 'tb_system_%s.v' % cn), 'w', newline='\n').write(tb(cn))
        files = ['tb_system_%s.v' % cn, 'dig_top.v', 'tdc_slot.v', 'tdc_cal.v', 'tdc_readout.v', 'fll_ctrl.v',
                 'idac_ctrl.v', 'idac_err_dec.v', 'handover_fsm.v']
        ssh('mkdir -p dvd_pbl_g90/rtl')
        subprocess.run(['scp', '-O', '-q'] + O + files + [VM + ':dvd_pbl_g90/rtl/'], check=True, cwd=rtl)
        r = ssh('source ~/.bashrc >/dev/null 2>&1; cd dvd_pbl_g90/rtl && timeout 900 irun -timescale 1ns/1ps %s 2>&1; rm -rf INCA_libs' % ' '.join(files))
        open(os.path.join(ROOT, 'logs', 'system_%s.log' % cn), 'w').write(r.stdout)
        lines = [l for l in r.stdout.splitlines() if l.startswith('RESULT') or '*E' in l or '*F' in l]
        print(cn, *lines[:12], sep='\n  ', flush=True)
        out += [cn] + lines
    open(res('system.txt'), 'w').write('\n'.join(out) + '\n')
