`timescale 1ns/1ps
module tb_system;
  real band[0:31], fl[0:31], fh[0:31];
  real KV = 25.16, DV = 0.042886, v = 0.6, kick = 0.0, f = 2400.0, acc = 0.0, cacc = 0.0;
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
    band[0] = 1450.50; fl[0] = 375.85; fh[0] = 863.23;
    band[1] = 1507.25; fl[1] = 387.29; fh[1] = 874.40;
    band[2] = 1564.01; fl[2] = 398.63; fh[2] = 885.57;
    band[3] = 1620.76; fl[3] = 409.97; fh[3] = 896.74;
    band[4] = 1677.52; fl[4] = 421.31; fh[4] = 907.91;
    band[5] = 1734.27; fl[5] = 432.64; fh[5] = 919.08;
    band[6] = 1791.03; fl[6] = 443.98; fh[6] = 930.25;
    band[7] = 1847.78; fl[7] = 455.32; fh[7] = 941.42;
    band[8] = 1904.54; fl[8] = 466.66; fh[8] = 952.59;
    band[9] = 1942.15; fl[9] = 478.00; fh[9] = 963.76;
    band[10] = 1979.76; fl[10] = 489.34; fh[10] = 974.93;
    band[11] = 2017.38; fl[11] = 499.95; fh[11] = 986.10;
    band[12] = 2054.99; fl[12] = 510.10; fh[12] = 997.27;
    band[13] = 2092.60; fl[13] = 520.25; fh[13] = 1008.44;
    band[14] = 2130.21; fl[14] = 530.40; fh[14] = 1019.61;
    band[15] = 2167.82; fl[15] = 540.55; fh[15] = 1030.78;
    band[16] = 2205.44; fl[16] = 550.70; fh[16] = 1040.27;
    band[17] = 2227.55; fl[17] = 560.85; fh[17] = 1049.71;
    band[18] = 2249.65; fl[18] = 571.00; fh[18] = 1059.15;
    band[19] = 2271.76; fl[19] = 581.15; fh[19] = 1068.59;
    band[20] = 2293.87; fl[20] = 591.30; fh[20] = 1078.03;
    band[21] = 2315.98; fl[21] = 601.45; fh[21] = 1087.47;
    band[22] = 2338.09; fl[22] = 611.60; fh[22] = 1096.91;
    band[23] = 2360.20; fl[23] = 621.75; fh[23] = 1106.35;
    band[24] = 2382.31; fl[24] = 631.90; fh[24] = 1115.79;
    band[25] = 2396.59; fl[25] = 641.02; fh[25] = 1125.23;
    band[26] = 2410.86; fl[26] = 649.97; fh[26] = 1134.67;
    band[27] = 2425.14; fl[27] = 658.92; fh[27] = 1144.11;
    band[28] = 2439.41; fl[28] = 667.86; fh[28] = 1153.55;
    band[29] = 2453.69; fl[29] = 676.81; fh[29] = 1162.99;
    band[30] = 2467.96; fl[30] = 685.76; fh[30] = 1172.43;
    band[31] = 2482.24; fl[31] = 694.71; fh[31] = 1181.87;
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
