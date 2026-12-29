# regfile_top: build rules for the regfile_top design (Register File lab).
#
# Rules: make sim, make sim_tb, make synth, make implement, make download, make clean.
# They are defined in resources/common.mk. Don't edit this file: to add a file
# of your own to this design, list it in local.mk (see resources/common.mk).

REPO_PATH = ../..
MODULE_NAME = regfile_top
SV_FILES = regfile_top.sv \
	../regfile.sv \
	../../alu/alu.sv \
	$(REPO_PATH)/include/synchronizer.sv \
	$(REPO_PATH)/include/debouncer.sv \
	$(REPO_PATH)/include/oneshot.sv

# Short debounce for make sim and make sim_tb; synthesis keeps the 5 ms default for the board.
SIM_PARAMS = DEBOUNCE_CYCLES=4

include $(REPO_PATH)/resources/common.mk
