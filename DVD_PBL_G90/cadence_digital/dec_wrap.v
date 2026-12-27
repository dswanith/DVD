`timescale 1ns/1ps
// The routed decoder keeps its own module; this gives it back the name used by tb_idac.v
module idac_err_dec #(parameter integer CODE_W = 10) (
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
  idac_err_dec_CODE_W10 routed (.code(code), .fcw(fcw), .gain_sel(gain_sel), .dz_lsb(dz_lsb), .pol_inv(pol_inv), .up_mag(up_mag), .dn_mag(dn_mag), .in_dz(in_dz), .clip(clip), .err(err));
endmodule
