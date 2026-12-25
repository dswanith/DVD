// tdc_slot.v -- slot counter on F_DIV: measurement window, sample strobe and update pulse.
`default_nettype none
module tdc_slot (
    input  wire       fdiv,
    input  wire       rst_n,
    output reg  [1:0] slot,
    output reg        slot3,    // window enable: IN = fdiv & slot3
    output wire       in_win,
    output reg        strobe,   // falling F_DIV edge at the end of slot 3
    output wire       upd       // high during slot 0: loop update edge
);
    always @(posedge fdiv or negedge rst_n)
        if (!rst_n) begin slot <= 2'd0; slot3 <= 1'b0; end
        else        begin slot <= slot + 2'd1; slot3 <= (slot == 2'd2); end
    always @(negedge fdiv or negedge rst_n)
        if (!rst_n) strobe <= 1'b0;
        else        strobe <= slot3;
    assign in_win = fdiv & slot3;
    assign upd    = (slot == 2'd0);
endmodule
`default_nettype wire
