# implement.tcl: implementation and bitstream for every ECEN 423 design.
# Run by `make implement` (common.mk) from the design's work/ directory.
source ../$env(REPO_PATH)/resources/messages.tcl

open_checkpoint synth.dcp
opt_design
place_design
route_design
report_timing_summary -max_paths 2 -report_unconstrained -file timing.rpt -warn_on_violation
report_utilization -file utilization.rpt
write_bitstream -force design.bit
write_checkpoint -force implement.dcp
