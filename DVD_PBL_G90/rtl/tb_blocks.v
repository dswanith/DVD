`timescale 1ns/1ps
// self-checking tests for tdc_readout and handover_fsm
module tb_blocks;
  // ---------------- TDC readout ----------------
  reg clk = 0, rst_n = 0, hold = 0; reg [6:0] q; reg [9:0] ca, cb;
  wire [9:0] code; wire vld, ovf;
  tdc_readout u_tdc(.clk(clk), .rst_n(rst_n), .hold(hold), .q(q), .cnt_a(ca), .cnt_b(cb), .code(code), .code_vld(vld), .ovf(ovf));
  integer total, prevt, inc, p, c, i, k, errors, checks, skew_a, skew_b;
  task sample(input integer t);
    reg [6:0] j;
    begin
      p = t % 14; c = t / 14;
      for (k = 0; k < 7; k = k + 1) j[k] = (p <= 7) ? (k < p) : (k >= p - 7);
      q = j ^ 7'b0101010;
      // near its own increment a counter may be read one low or one high
      skew_a = (p == 0) ? -($random & 1) : (p == 13) ? ($random & 1) : 0;
      skew_b = (p == 7) ? -($random & 1) : (p == 6) ? ($random & 1) : 0;
      ca = c + skew_a; cb = c + (p >= 7) + skew_b;
      #5 clk = 1; #5 clk = 0;
    end
  endtask
  // ---------------- handover FSM ----------------
  reg ref_clk = 0; always #12.5 ref_clk = ~ref_clk;
  reg hrst = 0, en = 0, cal_done = 0, locked = 0, idle = 1, fail = 0, com = 0, ul = 0, tgl = 0, fdiv_on = 1;
  wire cal_start, run, fine_only, fll_en, bias_on, r1_byp, ssl_en, track, err;
  wire [7:0] nh, nr; wire [3:0] st;
  handover_fsm u_fsm(.ref_clk(ref_clk), .rst_n(hrst), .enable(en), .cal_done(cal_done), .locked_a(locked), .idle_a(idle),
    .fail_a(fail), .com_qsspd(com), .ul_tdc_a(ul), .fdiv_tgl_a(tgl), .cal_start(cal_start), .fll_run(run),
    .fine_only(fine_only), .fll_en(fll_en), .bias_on(bias_on), .r1_byp(r1_byp), .ssl_en(ssl_en), .track(track),
    .error(err), .n_handover(nh), .n_relock(nr), .state(st));
  always #213.3 if (fdiv_on) tgl = ~tgl;
  always @(posedge ref_clk) cal_done <= cal_start;
  integer runcnt = 0;
  always @(posedge ref_clk) begin      // behavioural FLL: locks after 30 (full) or 8 (fine) cycles
    if (!run) runcnt <= 0; else runcnt <= runcnt + 1;
    if (!run) locked <= #60 1'b0; else if (runcnt >= (fine_only ? 8 : 30)) locked <= #1 1'b1;
  end
  integer inv_err = 0, tlock = 0, cyc = 0, worst = 0; reg pl = 0, ps = 0;
  always @(posedge ref_clk) cyc = cyc + 1;
  always @(negedge ref_clk) begin
    if (ssl_en && fll_en) inv_err = inv_err + 1;
    if (!r1_byp && !ssl_en) inv_err = inv_err + 1;
    if (locked && !pl) tlock = cyc;
    if (ssl_en && !ps && cyc - tlock > worst) worst = cyc - tlock;
    pl = locked; ps = ssl_en;
  end
  initial begin
    errors = 0; checks = 0; q = 0; ca = 0; cb = 0;
    #20 rst_n = 1; total = 20; sample(total);
    for (i = 0; i < 3000; i = i + 1) begin
      inc = 400 + ({$random} % 623); total = (total + inc) % 14336; sample(total);
      checks = checks + 1; if (code !== inc || !vld || ovf) errors = errors + 1;
    end
    total = (total + 1100) % 14336; sample(total); checks = checks + 1; if (!ovf || vld) errors = errors + 1;
    hold = 1; total = (total + 533) % 14336; sample(total); checks = checks + 1; if (vld) errors = errors + 1;
    $display("RESULT tdc_readout checks=%0d errors=%0d", checks, errors);

    #100 hrst = 1; en = 1;
    for (i = 0; i < 6; i = i + 1) begin
      wait (track); repeat (10) @(posedge ref_clk);
      if (i == 0) begin @(negedge ref_clk) com = 1; @(negedge ref_clk) com = 0; repeat (5) @(posedge ref_clk);
                        if (!track) inv_err = inv_err + 1; end           // single glitch ignored
      if (i[0]) begin ul = 1; wait (!track); ul = 0; end
      else      begin @(negedge ref_clk) com = 1; wait (!track); com = 0; end
    end
    wait (track); $display("RESULT handover handovers=%0d relocks=%0d worst_latency_ref_cycles=%0d invariant_errors=%0d", nh, nr, worst, inv_err);
    fdiv_on = 0; repeat (60) @(posedge ref_clk);
    $display("RESULT watchdog track=%0d state=%0d (track must be 0)", track, st);
    $finish;
  end
  initial begin #2000000 $display("RESULT timeout"); $finish; end
endmodule
