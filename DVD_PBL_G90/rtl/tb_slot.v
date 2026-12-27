`timescale 1ns/1ps
// tdc_slot: one clean window pulse in every four F_DIV periods, no short pulses
module tb_slot;
  reg fdiv = 0, rst_n = 0; wire [1:0] slot; wire slot3, in_win, strobe, upd;
  tdc_slot dut(.fdiv(fdiv), .rst_n(rst_n), .slot(slot), .slot3(slot3), .in_win(in_win), .strobe(strobe), .upd(upd));
  always #6.667 fdiv = ~fdiv;
  integer pulses = 0, shorts = 0; real t0 = 0, w, wmin = 1e9, wmax = 0;
  always @(posedge in_win) t0 = $realtime;
  always @(negedge in_win) if (rst_n && t0 > 0) begin
    w = $realtime - t0; pulses = pulses + 1; if (w < 6.0) shorts = shorts + 1;
    if (w < wmin) wmin = w; if (w > wmax) wmax = w;
  end
  initial begin
    #30 rst_n = 1; repeat (4000) @(posedge fdiv); #1;
    $display("RESULT tdc_slot windows=%0d short_pulses=%0d width_ns=%0.2f to %0.2f", pulses, shorts, wmin, wmax);
    $finish;
  end
endmodule
