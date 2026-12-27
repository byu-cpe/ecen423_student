# riscv_forwarding_pipeline: build rules for the riscv_forwarding_pipeline design (RISC-V Forwarding lab).
#
# Rules: make sim, make sim_tb, make synth, make clean.
# They are defined in resources/common.mk. Don't edit this file: to add a file
# of your own to this design, list it in local.mk (see resources/common.mk).

REPO_PATH = ../..
MODULE_NAME = riscv_forwarding_pipeline
SV_FILES = riscv_forwarding_pipeline.sv \
	../../alu/alu/alu.sv \
	../../regfile/regfile/regfile.sv
# Shared testbench code, compiled before tb.sv
TB_FILES = $(REPO_PATH)/include/tb_riscv_pkg.sv \
	$(REPO_PATH)/include/riscv_memory.sv
# Programs assembled into work/<name>_text.mem and work/<name>_data.mem
ASM_FILES = forwarding.s
RARS_MEM_CONFIG = CompactTextAtZero
# Out-of-context synthesis: no pins (.xdc) and no implementation
SYNTH_OOC = 1

include $(REPO_PATH)/resources/common.mk
