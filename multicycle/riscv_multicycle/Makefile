# riscv_multicycle: build rules for the riscv_multicycle design (RISC-V Control lab).
#
# Rules: make sim, make sim_tb, make synth, make clean.
# They are defined in resources/common.mk. Don't edit this file: to add a file
# of your own to this design, list it in local.mk (see resources/common.mk).

REPO_PATH = ../..
MODULE_NAME = riscv_multicycle
SV_FILES = riscv_multicycle.sv \
	../../datapath/riscv_simple_datapath/riscv_simple_datapath.sv \
	../../alu/alu/alu.sv \
	../../regfile/regfile/regfile.sv
# Shared testbench code, compiled before tb.sv
TB_FILES = $(REPO_PATH)/include/riscv_memory.sv \
	$(REPO_PATH)/include/tb_riscv_pkg.sv
# Program assembled into work/<name>_text.mem and work/<name>_data.mem
ASM_FILES = ../../datapath/riscv_simple_datapath/simple_datapath.s
# Out-of-context synthesis: no pins (.xdc) and no implementation
SYNTH_OOC = 1

include $(REPO_PATH)/resources/common.mk

# `make sim_tb_bounds`: the same testbench running your bounds.s program
# (bounds.s includes the provided bounds_data.s)
sim_tb_bounds: work/bounds_text.mem work/bounds_data.mem
	$(MAKE) sim_tb SIM_TB_LOG=sim_tb_bounds.log \
		SIM_PARAMS="instruction_memory_filename=bounds_text.mem data_memory_filename=bounds_data.mem"
.PHONY: sim_tb_bounds
