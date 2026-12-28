###############################################################################
# common.mk: build rules shared by every ECEN 423 design.
#
# Each design directory has a short Makefile that sets a few variables and then
# includes this file. You should not need to edit this file or the provided
# Makefiles. To add a file of your own to a design, create a file named
# `local.mk` in the design's directory (see "Adding your own files" below).
#
# Rules (run them in a design directory):
#   make sim              simulate MODULE_NAME with your sim.tcl (GUI)
#   make sim_nogui        the same without the GUI
#   make sim_tb           simulate with the provided testbench tb.sv
#   make sim_tb_gui       the same in the GUI
#   make synth            synthesize MODULE_NAME
#   make implement        place, route and generate the bitstream (work/design.bit)
#   make download         download work/design.bit to the board
#   make download BIT=x   download work/x.bit instead (for example a bitstream
#                         made with a different program, see PROGRAM_BITS)
#   make open_synth_checkpoint / open_implement_checkpoint
#                         open a checkpoint in the Vivado GUI
#   make clean            remove everything that was built (the work/ directory)
#
# Every file a rule generates goes in work/, so `.gitignore` only needs `work/`.
#
# Variables a design Makefile sets:
#   REPO_PATH     path to the top of the repository (e.g. ../..)        [required]
#   MODULE_NAME   top-level module of the design                        [sim, synth]
#   SV_FILES      SystemVerilog files of the design                      [required]
#   VHDL_FILES    VHDL files of the design                               [optional]
#   TB_FILES      testbench files compiled before tb.sv (shared testbench
#                 code such as $(REPO_PATH)/include/tb_riscv_pkg.sv)    [optional]
#   ASM_FILES     assembly programs; each one becomes work/<name>_text.mem
#                 and work/<name>_data.mem before simulation or synthesis [optional]
#   RARS_MEM_CONFIG  RARS memory configuration for ASM_FILES (default
#                 CompactDataAtZero)
#   SIM_PARAMS    top-level parameters for simulation, NAME=VALUE        [optional]
#   SYNTH_PARAMS  top-level parameters for synthesis, NAME=VALUE         [optional]
#   SYNTH_OOC     1 = out-of-context synthesis (no pins, no .xdc file)   [optional]
#   XDC_FILE      pin constraints (default basys3.xdc)
#   INCLUDE_DIRS  directories searched by `include (default $(REPO_PATH)/include)
#   IOSYSTEM      1 = the design uses the RISC-V I/O system: adds its files to
#                 SV_FILES, uses its pin constraints, assembles programs with
#                 CompactTextAtZero and simulates with the Xilinx libraries
#   SIM_TCL       simulation script for `make sim` (default sim.tcl)
#   SIM_TB_PARAMS top-level parameters for `make sim_tb` (default SIM_PARAMS)
#   SUBDESIGNS    design directories below this one that `make clean` also
#                 cleans (a lab directory that is itself a design)    [optional]
#
# Bitstreams with another program: for a program prog.s, `make work/prog.bit`
# puts prog.s into the implemented design (work/implement.dcp) without running
# synthesis and implementation again.
#
# Adding your own files: put lines like these in `local.mk` (next to the
# Makefile) and commit it:
#     SV_FILES += my_helper.sv
#     TB_FILES += my_test_package.sv
###############################################################################

# No built-in implicit rules: every rule is defined here
MAKEFLAGS += --no-builtin-rules
.SUFFIXES:

.ONESHELL:
SHELL := /bin/bash
.SHELLFLAGS := -ec

# Student additions (optional)
-include local.mk

RESOURCES := $(REPO_PATH)/resources

