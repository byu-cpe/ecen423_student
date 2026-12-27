# multicycle_iosystem: build rules for the multicycle_iosystem design (RISC-V I/O System lab), the multicycle processor in the I/O system.
#
# Rules: make sim, make sim_tb, make synth, make implement, make download, make clean.
# They are defined in resources/common.mk. Don't edit this file: to add a file
# of your own to this design, list it in local.mk (see resources/common.mk).

REPO_PATH = ../..
MODULE_NAME = multicycle_iosystem
SV_FILES = multicycle_iosystem.sv \
	../../multicycle/riscv_multicycle/riscv_multicycle.sv \
	../../datapath/riscv_simple_datapath/riscv_simple_datapath.sv \
	../../alu/alu/alu.sv \
	../../regfile/regfile/regfile.sv
# The RISC-V I/O system: its files, pins and memory layout (see resources/common.mk)
IOSYSTEM = 1
# Programs assembled into work/<name>_text.mem and work/<name>_data.mem
ASM_FILES = multicycle_iosystem.s
# Top-level parameters for simulation and synthesis
SIM_PARAMS = TEXT_MEM=multicycle_iosystem_text.mem USE_DEBOUNCER=0
# tb.sv sets the parameters itself
SIM_TB_PARAMS =
SYNTH_PARAMS = TEXT_MEM=multicycle_iosystem_text.mem

include $(REPO_PATH)/resources/common.mk

# `make sim_template`: simulate with the provided sim_template.tcl
sim_template:
	$(MAKE) sim SIM_TCL=sim_template.tcl
.PHONY: sim_template
