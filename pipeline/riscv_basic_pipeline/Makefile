# riscv_basic_pipeline: build rules for the riscv_basic_pipeline design (RISC-V Pipeline lab).
#
# Rules: make sim, make sim_tb, make synth, make clean.
# They are defined in resources/common.mk. Don't edit this file: to add a file
# of your own to this design, list it in local.mk (see resources/common.mk).

REPO_PATH = ../..
MODULE_NAME = riscv_basic_pipeline
SV_FILES = riscv_basic_pipeline.sv \
	../../alu/alu/alu.sv \
	../../regfile/regfile/regfile.sv
# Shared testbench code, compiled before tb.sv
TB_FILES = $(REPO_PATH)/include/tb_riscv_pkg.sv \
	$(REPO_PATH)/include/riscv_memory.sv
# Programs assembled into work/<name>_text.mem and work/<name>_data.mem
ASM_FILES = pipeline_nop.s
# Out-of-context synthesis: no pins (.xdc) and no implementation
SYNTH_OOC = 1

include $(REPO_PATH)/resources/common.mk

# `make sim_tb_bounds`: the same testbench running your bounds_nop.s program
sim_tb_bounds: work/bounds_nop_text.mem work/bounds_nop_data.mem
	$(MAKE) sim_tb SIM_TB_LOG=sim_tb_bounds.log \
		SIM_PARAMS="TEXT_MEM=bounds_nop_text.mem DATA_MEM=bounds_nop_data.mem MAX_INSTRUCTION_COUNT=20000"
.PHONY: sim_tb_bounds
