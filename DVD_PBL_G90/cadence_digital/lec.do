set log file lec.log -replace
read library -liberty typical.lib -both
read design -verilog idac_err_dec.v idac_ctrl.v -golden -root idac_ctrl
read design -verilog idac_final.v -revised -root idac_ctrl
set system mode lec
add compared points -all
compare
report statistics
exit -force
