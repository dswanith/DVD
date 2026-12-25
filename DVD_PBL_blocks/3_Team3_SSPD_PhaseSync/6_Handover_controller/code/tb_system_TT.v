`timescale 1ns/1ps
module tb_system;
  real band[0:31], fl[0:31], fh[0:31];
  real KV = 168.53, DV = 0.042321, v = 0.6, kick = 0.0, f = 2400.0, acc = 0.0, cacc = 0.0;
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
    band[0] = 1873.65; fl[0] = 422.21; fh[0] = 1033.99;
    band[1] = 1960.69; fl[1] = 435.92; fh[1] = 1048.79;
    band[2] = 2047.73; fl[2] = 449.52; fh[2] = 1063.59;
    band[3] = 2134.77; fl[3] = 463.12; fh[3] = 1078.38;
    band[4] = 2221.81; fl[4] = 476.72; fh[4] = 1093.18;
    band[5] = 2300.28; fl[5] = 490.33; fh[5] = 1107.98;
    band[6] = 2378.75; fl[6] = 503.93; fh[6] = 1122.77;
    band[7] = 2457.21; fl[7] = 517.53; fh[7] = 1137.57;
    band[8] = 2535.68; fl[8] = 531.14; fh[8] = 1152.37;
    band[9] = 2609.71; fl[9] = 544.74; fh[9] = 1167.16;
    band[10] = 2680.55; fl[10] = 558.34; fh[10] = 1181.96;
    band[11] = 2751.39; fl[11] = 571.35; fh[11] = 1196.76;
    band[12] = 2822.23; fl[12] = 583.98; fh[12] = 1211.55;
    band[13] = 2888.14; fl[13] = 596.61; fh[13] = 1226.35;
    band[14] = 2954.06; fl[14] = 609.24; fh[14] = 1241.15;
    band[15] = 3019.97; fl[15] = 621.87; fh[15] = 1255.94;
    band[16] = 3085.89; fl[16] = 634.50; fh[16] = 1269.00;
    band[17] = 3144.89; fl[17] = 647.13; fh[17] = 1282.01;
    band[18] = 3203.89; fl[18] = 659.76; fh[18] = 1295.03;
    band[19] = 3262.89; fl[19] = 672.39; fh[19] = 1308.04;
    band[20] = 3321.89; fl[20] = 685.02; fh[20] = 1321.05;
    band[21] = 3380.89; fl[21] = 697.65; fh[21] = 1334.06;
    band[22] = 3439.89; fl[22] = 710.28; fh[22] = 1347.08;
    band[23] = 3498.89; fl[23] = 722.91; fh[23] = 1360.09;
    band[24] = 3557.89; fl[24] = 735.54; fh[24] = 1373.10;
    band[25] = 3610.01; fl[25] = 747.18; fh[25] = 1386.12;
    band[26] = 3662.12; fl[26] = 758.65; fh[26] = 1399.13;
    band[27] = 3714.24; fl[27] = 770.12; fh[27] = 1412.14;
    band[28] = 3766.36; fl[28] = 781.60; fh[28] = 1425.15;
    band[29] = 3818.47; fl[29] = 793.07; fh[29] = 1438.17;
    band[30] = 3870.59; fl[30] = 804.54; fh[30] = 1451.18;
    band[31] = 3922.71; fl[31] = 816.01; fh[31] = 1464.19;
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
