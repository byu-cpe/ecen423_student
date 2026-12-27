# updownbuttoncount: build rules for the updownbuttoncount design (SystemVerilog Review lab).
#
# Rules: make sim, make sim_tb, make synth, make implement, make download, make clean.
# They are defined in resources/common.mk. Don't edit this file: to add a file
# of your own to this design, list it in local.mk (see resources/common.mk).

REPO_PATH = ../..
MODULE_NAME = updownbuttoncount
SV_FILES = updownbuttoncount.sv \
	$(REPO_PATH)/include/synchronizer.sv \
	$(REPO_PATH)/include/oneshot.sv

include $(REPO_PATH)/resources/common.mk