# The RISC-V I/O system (memories, buttons, switches, seven-segment display, UART, VGA)
ifeq ($(IOSYSTEM),1)
IOSYSTEM_DIR := $(RESOURCES)/iosystem
SV_FILES += $(IOSYSTEM_DIR)/iosystem.sv $(IOSYSTEM_DIR)/io_clocks.sv $(IOSYSTEM_DIR)/riscv_mem.sv \
	$(IOSYSTEM_DIR)/cores/sevensegmentcontrol4.sv $(IOSYSTEM_DIR)/cores/debounce.sv \
	$(IOSYSTEM_DIR)/cores/rx.sv $(IOSYSTEM_DIR)/cores/tx.sv \
	$(IOSYSTEM_DIR)/cores/vga/vga_ctl3.sv $(IOSYSTEM_DIR)/cores/vga/charGen3.sv \
	$(IOSYSTEM_DIR)/cores/vga/vga_timing.sv $(IOSYSTEM_DIR)/cores/vga/font_rom.sv \
	$(IOSYSTEM_DIR)/cores/vga/charcolormem3bram.sv $(IOSYSTEM_DIR)/cores/vga/brammacro.sv
XDC_FILE ?= $(IOSYSTEM_DIR)/iosystem.xdc
RARS_MEM_CONFIG ?= CompactTextAtZero
SIM_UNISIMS := 1
endif

INCLUDE_DIRS ?= $(REPO_PATH)/include
XDC_FILE ?= basys3.xdc
RARS_MEM_CONFIG ?= CompactDataAtZero
SIM_TCL ?= sim.tcl
SIM_TB_PARAMS ?= $(SIM_PARAMS)
SIM_TB_LOG ?= sim_tb.log
RARS := java -jar $(RESOURCES)/rars1_6.jar

# Paths as seen from inside work/, where the tools run
up = $(addprefix ../,$(1))
W_SV_FILES := $(call up,$(SV_FILES))
W_VHDL_FILES := $(call up,$(VHDL_FILES))
W_TB_FILES := $(call up,$(TB_FILES))
W_INCLUDES := $(foreach d,$(INCLUDE_DIRS),--include ../$(d))

# Memory files assembled from ASM_FILES. RARS runs in this directory, so an
# `.include "file.s"` in a program is found next to the Makefile.
ASM_NAMES := $(basename $(notdir $(ASM_FILES)))
MEM_FILES := $(foreach n,$(ASM_NAMES),work/$(n)_text.mem work/$(n)_data.mem)
vpath %.s $(sort $(dir $(ASM_FILES)))

work/%_text.mem work/%_data.mem: %.s | work
	rm -f work/$*_text.mem work/$*_data.mem
	$(RARS) mc $(RARS_MEM_CONFIG) $< a \
		dump .text HexText work/$*_text.mem \
		dump .data HexText work/$*_data.mem \
		dump .text SegmentWindow work/$*_text.txt | tee work/$*_rars.log
	# RARS exits with status 0 even when the program has errors
	if grep -q "^Error" work/$*_rars.log; then rm -f work/$*_text.mem work/$*_data.mem; \
		echo "Error: RARS could not assemble $<"; exit 1; fi
	touch work/$*_data.mem

.PHONY: sim sim_nogui sim_tb sim_tb_gui synth implement download clean mem \
	open_synth_checkpoint open_implement_checkpoint \
	check_vars check_module check_sim_tcl check_tb check_not_ooc

work:
	mkdir -p work

# Checks with clear messages (instead of make's "No rule to make target")
check_vars:
	@if [ -z "$(REPO_PATH)" ]; then echo "Error: REPO_PATH is not set in the Makefile"; exit 1; fi
	@if [ -z "$(strip $(SV_FILES))" ]; then echo "Error: SV_FILES is not set in the Makefile"; exit 1; fi
check_module:
	@if [ -z "$(MODULE_NAME)" ]; then echo "Error: MODULE_NAME is not set in the Makefile"; exit 1; fi
check_sim_tcl:
	@if [ ! -f $(SIM_TCL) ]; then echo "Error: create your simulation script $(SIM_TCL) in this directory"; exit 1; fi
check_tb:
	@if [ ! -f tb.sv ]; then echo "Error: there is no testbench tb.sv in this directory"; exit 1; fi
check_not_ooc:
	@if [ "$(SYNTH_OOC)" = "1" ]; then echo "Error: this design is synthesized out of context and is not implemented"; exit 1; fi
# A source file that doesn't exist (these rules run only when the file is missing)
%.sv %.v %.vhd %.xdc %.s:
	@echo "Error: file '$@' not found (needed by the Makefile in $(CURDIR))"; exit 1

# Assemble every program in ASM_FILES
mem: $(MEM_FILES)

