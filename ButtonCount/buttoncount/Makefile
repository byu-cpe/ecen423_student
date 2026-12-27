# buttoncount: build rules for the buttoncount design (SystemVerilog Review lab), the tutorial design (provided complete).
#
# Rules: make sim, make sim_tb, make synth, make implement, make download, make clean.
# They are defined in resources/common.mk. Don't edit this file: to add a file
# of your own to this design, list it in local.mk (see resources/common.mk).

REPO_PATH = ../..
MODULE_NAME = buttoncount
SV_FILES = buttoncount.sv \
	$(REPO_PATH)/include/synchronizer.sv \
	$(REPO_PATH)/include/oneshot.sv

include $(REPO_PATH)/resources/common.mk
