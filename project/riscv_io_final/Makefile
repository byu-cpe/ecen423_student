# riscv_io_final: build rules for the riscv_io_final design (Final Project lab), the final processor in the I/O system.
#
# Rules: make sim, make synth, make implement, make download, make clean.
# They are defined in resources/common.mk. Don't edit this file: to add a file
# of your own to this design, list it in local.mk (see resources/common.mk).

REPO_PATH = ../..
MODULE_NAME = riscv_io_final
SV_FILES = riscv_io_final.sv \
	../../final/riscv_final/riscv_final.sv \
	../../alu/alu/alu.sv \
	../../regfile/regfile/regfile.sv
# The RISC-V I/O system: its files, pins and memory layout (see resources/common.mk)
IOSYSTEM = 1
# Programs assembled into work/<name>_text.mem and work/<name>_data.mem
ASM_FILES = final_iosystem.s
# Top-level parameters for simulation and synthesis
SIM_PARAMS = TEXT_MEMORY_FILENAME=final_iosystem_text.mem DATA_MEMORY_FILENAME=final_iosystem_data.mem USE_DEBOUNCER=0
SYNTH_PARAMS = TEXT_MEMORY_FILENAME=final_iosystem_text.mem DATA_MEMORY_FILENAME=final_iosystem_data.mem

include $(REPO_PATH)/resources/common.mk

LOAD_MEM = vivado -mode batch -nojournal -notrace -source ../$(RESOURCES)/load_mem.tcl

# `make font`: the implemented design with the font in game_font_mem.txt
font: work/font.bit
work/font.bit: work/implement.dcp game_font_mem.txt
	cd work
	$(LOAD_MEM) -log font.log -tclargs updateFont implement.dcp ../game_font_mem.txt font.bit font.dcp

# `make background`: the font bitstream with the background made from
# background_game_template.txt (by resources/generate_background.py)
work/game_background.mem: background_game_template.txt | work
	python3 $(RESOURCES)/generate_background.py background_game_template.txt work/game_background.mem
background: work/background.bit
work/background.bit: work/font.bit work/game_background.mem
	cd work
	$(LOAD_MEM) -log background.log -tclargs updateBackground font.dcp game_background.mem background.bit background.dcp

# `make custom`: your custom_font.txt and custom_background.txt
custom: work/custom.bit
work/%_background.mem: %_background.txt | work
	python3 $(RESOURCES)/generate_background.py $< $@
work/custom.bit: work/implement.dcp custom_font.txt work/custom_background.mem
	cd work
	$(LOAD_MEM) -log custom_font.log -tclargs updateFont implement.dcp ../custom_font.txt custom_font.bit custom_font.dcp
	$(LOAD_MEM) -log custom.log -tclargs updateBackground custom_font.dcp custom_background.mem custom.bit custom.dcp

# `make project`: your project.s program with project_font.txt and project_background.txt
project: work/project.bit
work/project.bit: work/implement.dcp work/project_text.mem work/project_data.mem project_font.txt work/project_background.mem
	cd work
	$(LOAD_MEM) -log project_program.log -tclargs updateMem implement.dcp project_text.mem project_data.mem project_program.bit project_program.dcp
	$(LOAD_MEM) -log project_font.log -tclargs updateFont project_program.dcp ../project_font.txt project_font.bit project_font.dcp
	$(LOAD_MEM) -log project.log -tclargs updateBackground project_font.dcp project_background.mem project.bit project.dcp

# Download one of these with `make download BIT=project` (or font, background, custom)
.PHONY: font background custom project
