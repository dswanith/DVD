// ============================================================================
// idac_err_dec.v -- combinational error path of the IDAC controller
// Project DVD_PBL, TDC-assisted FLL.  Rev 2, 11 Nov 2026.
//
// err = code - fcw  (positive = VCO period too long = VCO slow)
// |err| <= dz_lsb            -> dead zone, both outputs zero
// mag   = gain_sel(|err|)    -> x1.00 / x0.75 / x0.50 / x1.25 on the MAGNITUDE
// mag   > 31                 -> clip to 31, clip = 1
// err > 0 (pol_inv = 0)      -> up = mag  (IDAC sources, VCTRL rises)
// err < 0 (pol_inv = 0)      -> dn = mag  (IDAC sinks,   VCTRL falls)
//
// Bit-exact reference: ctrl_ref() in fll_model.py.  Any change here must be
// made there too, and the golden vectors regenerated.
// Pure combinational, no state.  Synthesizable Verilog-2001.
// ============================================================================
`default_nettype none

module idac_err_dec #(
    parameter integer CODE_W = 10
) (
    input  wire [CODE_W-1:0]   code,      // TDC code (unsigned)
    input  wire [CODE_W-1:0]   fcw,       // frequency command word (unsigned)
    input  wire [1:0]          gain_sel,  // 0:x1.00 1:x0.75 2:x0.50 3:x1.25
    input  wire [1:0]          dz_lsb,    // dead-zone half width, 0..3 LSB
    input  wire                pol_inv,   // 1 swaps source and sink
    output wire [4:0]          up_mag,    // source magnitude (0 if sinking)
    output wire [4:0]          dn_mag,    // sink magnitude   (0 if sourcing)
    output wire                in_dz,
    output wire                clip,
    output wire signed [CODE_W:0] err     // code - fcw, two's complement
);
    // ---- subtract (one extra bit, cannot overflow) -------------------------
    assign err = $signed({1'b0, code}) - $signed({1'b0, fcw});

    wire              neg = err[CODE_W];
    wire [CODE_W:0]   err_u = err;                       // raw bits
    /* verilator lint_off UNUSEDSIGNAL */
    wire [CODE_W:0]   mag_w = neg ? (~err_u + 1'b1) : err_u;
    /* verilator lint_on UNUSEDSIGNAL */
    // |err| <= 2^CODE_W - 1, so the top bit of mag_w is always 0
    wire [CODE_W-1:0] mag = mag_w[CODE_W-1:0];

    // ---- dead zone on the raw magnitude --------------------------------------
    assign in_dz = (mag <= {{(CODE_W-2){1'b0}}, dz_lsb});

    // ---- gain select on the magnitude (symmetric for +/- errors) ----------
    wire [CODE_W:0] m   = {1'b0, mag};
    wire [CODE_W:0] m_q = {3'b000, mag[CODE_W-1:2]};     // floor(m/4)
    reg  [CODE_W:0] sm;
    always @* begin
        case (gain_sel)
            2'd0:    sm = m;                              // x1.00
            2'd1:    sm = m - m_q;                        // x0.75
            2'd2:    sm = (m + 1'b1) >> 1;                // x0.50
            default: sm = m + m_q;                        // x1.25
        endcase
    end

    // ---- clip to the 5-bit IDAC range ----------------------------------------
    assign clip = (sm > 31);
    wire [4:0] m_out = in_dz ? 5'd0 : (clip ? 5'd31 : sm[4:0]);

    // ---- polarity --------------------------------------------------------------
    wire src = (~neg) ^ pol_inv;
    assign up_mag = src ? m_out : 5'd0;
    assign dn_mag = src ? 5'd0  : m_out;
endmodule

`default_nettype wire
