`timescale 1ns/1ps
// Random-stimulus check of idac_ctrl against an exact reference and the runbook guarantees.
// Run for both clocking styles (MODE_A: upd tied 1, otherwise upd pulses) and on RTL or post-route netlist.
module tb_idac_guard;
  parameter MODE_A = 0;
  parameter NCYC = 200000;
  reg clk = 0, rst_n = 0, upd = 1;
  reg [9:0] code = 533, fcw = 533;
  reg code_vld = 1, fll_en = 0, bias_on = 0, force_en = 0, force_neg = 0, pol = 0;
  reg [4:0] force_mag = 0;
  reg [1:0] gsel = 0, dz = 1;
  wire [4:0] up, dn; wire idac_en, bias_rdy, active, idle, st_upd, st_vld, st_dz, st_clip, st_stuck;
  wire signed [10:0] st_err;
  idac_ctrl dut(.clk(clk), .rst_n(rst_n), .upd(upd), .code(code), .code_vld(code_vld), .fcw(fcw), .gain_sel(gsel),
    .dz_lsb(dz), .pol_inv(pol), .fll_en_a(fll_en), .bias_on_a(bias_on), .force_en_a(force_en), .force_neg(force_neg),
    .force_mag(force_mag), .up(up), .dn(dn), .idac_en(idac_en), .bias_rdy(bias_rdy), .active(active), .idle(idle),
    .st_upd(st_upd), .st_vld(st_vld), .st_err(st_err), .st_dz(st_dz), .st_clip(st_clip), .st_stuck(st_stuck));
  always #26.667 clk = ~clk;

  // reference decode (independent of the RTL)
  integer e, mag, sm, eu, ed;
  task decode(input [9:0] c, input [9:0] f, input [1:0] g, input [1:0] d, input p);
    begin
      e = $signed({1'b0, c}) - $signed({1'b0, f}); mag = e < 0 ? -e : e;
      sm = (g == 0) ? mag : (g == 1) ? mag - mag / 4 : (g == 2) ? (mag + 1) / 2 : mag + mag / 4;
      if (sm > 31) sm = 31;
      if (mag <= d) sm = 0;
      eu = ((e >= 0) ^ p) ? sm : 0; ed = ((e >= 0) ^ p) ? 0 : sm;
    end
  endtask

  reg [9:0] code_q = 0; reg code_vld_q = 1; reg fll_drv_seen = 0;
  integer frc_cnt = 0, rst_hold = 0, n_rst = 0;
  integer cyc, low_cnt, n_g1, n_g2, n_g3, n_g5, n_g6, n_ref, n_hold, bad, i, run_len, off_len, nupd;
  reg [4:0] pup, pdn; reg pen, was_upd;
  integer frc_ok;
  initial begin
    bad = 0; n_g1 = 0; n_g2 = 0; n_g3 = 0; n_g5 = 0; n_g6 = 0; n_ref = 0; n_hold = 0; nupd = 0;
    low_cnt = 0; run_len = 0; off_len = 0; pup = 0; pdn = 0; pen = 0; was_upd = 0;
    #100 rst_n = 1;
    for (cyc = 0; cyc < NCYC; cyc = cyc + 1) begin
      @(negedge clk);
      // ---------------- checks on what the last posedge produced ----------------
      if (rst_hold > 0) rst_hold = rst_hold - 1;
      if (cyc > 10 && rst_hold == 0) begin
        n_g1 = n_g1 + 1; if (|up && |dn) begin bad = bad + 1; $display("FAIL G1 cyc=%0d", cyc); end
        if (|up || |dn) begin
          n_g5 = n_g5 + 1; if (!(idac_en && bias_rdy)) begin bad = bad + 1; $display("FAIL G5 cyc=%0d", cyc); end
        end
        // G2: a non-zero value may appear only on an update edge (force mode excluded)
        if ((up !== pup || dn !== pdn) && (|up || |dn) && (frc_cnt > 4)) begin
          n_g2 = n_g2 + 1; if (!was_upd) begin bad = bad + 1; $display("FAIL G2 cyc=%0d", cyc); end
        end
        // G6: idac_en falls only after the outputs were already zero
        if (pen && !idac_en) begin
          n_g6 = n_g6 + 1; if (|pup || |pdn || |up || |dn) begin bad = bad + 1; $display("FAIL G6 cyc=%0d", cyc); end
        end
        // G3: inactive means zero; 3 clk after fll_en fell the outputs are zero (when not forced)
        if ((frc_cnt > 4) && !active) begin
          n_g3 = n_g3 + 1; if (|up || |dn) begin bad = bad + 1; $display("FAIL G3 inactive cyc=%0d", cyc); end
        end
        if ((frc_cnt > 4) && !fll_en && low_cnt >= 4 && (|up || |dn)) begin bad = bad + 1; $display("FAIL G3 disable cyc=%0d", cyc); end
        // exact decode on every update edge while the FLL path is active (no force)
        if (active && was_upd && (frc_cnt > 4)) begin
          if (code_vld_q) decode(code_q, fcw, gsel, dz, pol); else begin eu = 0; ed = 0; end
          n_ref = n_ref + 1;
          if (up !== eu[4:0] || dn !== ed[4:0]) begin bad = bad + 1; $display("FAIL ref cyc=%0d code=%0d fcw=%0d vld=%0d up=%0d dn=%0d want %0d %0d", cyc, code_q, fcw, code_vld_q, up, dn, eu, ed); end
        end else if (active && !was_upd && (frc_cnt > 4) && fll_drv_seen) begin
          n_hold = n_hold + 1; if (up !== pup || dn !== pdn) begin bad = bad + 1; $display("FAIL hold cyc=%0d", cyc); end
        end
        if (active && was_upd) fll_drv_seen = 1; else if (!active) fll_drv_seen = 0;
      end
      pup = up; pdn = dn; pen = idac_en;
      // ---------------- new stimulus (takes effect at the next posedge) ----------------
      if (MODE_A) upd = 1; else upd = ($random & 1);
      was_upd = upd;
      // enable schedule: random run / off periods; configuration changes only while disabled (runbook F9)
      if (run_len > 0) begin run_len = run_len - 1; if (run_len == 0) begin fll_en = 0; off_len = 6 + ({$random} % 80); end end
      else if (off_len > 0) begin off_len = off_len - 1;
        if (off_len == 0) begin fll_en = 1; run_len = 20 + ({$random} % 400); end end
      else begin fll_en = 1; run_len = 60; end
      if (!fll_en) low_cnt = low_cnt + 1; else low_cnt = 0;
      if (!fll_en && low_cnt >= 6 && off_len > 12 && off_len < 40) begin
        fcw = 520 + ({$random} % 25); gsel = $random; dz = $random; pol = ($random % 8 == 0);
      end
      bias_on = ({$random} % 4 != 0);
      case ({$random} % 6)
        0: code = fcw + ({$random} % 80) - 40;
        1: code = fcw + ({$random} % 9) - 4;
        2: code = $random;
        3: code = fcw + ({$random} % 700) - 350;
        default: code = fcw + ({$random} % 5) - 2;
      endcase
      code_vld = ({$random} % 12 != 0);
      force_en = ({$random} % 400 == 0) && !fll_en ? 1 : 0;
      force_neg = $random; force_mag = $random;
      code_q = code; code_vld_q = code_vld;
      if (force_en) frc_cnt = 0; else frc_cnt = frc_cnt + 1;
      // asynchronous reset with the clock running, now and then
      if ({$random} % 20000 == 0) begin rst_n = 0; #20 rst_n = 1; rst_hold = 5; n_rst = n_rst + 1; end
    end
    // reset with the clock stopped while the outputs are non-zero
    fll_en = 1; bias_on = 1; force_en = 0; code = 533 + 30; code_vld = 1;
    repeat (200) @(negedge clk);
    i = (|up || |dn);
    force clk = 1'b0; #1 rst_n = 0; #1;
    if (|up || |dn || idac_en) begin bad = bad + 1; $display("FAIL G4: outputs not cleared by async reset with clock stopped"); end
    release clk;
    $display("RESULT guard MODE_A=%0d cycles=%0d async_resets_applied=%0d outputs_nonzero_before_final_reset=%0d", MODE_A, NCYC, n_rst, i);
    $display("RESULT guard checks G1=%0d G2=%0d G3=%0d G5=%0d G6=%0d exact_decode=%0d hold=%0d failures=%0d",
             n_g1, n_g2, n_g3, n_g5, n_g6, n_ref, n_hold, bad);
    $finish;
  end
endmodule
