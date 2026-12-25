`timescale 1ns/1ps
// 1) idac_err_dec against an independent reference model
// 2) closed loop: idac_ctrl + behavioural TDC / IDAC / VCO (clocking A, 53.33 ns)
module tb_idac;
  parameter real KVCO = 150.0;   // MHz/V   (override from the Spectre result)
  parameter real DVLSB = 0.0418; // V per IDAC LSB per update
  reg [9:0] c_code, c_fcw; reg [1:0] c_g, c_dz; reg c_pol;
  wire [4:0] c_up, c_dn; wire c_indz, c_clip; wire signed [10:0] c_err;
  idac_err_dec dec(.code(c_code), .fcw(c_fcw), .gain_sel(c_g), .dz_lsb(c_dz), .pol_inv(c_pol),
                   .up_mag(c_up), .dn_mag(c_dn), .in_dz(c_indz), .clip(c_clip), .err(c_err));
  reg clk = 0; always #26.667 clk = ~clk;
  reg rst_n = 0, fll_en = 0; reg [1:0] gsel = 0; reg [9:0] code = 533; reg vld = 0;
  wire [4:0] up, dn; wire idac_en, bias_rdy, active, idle, st_upd, st_vld, st_dz, st_clip, st_stuck;
  wire signed [10:0] st_err;
  idac_ctrl dut(.clk(clk), .rst_n(rst_n), .upd(1'b1), .code(code), .code_vld(vld), .fcw(10'd533),
    .gain_sel(gsel), .dz_lsb(2'd1), .pol_inv(1'b0), .fll_en_a(fll_en), .bias_on_a(1'b1), .force_en_a(1'b0),
    .force_neg(1'b0), .force_mag(5'd0), .up(up), .dn(dn), .idac_en(idac_en), .bias_rdy(bias_rdy),
    .active(active), .idle(idle), .st_upd(st_upd), .st_vld(st_vld), .st_err(st_err), .st_dz(st_dz),
    .st_clip(st_clip), .st_stuck(st_stuck));
  real df, v, phase, vm, f; integer prev, now, i, k, errors, checks, e, mag, sm, eu, ed, good, lockupd, fails;
  always @(posedge clk or negedge rst_n) begin
    #1;  // after the DUT has updated its outputs
    vm = v + 0.81 * DVLSB * ($itor(up) - $itor(dn));
    f = 2400.0 + df + KVCO * (vm - 0.6);
    phase = phase + 533.0 * 2400.0 / f;
    now = $rtoi(phase); code = now - prev; prev = now; vld = 1;
    v = v + DVLSB * ($itor(up) - $itor(dn));
    if (v > 1.2) v = 1.2; if (v < 0.0) v = 0.0;
  end
  initial begin
    errors = 0; checks = 0;
    for (i = 0; i < 20000; i = i + 1) begin
      c_code = $random; c_fcw = (i < 10000) ? 533 : $random; c_g = $random; c_dz = $random; c_pol = $random;
      if (i < 200) c_code = 433 + i;
      #1;
      e = $signed({1'b0, c_code}) - $signed({1'b0, c_fcw}); mag = e < 0 ? -e : e;
      sm = (c_g == 0) ? mag : (c_g == 1) ? mag - mag / 4 : (c_g == 2) ? (mag + 1) / 2 : mag + mag / 4;
      if (sm > 31) sm = 31; if (mag <= c_dz) sm = 0;
      eu = ((e >= 0) ^ c_pol) ? sm : 0; ed = ((e >= 0) ^ c_pol) ? 0 : sm;
      checks = checks + 1;
      if (c_up !== eu || c_dn !== ed || c_err !== e) errors = errors + 1;
    end
    $display("RESULT err_dec checks=%0d errors=%0d", checks, errors);
    fails = 0;
    for (k = 0; k < 2; k = k + 1)
      for (i = 0; i < 6; i = i + 1) begin
        case (i) 0: df = -75; 1: df = -37; 2: df = -20; 3: df = 20; 4: df = 37; default: df = 75; endcase
        gsel = k ? 2 : 0; rst_n = 0; fll_en = 0; v = 0.6; phase = 0; prev = 0;
        #200 rst_n = 1; repeat (45) @(posedge clk);
        v = 0.6; fll_en = 1; good = 0; lockupd = -1;
        for (e = 0; e < 60; e = e + 1) begin
          @(posedge clk); #2;
          if (e > 3 && st_vld && st_dz) good = good + 1; else good = 0;
          if (good >= 4 && lockupd < 0) lockupd = e + 1;
        end
        f = 2400.0 + df + KVCO * (v - 0.6);
        $display("RESULT loop gain_sel=%0d df=%0.0f MHz lock_updates=%0d lock_ns=%0.0f final_err=%0.1f MHz vctrl=%0.3f stuck=%0d",
                 gsel, df, lockupd, lockupd * 53.33, f - 2400.0, v, st_stuck);
        if (lockupd < 0 || (f - 2400.0) > 9.0 || (f - 2400.0) < -9.0) fails = fails + 1;
      end
    $display("RESULT closed_loop cases=12 fails=%0d", fails);
    $finish;
  end
endmodule
