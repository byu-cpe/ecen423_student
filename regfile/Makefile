# Register File lab. This directory is both the lab directory and the regfile design.
#
# Build rules for the regfile design: make sim, make sim_tb, make synth,
# make implement, make download (defined in resources/common.mk).
# Lab rules:
#   make passoff_check    run every pass-off check (builds each design)
#   make passoff_submit   run the checks, then tag and push your submission
#   make clean            clean this design and regfile_top/
# Don't edit this file: to add a file of your own to the regfile design, list
# it in local.mk (see resources/common.mk). regfile_top/ has its own Makefile.

REPO_PATH = ..
MODULE_NAME = regfile
SV_FILES = regfile.sv
SUBDESIGNS = regfile_top

include $(REPO_PATH)/resources/common.mk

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
