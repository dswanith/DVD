// freq_counter.v -- counts F_DIV edges during W cycles of the 40 MHz reference, W = 16 .. 1024.
// F_DIV runs a free Gray counter; the reference domain reads it at both ends of the window.
`default_nettype none
module freq_counter (
    input  wire        ref_clk,
    input  wire        fdiv,
    input  wire        rst_n,
    input  wire        start,      // one-cycle pulse
    input  wire [2:0]  wsel,       // 0:16 1:32 2:64 3:128 4:256 5:1024 reference cycles
    output reg  [11:0] count,      // F_DIV edges in the window
    output reg         done        // one-cycle pulse
);
    reg  [11:0] bin;
    reg  [11:0] gray;
    wire [11:0] bin_n = bin + 12'd1;
    always @(posedge fdiv or negedge rst_n)
        if (!rst_n) begin bin <= 12'd0; gray <= 12'd0; end
        else        begin bin <= bin_n; gray <= bin_n ^ (bin_n >> 1); end

    reg [11:0] s1, s2;
    always @(posedge ref_clk or negedge rst_n)
        if (!rst_n) begin s1 <= 12'd0; s2 <= 12'd0; end
        else        begin s1 <= gray;  s2 <= s1;    end

    wire [11:0] now;
    genvar i;
    generate for (i = 0; i < 12; i = i + 1) begin : g2b
        assign now[i] = ^(s2 >> i);
    end endgenerate

    reg [10:0] len;
    always @* case (wsel)
        3'd0:    len = 11'd16;
        3'd1:    len = 11'd32;
        3'd2:    len = 11'd64;
        3'd3:    len = 11'd128;
        3'd4:    len = 11'd256;
        default: len = 11'd1024;
    endcase

    reg        run;
    reg [10:0] t;
    reg [11:0] first;
    always @(posedge ref_clk or negedge rst_n)
        if (!rst_n) begin run <= 1'b0; t <= 11'd0; first <= 12'd0; count <= 12'd0; done <= 1'b0; end
        else begin
            done <= 1'b0;
            if (start && !run) begin run <= 1'b1; t <= 11'd0; first <= now; end
            else if (run) begin
                t <= t + 11'd1;
                if (t == len - 11'd1) begin run <= 1'b0; count <= now - first; done <= 1'b1; end
            end
        end
endmodule
`default_nettype wire
