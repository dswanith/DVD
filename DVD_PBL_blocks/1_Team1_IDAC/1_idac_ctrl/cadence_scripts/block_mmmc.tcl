set LIBS /home/buet/cadence/EDI/share/FoundationFlows/EXAMPLES/EDI/DESIGN/GPDK/LIBS/GPDK045
create_library_set -name slow -timing $LIBS/timing/slow.lib
create_library_set -name typ  -timing $LIBS/timing/typical.lib
create_library_set -name fast -timing $LIBS/timing/fast.lib
if {$env(EFFORT) == "medium"} {
  create_rc_corner -name rc -T 25 -qx_tech_file /home/buet/cadence/EDI/share/FoundationFlows/EXAMPLES/EDI/DESIGN/GPDK/TECH/qrcTechFile
} else {
  create_rc_corner -name rc -T 25
}
foreach c {slow typ fast} { create_delay_corner -name dc_$c -library_set $c -rc_corner rc }
create_constraint_mode -name func -sdc_files block.sdc
foreach c {slow typ fast} { create_analysis_view -name v_$c -constraint_mode func -delay_corner dc_$c }
set_analysis_view -setup {v_slow v_typ} -hold {v_fast v_typ}
