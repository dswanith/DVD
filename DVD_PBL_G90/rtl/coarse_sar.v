// coarse_sar.v -- 5-bit successive approximation of the VCO band using freq_counter, 6 windows:
// bits 4..0 with W = 16,32,64,128,256 reference cycles, then a check window of 1024.
// Target count = W * 75 MHz / 40 MHz = 15 W / 8.
`default_nettype none
module coarse_sar #(parameter SETTLE = 16, parameter TOL = 40) (
    input  wire        ref_clk,
    input  wire        rst_n,
    input  wire        start,
    input  wire [11:0] count,      // from freq_counter
    input  wire        cnt_done,
    output reg         cnt_start,
    output reg  [2:0]  wsel,
    output reg  [4:0]  band,
    output reg         busy,
    output reg         done,
    output reg         ok          // check window within TOL counts (40 of 1920 = 2 %)
);
    localparam [1:0] IDLE = 0, SET = 1, MEAS = 2, DECIDE = 3;
    reg [1:0]  st;
    reg [2:0]  step;               // 0..4 = bit 4..0, 5 = check
    reg [7:0]  wait_c;
    reg [11:0] target;
    always @* case (wsel)
        3'd0:    target = 12'd30;
        3'd1:    target = 12'd60;
        3'd2:    target = 12'd120;
        3'd3:    target = 12'd240;
        3'd4:    target = 12'd480;
        default: target = 12'd1920;
    endcase
    wire [11:0] diff = (count > target) ? (count - target) : (target - count);
    reg  [4:0]  trial;             // the bit under test
    always @(posedge ref_clk or negedge rst_n)
        if (!rst_n) begin
            st <= IDLE; step <= 0; wait_c <= 0; band <= 5'd16; trial <= 0; busy <= 0; done <= 0; ok <= 0;
            cnt_start <= 0; wsel <= 0;
        end else begin
            cnt_start <= 1'b0;
            case (st)
                IDLE: if (start) begin
                    band <= 5'b10000; trial <= 5'b10000; step <= 0; wsel <= 0; wait_c <= 0;
                    busy <= 1; done <= 0; ok <= 0; st <= SET;
                end
                SET: if (wait_c == SETTLE - 1) begin cnt_start <= 1'b1; st <= MEAS; end
                     else wait_c <= wait_c + 8'd1;
                MEAS: if (cnt_done) st <= DECIDE;
                DECIDE: begin
                    wait_c <= 0;
                    if (step == 3'd5) begin
                        ok <= (diff <= TOL); busy <= 0; done <= 1; st <= IDLE;
                    end else begin
                        // too fast: drop the bit under test; then try the next one
                        band  <= ((count > target) ? (band & ~trial) : band) | (trial >> 1);
                        trial <= trial >> 1;
                        step  <= step + 3'd1;
                        wsel  <= step + 3'd1;
                        st    <= SET;
                    end
                end
            endcase
        end
endmodule
`default_nettype wire
