// tdc_cal.v -- SRO-T calibration against the 40 MHz reference (SRO_IDAC_Spec.md).
// Binary-search trim_l (IN forced 0) then trim_d (IN forced 1) so that the ring advances the target
// number of states in WIN reference cycles, then derive the effective FCW from the final counts.
// 'states' is a free-running ring-state counter, already synchronised to ref_clk.
`default_nettype none
module tdc_cal #(
    parameter integer WIN      = 64,
    parameter integer TARGET_L = 14213,   // 14 * 634.5 MHz * 1.6 us
    parameter integer TARGET_H = 28426,
    parameter integer SETTLE   = 8
) (
    input  wire        ref_clk,
    input  wire        rst_n,
    input  wire        start,
    input  wire [15:0] states,
    output reg  [4:0]  trim_l,
    output reg  [4:0]  trim_d,
    output reg         force_in,     // 0 or 1 level for the ring's IN
    output reg         busy,
    output reg         done,
    output reg  [9:0]  fcw_eff
);
    localparam [2:0] C_IDLE = 0, C_SET = 1, C_COUNT = 2, C_DECIDE = 3, C_FINAL = 4, C_DONE = 5;
    reg [2:0]  st;
    reg        phase;          // 0 = f_L, 1 = f_H
    reg [2:0]  bitk;
    reg        measure_only;   // final measurement with the chosen trim
    reg [7:0]  tmr;
    reg [15:0] first, cnt_l, cnt_h;
    wire [15:0] n = states - first;
    wire [15:0] tgt = phase ? TARGET_H : TARGET_L;
    // D = 14*T_OUT*(128 f_L + 16 (f_H - f_L)) = T_OUT/WIN_time * (112 C_L + 16 C_H)
    // with T_OUT = 416.67 ps and WIN_time = 1.6 us:  FCW = (112 C_L + 16 C_H) / 3840  = (7 C_L + C_H) / 240
    wire [19:0] num = {cnt_l, 3'b000} - cnt_l + cnt_h + 20'd120;
    wire [19:0] q240 = num / 20'd240;

    always @(posedge ref_clk or negedge rst_n)
        if (!rst_n) begin
            st <= C_IDLE; phase <= 0; bitk <= 0; measure_only <= 0; tmr <= 0; first <= 0; cnt_l <= 0; cnt_h <= 0;
            trim_l <= 5'd16; trim_d <= 5'd16; force_in <= 0; busy <= 0; done <= 0; fcw_eff <= 10'd533;
        end else case (st)
            C_IDLE: if (start) begin
                st <= C_SET; phase <= 0; bitk <= 3'd4; measure_only <= 0; trim_l <= 5'd16; trim_d <= 5'd16;
                force_in <= 0; busy <= 1; done <= 0; tmr <= 0;
            end
            C_SET: begin
                tmr <= tmr + 1'b1;
                if (tmr >= SETTLE) begin st <= C_COUNT; first <= states; tmr <= 0; end
            end
            C_COUNT: begin
                tmr <= tmr + 1'b1;
                if (tmr == WIN - 1) begin st <= C_DECIDE; tmr <= 0; if (phase) cnt_h <= n + 0; else cnt_l <= n + 0; end
            end
            C_DECIDE: begin
                st <= C_SET;
                if (measure_only) begin
                    measure_only <= 0;
                    if (!phase) begin phase <= 1; bitk <= 3'd4; force_in <= 1; end
                    else st <= C_FINAL;
                end else begin
                    // a count above target means too much current: clear the trial bit
                    if ((phase ? cnt_h : cnt_l) > tgt) begin
                        if (phase) trim_d[bitk] <= 1'b0; else trim_l[bitk] <= 1'b0;
                    end
                    if (bitk == 0) measure_only <= 1;
                    else begin
                        if (phase) trim_d[bitk - 1'b1] <= 1'b1; else trim_l[bitk - 1'b1] <= 1'b1;
                        bitk <= bitk - 1'b1;
                    end
                end
            end
            C_FINAL: begin fcw_eff <= q240[9:0]; force_in <= 0; st <= C_DONE; end
            C_DONE: begin
                busy <= 0; done <= 1;
                if (!start) begin st <= C_IDLE; done <= 0; end
            end
            default: st <= C_IDLE;
        endcase
endmodule
`default_nettype wire
