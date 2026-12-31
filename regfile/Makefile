# Register File lab. This directory is both the lab directory and the regfile design.
#
# Build rules for the regfile design: make sim, make sim_tb, make synth,
# make open_synth_checkpoint (defined in resources/common.mk), and
# make synth_check (below: synthesize and check for distributed RAM).
# The register file is synthesized out of context (no pins), so it is not
# implemented.
# Lab rules:
#   make passoff_check    run every pass-off check (builds each design)
#   make passoff_submit   run the checks, then tag and push your submission
#   make clean            clean this design
# Don't edit this file: to add a file of your own to the regfile design, list
# it in local.mk (see resources/common.mk).

REPO_PATH = ..
MODULE_NAME = regfile
SV_FILES = regfile.sv
# Out-of-context synthesis: the register file has more ports than the board
# has pins, and it is a building block, not a top-level design.
SYNTH_OOC = 1
# The single-step processor (Exercise 4) is a design of its own below this one.
SUBDESIGNS = regfile_top

include $(REPO_PATH)/resources/common.mk

# `make synth_check`: synthesize, then check that the register file was built
# from distributed RAM: "LUT as Distributed RAM" above 0 and fewer than 1000
# flip-flops in work/synth_utilization.rpt (the same check the pass-off runs).
synth_check: work/synth.dcp
	@rpt=work/synth_utilization.rpt
	lutram=$$(awk -F'|' '/\| *LUT as Distributed RAM *\|/ {gsub(/ /, "", $$3); print $$3; exit}' $$rpt)
	ff=$$(awk -F'|' '/\| *Register as Flip Flop *\|/ {gsub(/ /, "", $$3); print $$3; exit}' $$rpt)
	echo "$$rpt: LUT as Distributed RAM = $${lutram:-?}, Register as Flip Flop = $${ff:-?}"
	if [ "$${lutram:-0}" -gt 0 ] 2>/dev/null && [ "$${ff:-9999}" -lt 1000 ] 2>/dev/null; then
		echo "PASS: the register file was built from distributed RAM."
	else
		echo "FAIL: the register file was not built from distributed RAM (its registers are flip-flops)."
		echo "      Check how regfile.sv describes the memory (see the lab's Exercise 1)."
		exit 1
	fi

.PHONY: synth_check

################################ Pass-off rules ################################
# The first run creates a Python environment (../.venv) with the packages the
# pass-off script needs.
ENV_PATH = ../.venv
IN_ENV = . $(ENV_PATH)/bin/activate;

$(ENV_PATH)/bin/activate:
	python3 -m venv $(ENV_PATH)
	$(IN_ENV) pip install -r ../requirements.txt

passoff_check: $(ENV_PATH)/bin/activate
	$(IN_ENV) python3 passoff.py

passoff_submit: $(ENV_PATH)/bin/activate
	$(IN_ENV) python3 passoff.py --submit

.PHONY: passoff_check passoff_submit
