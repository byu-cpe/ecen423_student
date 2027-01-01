# regfile_top: build rules for the single-step processor (Register File lab).
#
# You write datapath.sv and your own programs (absolute.s, and any others);
# regfile_top.sv, decoder.sv, basys3.xdc and the example program.s are provided.
# Rules: make sim_tb (test your datapath), make synth, make implement,
# make download, make clean. They are defined in resources/common.mk.
#
# Choosing the program: PROGRAM names the program (without .s) that is built
# into the bitstream; it is program.s unless you say otherwise:
#   make download                     build and download program.s
#   make download PROGRAM=absolute    build and download absolute.s
# Any <name>.s in this directory works. The program is part of the design, so
# changing PROGRAM (or editing the program) rebuilds the bitstream.
# Don't edit this file: to add a file of your own to this design, list it in
# local.mk (see resources/common.mk).

REPO_PATH = ../..
MODULE_NAME = regfile_top
SV_FILES = regfile_top.sv \
	decoder.sv \
	datapath.sv \
	../regfile.sv \
	../../alu/alu.sv \
	$(REPO_PATH)/include/synchronizer.sv \
	$(REPO_PATH)/include/debouncer.sv \
	$(REPO_PATH)/include/oneshot.sv \
	$(REPO_PATH)/resources/iosystem/cores/sevensegmentcontrol4.sv
PROGRAM ?= program
ASM_FILES = $(PROGRAM).s
SYNTH_PARAMS = PROGRAM_FILE=$(PROGRAM)_text.mem

# Simulation loads the same program as synthesis, with a short debounce;
# synthesis keeps the 5 ms default for the board.
SIM_PARAMS = DEBOUNCE_CYCLES=4 PROGRAM_FILE=$(PROGRAM)_text.mem
# tb.sv tests the datapath alone, so it takes no parameters.
SIM_TB_PARAMS =

include $(REPO_PATH)/resources/common.mk

# work/program.txt holds the name of the program in the current build. It is
# rewritten only when PROGRAM changes, which makes synthesis run again.
work/synth.dcp: work/program.txt
work/program.txt: FORCE | work
	@echo "$(PROGRAM)" | cmp -s - $@ || echo "$(PROGRAM)" > $@
.PHONY: FORCE
FORCE:
