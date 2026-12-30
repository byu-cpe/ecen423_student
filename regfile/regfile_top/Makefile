# regfile_top: build rules for the single-step processor (Register File lab).
#
# You write datapath.sv and program.s; regfile_top.sv, decoder.sv and
# basys3.xdc are provided.
# Rules: make sim_tb (test your datapath), make synth, make implement,
# make download, make clean. They are defined in resources/common.mk.
# make implement assembles program.s into work/program_text.mem and builds it
# into the bitstream, so rebuild after you change the program.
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
ASM_FILES = program.s

# Short debounce for simulation; synthesis keeps the 5 ms default for the board.
SIM_PARAMS = DEBOUNCE_CYCLES=4
# tb.sv tests the datapath alone, so it takes no parameters.
SIM_TB_PARAMS =

include $(REPO_PATH)/resources/common.mk
