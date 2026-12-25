// handover_fsm.v -- FLL <-> SSPLL handover controller on the 40 MHz reference (plan G90_04, section 5).
`default_nettype none
module handover_fsm #(
    parameter integer PHASE_WAIT = 60,
    parameter integer UL_N       = 3,
    parameter integer RELOCK_GAP = 3,
    parameter integer CAL_TO     = 255,   // dig_top raises this: calibration takes ~900 REF cycles
    parameter integer MAX_FAIL   = 3,
    parameter integer WDOG       = 8
) (
    input  wire       ref_clk,
    input  wire       rst_n,
    input  wire       enable,
    input  wire       cal_done,
    input  wire       locked_a,    // from the FLL (async)
    input  wire       idle_a,      // IDAC output zero (async)
    input  wire       fail_a,      // FLL acquisition failed (async)
    input  wire       com_qsspd,   // 1 = phase error outside the SSPD range
    input  wire       ul_tdc_a,    // TDC frequency monitor (async)
    input  wire       fdiv_tgl_a,  // toggles every 32 F_DIV cycles: watchdog
    output reg        cal_start,
    output reg        fll_run,
    output reg        fine_only,
    output reg        fll_en,
    output reg        bias_on,
    output reg        r1_byp,
    output reg        ssl_en,
    output reg        track,
    output reg        error,
    output reg  [7:0] n_handover,
    output reg  [7:0] n_relock,
    output reg  [3:0] state
);
    localparam [3:0] S_RESET = 0, S_CAL = 1, S_ACQ = 2, S_HANDOVER = 3, S_PSETTLE = 4,
                     S_TRACK = 5, S_UNLOCK = 6, S_RELOCK = 7, S_ERROR = 8;

    reg [1:0] lk_s, id_s, fl_s, ul_s;
    reg [2:0] tg_s;
    always @(posedge ref_clk or negedge rst_n)
        if (!rst_n) begin
            lk_s <= 0; id_s <= 0; fl_s <= 0; ul_s <= 0; tg_s <= 0;
        end else begin
            lk_s <= {lk_s[0], locked_a}; id_s <= {id_s[0], idle_a};
            fl_s <= {fl_s[0], fail_a};   ul_s <= {ul_s[0], ul_tdc_a};
            tg_s <= {tg_s[1:0], fdiv_tgl_a};
        end
    wire locked = lk_s[1], idle = id_s[1], fail = fl_s[1], ul_tdc = ul_s[1];

    // watchdog: F_DIV/32 must toggle within 4*WDOG reference cycles
    reg [7:0] wd;
    always @(posedge ref_clk or negedge rst_n)
        if (!rst_n)                  wd <= 0;
        else if (tg_s[2] ^ tg_s[1])  wd <= 0;
        else if (wd != 8'hFF)        wd <= wd + 1'b1;
    wire clk_lost = (wd >= 4 * WDOG);

    reg [11:0] timer;
    reg [3:0] ul_cnt, nfail;
    reg       armed;               // a lock counts only after 'locked' was seen low in this attempt

    always @(posedge ref_clk or negedge rst_n)
        if (!rst_n) begin
            state <= S_RESET; timer <= 0; ul_cnt <= 0; nfail <= 0; armed <= 0;
            n_handover <= 0; n_relock <= 0;
        end else if (!enable) begin
            state <= S_RESET; timer <= 0; ul_cnt <= 0; nfail <= 0; armed <= 0;
        end else begin
            timer <= timer + 1'b1;
            case (state)
                S_RESET: begin state <= S_CAL; timer <= 0; end
                S_CAL:
                    if (cal_done)             begin state <= S_ACQ; armed <= 0; timer <= 0; end
                    else if (timer >= CAL_TO) state <= S_ERROR;
                S_ACQ, S_RELOCK: begin
                    if (!locked && (state == S_ACQ || timer > RELOCK_GAP)) armed <= 1'b1;
                    if (fail || (clk_lost && timer > 4 * WDOG)) begin
                        nfail <= nfail + 1'b1; timer <= 0;
                        state <= (nfail + 1 >= MAX_FAIL) ? S_ERROR : S_RESET;
                    end else if (armed && locked && idle) state <= S_HANDOVER;
                end
                S_HANDOVER: begin
                    state <= S_PSETTLE; timer <= 0; nfail <= 0;
                    n_handover <= n_handover + 1'b1;
                end
                S_PSETTLE: if (timer >= PHASE_WAIT - 1) begin state <= S_TRACK; ul_cnt <= 0; end
                S_TRACK: begin
                    ul_cnt <= com_qsspd ? ul_cnt + 1'b1 : 4'd0;
                    if (clk_lost) state <= S_RESET;
                    else if ((com_qsspd && ul_cnt >= UL_N - 1) || ul_tdc) state <= S_UNLOCK;
                end
                S_UNLOCK: begin
                    state <= S_RELOCK; timer <= 0; armed <= 0;
                    n_relock <= n_relock + 1'b1;
                end
                default: state <= S_ERROR;
            endcase
        end

    // Moore outputs, decoded from the state
    always @* begin
        cal_start = 0; fll_run = 0; fine_only = 0; fll_en = 0; bias_on = 0;
        r1_byp = 1; ssl_en = 0; track = 0; error = 0;
        case (state)
            S_CAL:      cal_start = 1;
            S_ACQ:      begin fll_run = 1; fll_en = 1; bias_on = 1; end
            S_HANDOVER: begin fll_run = 1; bias_on = 1; r1_byp = 0; ssl_en = 1; end
            S_PSETTLE:  begin fll_run = 1; bias_on = 1; r1_byp = 0; ssl_en = 1; end
            S_TRACK:    begin fll_run = 1; bias_on = 1; r1_byp = 0; ssl_en = 1; track = 1; end
            S_UNLOCK:   begin bias_on = 1; end
            S_RELOCK:   begin
                bias_on = 1; fine_only = 1;
                if (timer >= RELOCK_GAP) begin fll_run = 1; fll_en = 1; end
            end
            S_ERROR:    error = 1;
            default:    ;
        endcase
    end
endmodule
`default_nettype wire
