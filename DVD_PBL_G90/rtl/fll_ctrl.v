// fll_ctrl.v -- FLL sequencer: 5-bit SAR on the oscillator band, then fine loop and lock detect (plan G90_03).
// clk = F_DIV, upd = one pulse per update (every 4th clk).
`default_nettype none
module fll_ctrl #(
    parameter integer LOCK_M      = 8,
    parameter integer FINE_TO_UPD = 80,
    parameter integer SAR_OFS     = 5,   // codes, about half a band
    parameter integer RETRIES     = 1,
    parameter integer SKIP_UPD    = 2    // updates ignored after a band change
) (
    input  wire       clk,
    input  wire       rst_n,
    input  wire       upd,
    input  wire       run_a,        // from the handover FSM
    input  wire       fine_only_a,  // relock: keep the band
    input  wire [9:0] code,
    input  wire       code_vld,
    input  wire [9:0] fcw,
    input  wire       bias_rdy,
    input  wire       st_upd,       // status from idac_ctrl
    input  wire       st_vld,
    input  wire       st_dz,
    input  wire       st_stuck,
    output reg  [4:0] coarse,
    output reg        vpreset,      // hold VCTRL at mid-rail
    output reg        fine_en,      // enable idac_ctrl
    output reg        locked,
    output reg        fail
);
    localparam [2:0] S_IDLE = 0, S_COARSE = 1, S_FINE = 2, S_LOCKED = 3, S_FAIL = 4;
    reg [1:0] run_s, fo_s;
    always @(posedge clk or negedge rst_n)
        if (!rst_n) begin run_s <= 0; fo_s <= 0; end
        else        begin run_s <= {run_s[0], run_a}; fo_s <= {fo_s[0], fine_only_a}; end
    wire run = run_s[1], fine_only = fo_s[1];

    reg [2:0] state;
    reg [2:0] bitk;
    reg [3:0] skip, good, retry;
    reg [7:0] nupd;
    // overflow / invalid code means the oscillator is far too slow: keep the (faster) bit
    wire keep = !code_vld || ({1'b0, code} + SAR_OFS > {1'b0, fcw});

    always @(posedge clk or negedge rst_n)
        if (!rst_n) begin
            state <= S_IDLE; coarse <= 5'd16; vpreset <= 1'b1; fine_en <= 1'b0; locked <= 1'b0;
            fail <= 1'b0; bitk <= 3'd4; skip <= 0; good <= 0; retry <= 0; nupd <= 0;
        end else if (!run) begin
            state <= S_IDLE; fine_en <= 1'b0; locked <= 1'b0; fail <= 1'b0; vpreset <= 1'b0; retry <= 0;
        end else case (state)
            S_IDLE:
                if (fine_only) begin state <= S_FINE; fine_en <= 1'b1; good <= 0; nupd <= 0; end
                else begin state <= S_COARSE; coarse <= 5'd16; bitk <= 3'd4; skip <= SKIP_UPD; vpreset <= 1'b1; end
            S_COARSE: if (upd) begin
                if (skip != 0) skip <= skip - 1'b1;
                else begin
                    if (!keep) coarse[bitk] <= 1'b0;
                    if (bitk == 0) begin
                        state <= S_FINE; vpreset <= 1'b0; fine_en <= 1'b1; good <= 0; nupd <= 0;
                    end else begin
                        coarse[bitk - 1'b1] <= 1'b1; bitk <= bitk - 1'b1; skip <= SKIP_UPD;
                    end
                end
            end
            S_FINE: begin
                if (st_upd && bias_rdy) begin
                    nupd <= nupd + 1'b1;
                    good <= (st_vld && st_dz) ? good + 1'b1 : 4'd0;
                    if (st_vld && st_dz && good >= LOCK_M - 1) begin state <= S_LOCKED; locked <= 1'b1; end
                end
                if (st_stuck || nupd >= FINE_TO_UPD) begin
                    fine_en <= 1'b0; locked <= 1'b0;
                    if (retry >= RETRIES) begin state <= S_FAIL; fail <= 1'b1; end
                    else begin
                        retry <= retry + 1'b1; state <= S_COARSE; coarse <= 5'd16; bitk <= 3'd4;
                        skip <= SKIP_UPD; vpreset <= 1'b1;
                    end
                end
            end
            S_LOCKED: ;
            default: fine_en <= 1'b0;
        endcase
endmodule
`default_nettype wire
