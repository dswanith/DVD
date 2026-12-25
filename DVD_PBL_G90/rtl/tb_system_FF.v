`timescale 1ns/1ps
module tb_system;
  real band[0:31], fl[0:31], fh[0:31];
  real KV = 252.99, DV = 0.042501, v = 0.6, kick = 0.0, f = 2400.0, acc = 0.0, cacc = 0.0;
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
  initial begin #900000 $display("RESULT global_timeout state=%0d coarse=%0d", dut.state, coarse); $finish; end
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
    tot = $rtoi(acc) % 14336; ph = tot % 14; cyc = tot / 14;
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
    $display("RESULT %0s: track=%0d error=%0d time_us=%0.2f band=%0d vctrl=%0.3f f_MHz=%0.1f fcw=%0d handovers=%0d relocks=%0d",
             what, track, error, ($realtime - t0) / 1000.0, coarse, v, fvco(0), dut.fcw_eff, nh, nr);
  endtask
  initial begin
    band[0] = 2158.94; fl[0] = 424.78; fh[0] = 1108.15;
    band[1] = 2265.35; fl[1] = 439.63; fh[1] = 1125.42;
    band[2] = 2371.75; fl[2] = 454.40; fh[2] = 1142.69;
    band[3] = 2478.16; fl[3] = 469.16; fh[3] = 1159.95;
    band[4] = 2584.56; fl[4] = 483.93; fh[4] = 1177.22;
    band[5] = 2690.97; fl[5] = 498.70; fh[5] = 1194.49;
    band[6] = 2797.37; fl[6] = 513.47; fh[6] = 1211.76;
    band[7] = 2903.78; fl[7] = 528.24; fh[7] = 1229.02;
    band[8] = 3010.18; fl[8] = 543.00; fh[8] = 1246.29;
    band[9] = 3099.54; fl[9] = 557.77; fh[9] = 1263.56;
    band[10] = 3188.90; fl[10] = 572.54; fh[10] = 1280.83;
    band[11] = 3278.26; fl[11] = 586.79; fh[11] = 1298.09;
    band[12] = 3367.62; fl[12] = 600.72; fh[12] = 1315.36;
    band[13] = 3456.98; fl[13] = 614.64; fh[13] = 1332.63;
    band[14] = 3546.34; fl[14] = 628.56; fh[14] = 1349.90;
    band[15] = 3635.70; fl[15] = 642.49; fh[15] = 1367.16;
    band[16] = 3725.06; fl[16] = 656.41; fh[16] = 1382.81;
    band[17] = 3802.60; fl[17] = 670.34; fh[17] = 1398.41;
    band[18] = 3880.14; fl[18] = 684.26; fh[18] = 1414.01;
    band[19] = 3957.68; fl[19] = 698.18; fh[19] = 1429.61;
    band[20] = 4035.22; fl[20] = 712.11; fh[20] = 1445.21;
    band[21] = 4112.76; fl[21] = 726.03; fh[21] = 1460.81;
    band[22] = 4190.30; fl[22] = 739.96; fh[22] = 1476.40;
    band[23] = 4267.84; fl[23] = 753.88; fh[23] = 1492.00;
    band[24] = 4345.38; fl[24] = 767.80; fh[24] = 1507.60;
    band[25] = 4414.90; fl[25] = 780.95; fh[25] = 1523.20;
    band[26] = 4484.41; fl[26] = 793.96; fh[26] = 1538.80;
    band[27] = 4553.93; fl[27] = 806.96; fh[27] = 1554.40;
    band[28] = 4623.44; fl[28] = 819.97; fh[28] = 1570.00;
    band[29] = 4692.96; fl[29] = 832.98; fh[29] = 1585.60;
    band[30] = 4762.47; fl[30] = 845.99; fh[30] = 1601.20;
    band[31] = 4831.99; fl[31] = 859.00; fh[31] = 1616.80;
    #100 rst_n = 1; #100 enable = 1;
    wait_track(150.0); report("power_up");
    if (ok) begin
      #3000 kick = -30.0; #200; wait_track(60.0); report("kick_-30MHz");
      #3000 kick = kick + 45.0; #200; wait_track(60.0); report("kick_+45MHz");
      #3000 kick = kick - 150.0; #200; wait_track(80.0); report("kick_-150MHz");
    end
    $finish;
  end
endmodule
