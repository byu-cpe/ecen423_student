# calc: build rules for the calc design (ALU lab).
#
# Rules: make sim, make sim_tb, make synth, make implement, make download, make clean.
# They are defined in resources/common.mk. Don't edit this file: to add a file
# of your own to this design, list it in local.mk (see resources/common.mk).

REPO_PATH = ../..
MODULE_NAME = calc
SV_FILES = calc.sv \
	../alu.sv \
	$(REPO_PATH)/include/synchronizer.sv \
	$(REPO_PATH)/include/debouncer.sv \
	$(REPO_PATH)/include/oneshot.sv
# Simulation uses a short debounce time (4 clock cycles) so a button press only
# needs to last a few cycles; synthesis keeps the 5 ms default for the board.
SIM_PARAMS = DEBOUNCE_CYCLES=4
# Your pin constraints file: a copy of resources/Basys-3_323.xdc, renamed calc.xdc
XDC_FILE = calc.xdc

include $(REPO_PATH)/resources/common.mk
