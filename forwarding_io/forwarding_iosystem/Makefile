# forwarding_iosystem: build rules for the forwarding_iosystem design (VGA Download lab), the forwarding processor in the I/O system.
#
# Rules: make sim, make synth, make implement, make download, make clean.
# They are defined in resources/common.mk. Don't edit this file: to add a file
# of your own to this design, list it in local.mk (see resources/common.mk).

REPO_PATH = ../..
MODULE_NAME = forwarding_iosystem
SV_FILES = forwarding_iosystem.sv \
	../../forwarding/riscv_forwarding_pipeline/riscv_forwarding_pipeline.sv \
	../../alu/alu/alu.sv \
	../../regfile/regfile/regfile.sv
# The RISC-V I/O system: its files, pins and memory layout (see resources/common.mk)
IOSYSTEM = 1
# Programs assembled into work/<name>_text.mem and work/<name>_data.mem
ASM_FILES = forwarding_iosystem.s defuse.s
# Top-level parameters for simulation and synthesis
SIM_PARAMS = TEXT_MEMORY_FILENAME=forwarding_iosystem_text.mem DATA_MEMORY_FILENAME=forwarding_iosystem_data.mem USE_DEBOUNCER=0
SYNTH_PARAMS = TEXT_MEMORY_FILENAME=forwarding_iosystem_text.mem DATA_MEMORY_FILENAME=forwarding_iosystem_data.mem

include $(REPO_PATH)/resources/common.mk

# `make sim_template`: simulate with the provided sim_template.tcl
sim_template:
	$(MAKE) sim SIM_TCL=sim_template.tcl
.PHONY: sim_template

# Bitstreams with another program, made from the implemented design
# (download one with `make download BIT=defuse`)
defuse: work/defuse.bit
move_char: work/move_char.bit
.PHONY: defuse move_char
