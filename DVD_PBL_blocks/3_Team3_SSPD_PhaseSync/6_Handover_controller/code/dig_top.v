// dig_top.v -- all digital logic of the TDC-assisted FLL and handover controller.
`default_nettype none
module dig_top (
    input  wire        ref_clk,
    input  wire        fdiv,
    input  wire        rst_n,
    input  wire        enable,
    // TDC analog front end
    input  wire        strobe_d,      // strobe delayed by the analog 3 ns cell
    input  wire [6:0]  tap_q,
    input  wire [9:0]  cnt_a,
    input  wire [9:0]  cnt_b,
    input  wire [15:0] cal_states,
    output wire        strobe,
    output wire        tdc_in,
    output wire [4:0]  trim_l,
    output wire [4:0]  trim_d,
    // oscillator, IDAC, loop filter, SSL
    output wire [4:0]  coarse,
    output wire        vpreset,
    output wire [4:0]  up,
    output wire [4:0]  dn,
    output wire        idac_en,
    output wire        r1_byp,
    output wire        ssl_en,
    input  wire        com_qsspd,
    // status
    output wire        locked,
    output wire        track,
    output wire        error,
    output wire [7:0]  n_handover,
    output wire [7:0]  n_relock
);
    wire [1:0] slot;
    wire       slot3, in_win, upd;
    tdc_slot u_slot (.fdiv(fdiv), .rst_n(rst_n), .slot(slot), .slot3(slot3), .in_win(in_win), .strobe(strobe), .upd(upd));

    wire cal_start, cal_busy, cal_done, force_in;
    wire [9:0] fcw_eff, code;
    wire code_vld, ovf;
    assign tdc_in = cal_busy ? force_in : in_win;
    tdc_cal u_cal (.ref_clk(ref_clk), .rst_n(rst_n), .start(cal_start), .states(cal_states), .trim_l(trim_l),
                   .trim_d(trim_d), .force_in(force_in), .busy(cal_busy), .done(cal_done), .fcw_eff(fcw_eff));
    tdc_readout u_rd (.clk(strobe_d), .rst_n(rst_n), .hold(cal_busy), .q(tap_q), .cnt_a(cnt_a), .cnt_b(cnt_b),
                      .code(code), .code_vld(code_vld), .ovf(ovf));

    wire fll_run, fine_only, fsm_fll_en, bias_on, fine_en, fll_fail;
    wire bias_rdy, active, idle, st_upd, st_vld, st_dz, st_clip, st_stuck;
    wire signed [10:0] st_err;
    fll_ctrl u_fll (.clk(fdiv), .rst_n(rst_n), .upd(upd), .run_a(fll_run), .fine_only_a(fine_only), .code(code),
                    .code_vld(code_vld), .fcw(fcw_eff), .bias_rdy(bias_rdy), .st_upd(st_upd), .st_vld(st_vld),
                    .st_dz(st_dz), .st_stuck(st_stuck), .coarse(coarse), .vpreset(vpreset), .fine_en(fine_en),
                    .locked(locked), .fail(fll_fail));
    idac_ctrl u_idac (.clk(fdiv), .rst_n(rst_n), .upd(upd), .code(code), .code_vld(code_vld), .fcw(fcw_eff),
                      .gain_sel(2'd2), .dz_lsb(2'd2), .pol_inv(1'b0), .fll_en_a(fsm_fll_en & fine_en),
                      .bias_on_a(bias_on), .force_en_a(1'b0), .force_neg(1'b0), .force_mag(5'd0), .up(up), .dn(dn),
                      .idac_en(idac_en), .bias_rdy(bias_rdy), .active(active), .idle(idle), .st_upd(st_upd),
                      .st_vld(st_vld), .st_err(st_err), .st_dz(st_dz), .st_clip(st_clip), .st_stuck(st_stuck));

    // TDC frequency monitor for Track: |error| > 4 codes on two valid updates
    reg ul_first, ul_tdc;
    // written on the sign bit, so it holds even if a tool drops "signed" (-4 is 11'd2044)
    wire big = st_err[10] ? (st_err[10:0] < 11'd2044) : (st_err[10:0] > 11'd4);
    always @(posedge fdiv or negedge rst_n)
        if (!rst_n)       begin ul_first <= 1'b0; ul_tdc <= 1'b0; end
        else if (!track)  begin ul_first <= 1'b0; ul_tdc <= 1'b0; end
        else if (st_upd && st_vld) begin ul_first <= big; ul_tdc <= big & ul_first; end

    // F_DIV/32 toggle for the clock-loss watchdog
    reg [4:0] div;
    always @(posedge fdiv or negedge rst_n)
        if (!rst_n) div <= 5'd0; else div <= div + 5'd1;

    wire [3:0] state;
    handover_fsm #(.CAL_TO(1500)) u_fsm (
        .ref_clk(ref_clk), .rst_n(rst_n), .enable(enable), .cal_done(cal_done), .locked_a(locked), .idle_a(idle),
        .fail_a(fll_fail), .com_qsspd(com_qsspd), .ul_tdc_a(ul_tdc), .fdiv_tgl_a(div[4]), .cal_start(cal_start),
        .fll_run(fll_run), .fine_only(fine_only), .fll_en(fsm_fll_en), .bias_on(bias_on), .r1_byp(r1_byp),
        .ssl_en(ssl_en), .track(track), .error(error), .n_handover(n_handover), .n_relock(n_relock), .state(state));
endmodule
`default_nettype wire
