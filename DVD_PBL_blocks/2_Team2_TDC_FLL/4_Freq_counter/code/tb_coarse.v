`timescale 1ns/1ps
// Counter + SAR against the oscillator band frequencies measured in Spectre (MHz at VCTRL = mid-rail).
module tb_coarse;
  reg ref_clk = 0, fdiv = 0, rst_n = 0, start = 0;
  always #12.5 ref_clk = ~ref_clk;
  wire cnt_start, cnt_done, busy, done, ok; wire [2:0] wsel; wire [4:0] band; wire [11:0] count;
  freq_counter u_c(.ref_clk(ref_clk), .fdiv(fdiv), .rst_n(rst_n), .start(cnt_start), .wsel(wsel), .count(count), .done(cnt_done));
  coarse_sar u_s(.ref_clk(ref_clk), .rst_n(rst_n), .start(start), .count(count), .cnt_done(cnt_done), .cnt_start(cnt_start),
                 .wsel(wsel), .band(band), .busy(busy), .done(done), .ok(ok));
  real tab[0:95]; integer corner, k, fails; real f, err, t0, best, d;
  always begin
    f = tab[corner * 32 + band]; if (!(f > 500.0 && f < 8000.0)) f = 2400.0;
    #(16000.0 / f) fdiv = ~fdiv;
  end
  always @(posedge cnt_done)
    $display("RESULT   window W=%0d band_tried=%0d count=%0d", wsel == 5 ? 1024 : 16 << wsel, band, count);
  initial begin
    tab[0] = 1873.65;
    tab[1] = 1960.69;
    tab[2] = 2047.73;
    tab[3] = 2134.77;
    tab[4] = 2221.81;
    tab[5] = 2300.28;
    tab[6] = 2378.75;
    tab[7] = 2457.21;
    tab[8] = 2535.68;
    tab[9] = 2609.71;
    tab[10] = 2680.55;
    tab[11] = 2751.39;
    tab[12] = 2822.23;
    tab[13] = 2888.14;
    tab[14] = 2954.06;
    tab[15] = 3019.97;
    tab[16] = 3085.89;
    tab[17] = 3144.89;
    tab[18] = 3203.89;
    tab[19] = 3262.89;
    tab[20] = 3321.89;
    tab[21] = 3380.89;
    tab[22] = 3439.89;
    tab[23] = 3498.89;
    tab[24] = 3557.89;
    tab[25] = 3610.01;
    tab[26] = 3662.12;
    tab[27] = 3714.24;
    tab[28] = 3766.36;
    tab[29] = 3818.47;
    tab[30] = 3870.59;
    tab[31] = 3922.71;
    tab[32] = 1450.50;
    tab[33] = 1507.25;
    tab[34] = 1564.01;
    tab[35] = 1620.76;
    tab[36] = 1677.52;
    tab[37] = 1734.27;
    tab[38] = 1791.03;
    tab[39] = 1847.78;
    tab[40] = 1904.54;
    tab[41] = 1942.15;
    tab[42] = 1979.76;
    tab[43] = 2017.38;
    tab[44] = 2054.99;
    tab[45] = 2092.60;
    tab[46] = 2130.21;
    tab[47] = 2167.82;
    tab[48] = 2205.44;
    tab[49] = 2227.55;
    tab[50] = 2249.65;
    tab[51] = 2271.76;
    tab[52] = 2293.87;
    tab[53] = 2315.98;
    tab[54] = 2338.09;
    tab[55] = 2360.20;
    tab[56] = 2382.31;
    tab[57] = 2396.59;
    tab[58] = 2410.86;
    tab[59] = 2425.14;
    tab[60] = 2439.41;
    tab[61] = 2453.69;
    tab[62] = 2467.96;
    tab[63] = 2482.24;
    tab[64] = 2158.94;
    tab[65] = 2265.35;
    tab[66] = 2371.75;
    tab[67] = 2478.16;
    tab[68] = 2584.56;
    tab[69] = 2690.97;
    tab[70] = 2797.37;
    tab[71] = 2903.78;
    tab[72] = 3010.18;
    tab[73] = 3099.54;
    tab[74] = 3188.90;
    tab[75] = 3278.26;
    tab[76] = 3367.62;
    tab[77] = 3456.98;
    tab[78] = 3546.34;
    tab[79] = 3635.70;
    tab[80] = 3725.06;
    tab[81] = 3802.60;
    tab[82] = 3880.14;
    tab[83] = 3957.68;
    tab[84] = 4035.22;
    tab[85] = 4112.76;
    tab[86] = 4190.30;
    tab[87] = 4267.84;
    tab[88] = 4345.38;
    tab[89] = 4414.90;
    tab[90] = 4484.41;
    tab[91] = 4553.93;
    tab[92] = 4623.44;
    tab[93] = 4692.96;
    tab[94] = 4762.47;
    tab[95] = 4831.99;
  end
  initial begin
    fails = 0; corner = 0;
    for (corner = 0; corner < 3; corner = corner + 1) begin
      rst_n = 0; #200 rst_n = 1; #100;
      @(negedge ref_clk) start = 1; @(negedge ref_clk) start = 0; t0 = $realtime;
      wait (done);
      err = tab[corner*32 + band] - 2400.0;
      best = 1.0e9;
      for (k = 0; k < 32; k = k + 1) begin d = tab[corner*32+k] - 2400.0; if (d < 0) d = -d; if (d < best) best = d; end
      $display("RESULT corner=%0d band=%0d f_MHz=%0.1f error_MHz=%0.1f best_possible_MHz=%0.1f ok=%0d time_us=%0.1f",
               corner, band, tab[corner*32+band], err, best, ok, ($realtime - t0) / 1000.0);
      if (err > 80.0 || err < -80.0) fails = fails + 1;
    end
    $display("RESULT coarse_sar corners=3 fails=%0d", fails);
    $finish;
  end
  initial begin #500000 $display("RESULT timeout"); $finish; end
endmodule
