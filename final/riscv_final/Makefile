# riscv_final: build rules for the riscv_final design (RISC-V Final Processor lab).
#
# Rules: make sim, make sim_tb, make synth, make clean.
# They are defined in resources/common.mk. Don't edit this file: to add a file
# of your own to this design, list it in local.mk (see resources/common.mk).

REPO_PATH = ../..
MODULE_NAME = riscv_final
SV_FILES = riscv_final.sv \
	../../alu/alu/alu.sv \
	../../regfile/regfile/regfile.sv
# Shared testbench code, compiled before tb.sv
TB_FILES = $(REPO_PATH)/include/tb_riscv_pkg.sv \
	$(REPO_PATH)/include/riscv_memory.sv
# Programs assembled into work/<name>_text.mem and work/<name>_data.mem
ASM_FILES = final.s
RARS_MEM_CONFIG = CompactTextAtZero
# Out-of-context synthesis: no pins (.xdc) and no implementation
SYNTH_OOC = 1

include $(REPO_PATH)/resources/common.mk

# fib_main.s calls the subroutines in your fibonacci.s
work/fib_main_text.mem work/fib_main_data.mem: fib_main.s fibonacci.s | work
	$(RARS) fib_main.s fibonacci.s mc $(RARS_MEM_CONFIG) a \
		dump .text HexText work/fib_main_text.mem \
		dump .data HexText work/fib_main_data.mem \
		dump .text SegmentWindow work/fib_main_text.txt

# `make fib_rars`: run the Fibonacci program in RARS -> work/fib_main.log
fib_rars: fib_main.s fibonacci.s | work
	$(RARS) fib_main.s fibonacci.s mc $(RARS_MEM_CONFIG) 0x2000-0x207c s0 ic nc | tee work/fib_main.log

# `make sim_tb_fib`: the testbench running the Fibonacci program on your processor
sim_tb_fib: work/fib_main_text.mem work/fib_main_data.mem
	$(MAKE) sim_tb SIM_TB_LOG=sim_tb_fib.log \
		SIM_PARAMS="TEXT_MEM=fib_main_text.mem DATA_MEM=fib_main_data.mem"
.PHONY: fib_rars sim_tb_fib
