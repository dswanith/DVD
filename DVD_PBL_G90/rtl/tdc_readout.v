// tdc_readout.v -- SRO-TDC digital back end (plan G90_02, section 4C).
// q[6:0]  : level-restored taps of the 7-stage inverting ring, sampled by STROBE
// cnt_a   : cycles counted on the state 13->0 edge; cnt_b: counted on the 6->7 edge
// code    : ring states advanced since the previous sample (first difference)
`default_nettype none
module tdc_readout #(
    parameter [6:0] MASK = 7'b0101010   // undoes the alternate inversion of the ring taps
) (
    input  wire       clk,       // STROBE_D, one pulse per update
    input  wire       rst_n,
    input  wire       hold,      // 1 while calibrating: code_vld = 0
    input  wire [6:0] q,
    input  wire [9:0] cnt_a,
    input  wire [9:0] cnt_b,
    output reg  [9:0] code,
    output reg        code_vld,
    output reg        ovf
);
    wire [6:0] j = q ^ MASK;                       // Johnson code, 14 states
    wire [3:0] ones = j[0] + j[1] + j[2] + j[3] + j[4] + j[5] + j[6];
    // phase 0 is all-zero; 1..7 fill from bit 0; 8..13 empty from bit 0
    wire [3:0] phase = (ones == 4'd0) ? 4'd0 : (j[0] ? ones : 4'd14 - ones);

    // cnt_a increments at state 13->0, cnt_b at 6->7: use the one far from the sampling instant
    wire       near_a = (phase < 4'd4) | (phase > 4'd10);
    wire [9:0] cyc = !near_a ? cnt_a : (phase > 4'd10) ? cnt_b - 10'd1 : cnt_b;
    wire [13:0] pos = {cyc, 3'b000} + {cyc, 2'b00} + {cyc, 1'b0} + phase;   // 14*cyc + phase

    reg  [13:0] prev;
    reg         seen;
    wire [13:0] diff = (pos >= prev) ? pos - prev : pos + 14'd14336 - prev;  // 14*1024 wrap

    always @(posedge clk or negedge rst_n)
        if (!rst_n) begin
            prev <= 14'd0; seen <= 1'b0; code <= 10'd0; code_vld <= 1'b0; ovf <= 1'b0;
        end else begin
            prev <= pos;
            seen <= 1'b1;
            ovf  <= seen & (diff > 14'd1023);
            code <= (diff > 14'd1023) ? 10'd1023 : diff[9:0];
            code_vld <= seen & ~hold & (diff <= 14'd1023);
        end
endmodule
`default_nettype wire
