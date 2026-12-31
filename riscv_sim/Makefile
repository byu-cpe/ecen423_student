# Python Instruction Set Simulator lab. Run these in this directory.
# Your simulator is the rvsim package at the top of your repository
# (../rvsim); these rules run it from there.
#
#   make test_alu       Exercise 1 tests (alu.py, regfile.py)
#   make test_decode    Exercise 2 tests (decode.py)
#   make test_cpu       Exercise 3 tests (Cpu.execute: compares with RARS)
#   make test           all of the tests          -> work/test.log
#   make run PROG=fib   run fib.s on your simulator and print the registers
#   make trace PROG=fib    ... and print every instruction as it runs
#   make check PROG=fib    compare your simulator with RARS on fib.s
#   make benchmarks     instruction mix of fib, sort and strings -> work/benchmarks.txt
#   make passoff_check / passoff_submit / clean
#
# PROG can be any program in this directory, including your own. You can
# also run the simulator yourself from the top of the repository:
#   python3 -m rvsim riscv_sim/fib.s --trace --mix

MAKEFLAGS += --no-builtin-rules
.SUFFIXES:
PROG ?= fib
SIM = cd .. && python3 -m rvsim
UNITTEST = cd .. && python3 -m unittest -v
BENCHMARKS = fib sort strings

work:
	mkdir -p work

test_alu:
	$(UNITTEST) rvsim.tests.test_alu

test_decode:
	$(UNITTEST) rvsim.tests.test_decode

test_cpu:
	$(UNITTEST) rvsim.tests.test_cpu

test: | work
	@( $(UNITTEST) rvsim.tests.test_alu rvsim.tests.test_decode rvsim.tests.test_cpu ) > work/test.log 2>&1; \
	  status=$$?; cat work/test.log; exit $$status

run: $(PROG).s
	$(SIM) riscv_sim/$(PROG).s

trace: $(PROG).s
	$(SIM) riscv_sim/$(PROG).s --trace

check: $(PROG).s
	$(SIM) riscv_sim/$(PROG).s --check

benchmarks: $(addsuffix .s,$(BENCHMARKS)) | work
	@rm -f work/benchmarks.txt
	@for b in $(BENCHMARKS); do \
	  echo "== $$b" | tee -a work/benchmarks.txt; \
	  ( $(SIM) riscv_sim/$$b.s --mix | sed -n '/instructions$$/p; /^class/,$$p' ) | tee -a work/benchmarks.txt; \
	done

# A program that doesn't exist yet
%.s:
	@echo "Error: file '$@' not found"; exit 1

clean:
	rm -rf work
	find ../rvsim -name __pycache__ -type d -prune -exec rm -rf {} +

.PHONY: test_alu test_decode test_cpu test run trace check benchmarks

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

.PHONY: clean passoff_check passoff_submit