# Compile all design and testbench files for simulation (run inside work/)
define COMPILE
	$(if $(strip $(VHDL_FILES)),xvhdl $(W_VHDL_FILES) --nolog)
	$(if $(filter 1,$(SIM_UNISIMS)),xvlog ../$(RESOURCES)/glbl.v --nolog)
	xvlog -sv $(W_INCLUDES) $(1) $(W_SV_FILES) --nolog
endef
# Extra top-level and library for designs with Xilinx primitives (the I/O system)
XELAB_LIBS := $(if $(filter 1,$(SIM_UNISIMS)),glbl -L unisims_ver)

sim: $(SV_FILES) $(VHDL_FILES) $(MEM_FILES) | check_vars check_module check_sim_tcl work
	cd work
	$(call COMPILE,)
	xelab $(MODULE_NAME) $(XELAB_LIBS) -s $(MODULE_NAME) -debug typical --nolog --timescale 1ns/1ps $(foreach p,$(SIM_PARAMS),--generic_top '$(p)')
	xsim $(MODULE_NAME) -tclbatch ../$(SIM_TCL) -log sim.log $(if $(filter 1,$(NOGUI)),,-gui)

sim_nogui:
	$(MAKE) NOGUI=1 sim

sim_tb: $(SV_FILES) $(VHDL_FILES) $(TB_FILES) $(MEM_FILES) | check_vars check_tb work
	cd work
	$(call COMPILE,$(W_TB_FILES) ../tb.sv)
	xelab tb $(XELAB_LIBS) -s tb -debug typical --nolog --timescale 1ns/1ps $(foreach p,$(SIM_TB_PARAMS),--generic_top '$(p)')
	xsim tb -log $(SIM_TB_LOG) $(if $(filter 1,$(GUI)),-gui,--runall)

sim_tb_gui:
	$(MAKE) GUI=1 sim_tb

# Synthesis. The Tcl script reads its settings from these environment variables.
synth: work/synth.dcp
work/synth.dcp: $(SV_FILES) $(VHDL_FILES) $(if $(filter 1,$(SYNTH_OOC)),,$(XDC_FILE)) $(MEM_FILES) | check_vars check_module work
	cd work
	export REPO_PATH="$(REPO_PATH)"
	export MODULE_NAME="$(MODULE_NAME)"
	export SV_FILES="$(W_SV_FILES)"
	export VHDL_FILES="$(W_VHDL_FILES)"
	export INCLUDE_DIRS="$(call up,$(INCLUDE_DIRS))"
	export XDC_PATH="$(if $(filter 1,$(SYNTH_OOC)),,../$(XDC_FILE))"
	export SYNTH_OOC="$(SYNTH_OOC)"
	export SYNTH_PARAMS="$(foreach p,$(SYNTH_PARAMS),-generic $(p))"
	vivado -mode batch -source ../$(RESOURCES)/synth.tcl -log synth.log -nojournal -notrace

open_synth_checkpoint: work/synth.dcp
	cd work
	vivado synth.dcp -notrace -nojournal

implement: work/implement.dcp
work/implement.dcp: work/synth.dcp | check_not_ooc
	cd work
	export REPO_PATH="$(REPO_PATH)"
	vivado -mode batch -source ../$(RESOURCES)/implement.tcl -log implement.log -nojournal -notrace

open_implement_checkpoint: work/implement.dcp
	cd work
	vivado implement.dcp -notrace -nojournal

# A bitstream with a different program (prog.s) in the implemented design
work/%.bit: work/implement.dcp work/%_text.mem work/%_data.mem
	cd work
	vivado -mode batch -source ../$(RESOURCES)/load_mem.tcl -log $*_bit.log -nojournal -notrace \
		-tclargs updateMem implement.dcp $*_text.mem $*_data.mem $*.bit $*.dcp

download: $(if $(BIT),work/$(BIT).bit,work/implement.dcp)
	cd work
	python3 ../$(RESOURCES)/openocd.py $(if $(BIT),$(BIT).bit,design.bit)

clean:
	rm -rf work
	for d in $(SUBDESIGNS); do $(MAKE) -C $$d clean; done
