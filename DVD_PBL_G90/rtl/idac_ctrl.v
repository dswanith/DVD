// ============================================================================
// idac_ctrl.v -- IDAC controller for the TDC-assisted FLL
// Project DVD_PBL.  Rev 3, 27 Dec 2026.  Synthesizable Verilog-2001.
// Rev 3: force mode is also gated by idac_en, so a force request that arrives in the
//        cycle the bias switches off cannot leave a non-zero output (guarantee G5).
//
// Replaces, in one module with ONE register stage, the Fig. 2 blocks
// "DFF", "-FCW adder", "IDAC Controller" and "+/-1 FCW LSB DZ".
// The single register sits at the OUTPUT so the analog IDAC switches are
// driven straight from flip-flops (glitch-free).  Total latency from a valid
// TDC code to a new IDAC code is one clk edge, the same as Fig. 2.
//
// Clocking (choose one, see runbook section 4):
//   A) clk = F_DIV/4 (18.75 MHz nominal), upd tied 1'b1
//   B) clk = F_DIV   (75 MHz nominal),    upd = 1 on the update edge only
// The TDC code must be valid and stable for setup before the upd edge.
//
// Guarantees (checked by tb/tb_idac_ctrl.v):
//   G1 up and dn are never both non-zero.
//   G2 up/dn change only on an upd edge, except to go to zero.
//   G3 up/dn are zero while reset, while not active, when the code is invalid,
//      in the dead zone, and within 3 clk of fll_en_a falling (2 sync + 1).
//   G4 asynchronous reset clears up/dn/idac_en even with clk stopped.
//   G5 non-zero output only when idac_en = 1 and bias_rdy = 1.
//   G6 idac_en falls only after up/dn have been zero for one clk.
//   G7 config (fcw, gain_sel, dz_lsb, pol_inv) is frozen while fll_en is
//      high; changes take effect on the next enable.
//   G8 the first SKIP_N updates after (re)activation drive zero.
//   G9 force mode drives a raw sign/magnitude, has priority, and exits to zero.
// ============================================================================
`default_nettype none

module idac_ctrl #(
    parameter integer CODE_W      = 10,
    parameter integer BIAS_SETTLE = 32,  // updates to wait after idac_en rises (1..255)
    parameter integer SKIP_N      = 1,   // updates ignored after activation (0..15)
    parameter integer STUCK_N     = 8    // same-polarity updates that flag stuck (2..255)
) (
    // ---- clock, reset, update strobe ---------------------------------------
    input  wire              clk,
    input  wire              rst_n,      // asynchronous, active low (internally synchronised release)
    input  wire              upd,        // update strobe, clk domain; tie 1'b1 for clocking A
    // ---- TDC side ---------------------------------------------------------------
    input  wire [CODE_W-1:0] code,       // sampled when upd = 1
    input  wire              code_vld,   // 0 = code unusable this update (overflow, reset, calibration)
    // ---- configuration (quasi-static, captured while fll_en is low) ---------
    input  wire [CODE_W-1:0] fcw,
    input  wire [1:0]        gain_sel,   // 0:x1.00 1:x0.75 2:x0.50 3:x1.25
    input  wire [1:0]        dz_lsb,     // dead zone, default 1
    input  wire              pol_inv,    // default 0
    // ---- control from the handover FSM (any clock domain) --------------------
    input  wire              fll_en_a,   // run the FLL path
    input  wire              bias_on_a,  // keep IDAC bias powered while FLL is off (fast relock)
    // ---- test / characterisation (any clock domain) ----------------------------
    input  wire              force_en_a, // 1 = drive force_neg/force_mag directly
    input  wire              force_neg,  // 0 = source (up), 1 = sink (dn)
    input  wire [4:0]        force_mag,
    // ---- to the analog IDAC (idac_core in Cadence) ---------------------------
    output reg  [4:0]        up,         // source branch enables, bit k = weight 2^k
    output reg  [4:0]        dn,         // sink branch enables
    output reg               idac_en,    // analog bias enable
    // ---- status to the handover FSM / lock detector ---------------------------
    output reg               bias_rdy,   // bias settled
    output reg               active,     // FLL path driving the IDAC
    output reg               idle,       // up == 0 and dn == 0 (registered)
    output reg               st_upd,     // 1-clk pulse: st_* refreshed (follows each upd)
    output reg               st_vld,     // code_vld of the last update
    output reg signed [CODE_W:0] st_err, // code - fcw of the last VALID update
    output reg               st_dz,      // last valid update inside dead zone
    output reg               st_clip,    // last valid update clipped at 31
    output reg               st_stuck    // >= STUCK_N same-polarity non-zero updates in a row
);
    // Sized copies of the parameters (keeps comparisons width-clean).
    /* verilator lint_off WIDTHTRUNC */
    localparam [7:0] BIAS_LAST = BIAS_SETTLE - 1;
    localparam [3:0] SKIP_V    = SKIP_N;
    localparam [7:0] STUCK_M1  = STUCK_N - 1;
    /* verilator lint_on WIDTHTRUNC */

    // ------------------------------------------------------------------------
    // Reset synchroniser: assert asynchronously, release on clk.
    // (Lint SYNCASYNCNET on rst_sy is expected: this IS the synchroniser.)
    // ------------------------------------------------------------------------
    /* verilator lint_off SYNCASYNCNET */
    reg [1:0] rst_sy;
    always @(posedge clk or negedge rst_n)
        if (!rst_n) rst_sy <= 2'b00;
        else        rst_sy <= {rst_sy[0], 1'b1};
    wire rstn = rst_sy[1];
    /* verilator lint_on SYNCASYNCNET */

    // ------------------------------------------------------------------------
    // 2-flop synchronisers for the asynchronous control inputs.
    // ------------------------------------------------------------------------
    reg [1:0] en_sy, bias_sy, frc_sy;
    always @(posedge clk or negedge rstn)
        if (!rstn) begin
            en_sy <= 2'b00; bias_sy <= 2'b00; frc_sy <= 2'b00;
        end else begin
            en_sy   <= {en_sy[0],   fll_en_a};
            bias_sy <= {bias_sy[0], bias_on_a};
            frc_sy  <= {frc_sy[0],  force_en_a};
        end
    wire fll_en_s = en_sy[1];
    wire bias_s   = bias_sy[1];
    wire frc_s    = frc_sy[1];

    // ------------------------------------------------------------------------
    // Force value capture: accept a new value only when two consecutive
    // samples agree (multi-bit bus from another domain).
    // ------------------------------------------------------------------------
    reg [5:0] frc_q1, frc_val;
    always @(posedge clk or negedge rstn)
        if (!rstn) begin
            frc_q1 <= 6'd0; frc_val <= 6'd0;
        end else begin
            frc_q1 <= {force_neg, force_mag};
            if (frc_q1 == {force_neg, force_mag}) frc_val <= frc_q1;
        end

    // ------------------------------------------------------------------------
    // Configuration shadow registers: follow the inputs while fll_en is low,
    // frozen while it is high.
    // ------------------------------------------------------------------------
    reg [CODE_W-1:0] fcw_r;
    reg [1:0]        gain_r, dz_r;
    reg              pol_r;
    always @(posedge clk or negedge rstn)
        if (!rstn) begin
            fcw_r <= {CODE_W{1'b0}}; gain_r <= 2'd0; dz_r <= 2'd1; pol_r <= 1'b0;
        end else if (!fll_en_s) begin
            fcw_r <= fcw; gain_r <= gain_sel; dz_r <= dz_lsb; pol_r <= pol_inv;
        end

    // ------------------------------------------------------------------------
    // Combinational error path.
    // ------------------------------------------------------------------------
    wire [4:0]          d_up, d_dn;
    wire                d_dz, d_clip;
    wire signed [CODE_W:0] d_err;
    idac_err_dec #(.CODE_W(CODE_W)) u_dec (
        .code(code), .fcw(fcw_r), .gain_sel(gain_r), .dz_lsb(dz_r), .pol_inv(pol_r),
        .up_mag(d_up), .dn_mag(d_dn), .in_dz(d_dz), .clip(d_clip), .err(d_err));

    // ------------------------------------------------------------------------
    // Bias enable and settle counter (counts updates while idac_en = 1).
    // ------------------------------------------------------------------------
    wire bias_req = fll_en_s | bias_s | frc_s;
    wire out_nz   = (|up) | (|dn);
    reg  [7:0] bias_cnt;
    always @(posedge clk or negedge rstn)
        if (!rstn) begin
            idac_en <= 1'b0; bias_cnt <= 8'd0; bias_rdy <= 1'b0;
        end else begin
            idac_en <= bias_req | out_nz;            // G6: stay on until outputs are zero
            if (!idac_en) begin
                bias_cnt <= 8'd0; bias_rdy <= 1'b0;
            end else if (upd && !bias_rdy) begin
                if (bias_cnt >= BIAS_LAST) bias_rdy <= 1'b1;
                bias_cnt <= bias_cnt + 8'd1;
            end
        end

    // ------------------------------------------------------------------------
    // Activation: run request, skip counter.
    // ------------------------------------------------------------------------
    wire frc_act = frc_s & bias_rdy & idac_en;       // force has priority; never while the bias is going off (G5)
    wire run_req = fll_en_s & bias_rdy & ~frc_s;
    reg  [3:0] skip_cnt;
    always @(posedge clk or negedge rstn)
        if (!rstn)                                   skip_cnt <= 4'd0;
        else if (!run_req)                           skip_cnt <= 4'd0;
        else if (upd && (skip_cnt < SKIP_V))         skip_cnt <= skip_cnt + 4'd1;
    wire act_now = run_req & (skip_cnt >= SKIP_V);

    // ------------------------------------------------------------------------
    // Output register (the single pipeline stage) and stuck detector.
    // ------------------------------------------------------------------------
    wire [4:0] f_up = act_now & code_vld ? d_up : 5'd0;
    wire [4:0] f_dn = act_now & code_vld ? d_dn : 5'd0;

    reg  [4:0] up_n, dn_n;
    reg        fll_drv, fll_drv_n;
    always @* begin
        up_n = up; dn_n = dn; fll_drv_n = fll_drv;
        if (frc_act) begin
            up_n = frc_val[5] ? 5'd0 : frc_val[4:0];
            dn_n = frc_val[5] ? frc_val[4:0] : 5'd0;
            fll_drv_n = 1'b0;
        end else if (!act_now) begin
            up_n = 5'd0; dn_n = 5'd0; fll_drv_n = 1'b0;
        end else if (upd) begin
            up_n = f_up; dn_n = f_dn; fll_drv_n = 1'b1;
        end else if (!fll_drv) begin                 // active, between updates, nothing valid yet
            up_n = 5'd0; dn_n = 5'd0;
        end
    end

    reg [1:0] last_pol;                              // 01 = up, 10 = dn, 00 = none
    reg [7:0] stuck_cnt;
    wire [1:0] pol_n = {|f_dn, |f_up};
    always @(posedge clk or negedge rstn)
        if (!rstn) begin
            up <= 5'd0; dn <= 5'd0; fll_drv <= 1'b0; idle <= 1'b1; active <= 1'b0;
            last_pol <= 2'b00; stuck_cnt <= 8'd0; st_stuck <= 1'b0;
        end else begin
            up <= up_n; dn <= dn_n; fll_drv <= fll_drv_n;
            idle   <= ~((|up_n) | (|dn_n));
            active <= act_now;
            if (!act_now) begin
                last_pol <= 2'b00; stuck_cnt <= 8'd0; st_stuck <= 1'b0;
            end else if (upd) begin
                last_pol <= pol_n;
                if (pol_n != 2'b00 && pol_n == last_pol) begin
                    if (stuck_cnt != 8'hFF) stuck_cnt <= stuck_cnt + 8'd1;
                    if (stuck_cnt >= STUCK_M1) st_stuck <= 1'b1;
                end else begin
                    stuck_cnt <= (pol_n != 2'b00) ? 8'd1 : 8'd0;
                    st_stuck  <= 1'b0;
                end
            end
        end

    // ------------------------------------------------------------------------
    // Status, refreshed on every update whether or not the FLL path is
    // active (the TDC keeps running as a monitor in the Track state).
    // ------------------------------------------------------------------------
    always @(posedge clk or negedge rstn)
        if (!rstn) begin
            st_upd <= 1'b0; st_vld <= 1'b0; st_err <= {(CODE_W+1){1'b0}};
            st_dz <= 1'b0; st_clip <= 1'b0;
        end else begin
            st_upd <= upd;
            if (upd) begin
                st_vld <= code_vld;
                if (code_vld) begin
                    st_err <= d_err; st_dz <= d_dz; st_clip <= d_clip;
                end else begin
                    st_dz <= 1'b0;   st_clip <= 1'b0;
                end
            end
        end

    // ------------------------------------------------------------------------
    // Elaboration-time parameter checks (simulation only).
    // ------------------------------------------------------------------------
    // pragma translate_off
    initial begin
        if (BIAS_SETTLE < 1 || BIAS_SETTLE > 255) $display("ERROR idac_ctrl: BIAS_SETTLE out of range");
        if (SKIP_N < 0 || SKIP_N > 15)            $display("ERROR idac_ctrl: SKIP_N out of range");
        if (STUCK_N < 2 || STUCK_N > 255)         $display("ERROR idac_ctrl: STUCK_N out of range");
        if (CODE_W < 6)                           $display("ERROR idac_ctrl: CODE_W must be >= 6");
    end
    // pragma translate_on
endmodule

`default_nettype wire
