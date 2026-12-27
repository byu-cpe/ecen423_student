# buttoncount: build rules for the buttoncount design (RISC-V I/O System lab), the I/O system running your buttoncount.s program.
#
# Rules: make sim, make synth, make implement, make download, make clean.
# They are defined in resources/common.mk. Don't edit this file: to add a file
# of your own to this design, list it in local.mk (see resources/common.mk).

REPO_PATH = ../..
MODULE_NAME = multicycle_iosystem
SV_FILES = ../multicycle_iosystem/multicycle_iosystem.sv \
	../../multicycle/riscv_multicycle/riscv_multicycle.sv \
	../../datapath/riscv_simple_datapath/riscv_simple_datapath.sv \
	../../alu/alu/alu.sv \
	../../regfile/regfile/regfile.sv
# The RISC-V I/O system: its files, pins and memory layout (see resources/common.mk)
IOSYSTEM = 1
# Programs assembled into work/<name>_text.mem and work/<name>_data.mem
ASM_FILES = buttoncount.s
# Top-level parameters for simulation and synthesis
SIM_PARAMS = TEXT_MEM=buttoncount_text.mem USE_DEBOUNCER=0
SYNTH_PARAMS = TEXT_MEM=buttoncount_text.mem

include $(REPO_PATH)/resources/common.mk
