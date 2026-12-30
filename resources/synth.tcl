# synth.tcl: synthesis for every ECEN 423 design. Run by `make synth` (common.mk)
# from the design's work/ directory, with its settings in environment variables:
#   MODULE_NAME, SV_FILES, VHDL_FILES, INCLUDE_DIRS, XDC_PATH, SYNTH_OOC,
#   SYNTH_PARAMS, REPO_PATH
source ../$env(REPO_PATH)/resources/messages.tcl

if {$env(SV_FILES) ne ""} {
    read_verilog -sv {*}$env(SV_FILES)
}
if {$env(VHDL_FILES) ne ""} {
    read_vhdl {*}$env(VHDL_FILES)
}

set options {}
if {$env(INCLUDE_DIRS) ne ""} {
    lappend options -include_dirs $env(INCLUDE_DIRS)
}
if {$env(SYNTH_OOC) eq "1"} {
    # Out of context: no I/O buffers and no pin constraints
    lappend options -mode out_of_context
} else {
    read_xdc $env(XDC_PATH)
}

synth_design -top $env(MODULE_NAME) -part xc7a35tcpg236-1 -verbose {*}$options {*}$env(SYNTH_PARAMS)
report_utilization -file synth_utilization.rpt
write_verilog -force synth.v
write_checkpoint -force synth.dcp
