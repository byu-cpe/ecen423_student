# Python Instruction Set Simulator lab. Run these in this directory.
# You write sim.py: start it with   cp sim_template.py sim.py
# rvlib/, test_sim.py and sim_template.py are provided (don't change them).
#
#   make test1          Exercise 1 tests: alu()
#   make test2          Exercise 2 tests: decode() and disassemble()
#   make test3          Exercise 3 tests: step()
#   make test           all of the tests                      -> work/test.log
#   make run PROG=fib   run fib.s on your simulator and print the registers
#   make dis PROG=fib   print your disassembly of fib.s
#   make trace PROG=fib    write one line per instruction     -> work/fib.trace
#   make check PROG=fib    compare your results with RARS
#   make check_dis PROG=fib   compare your disassembly with RARS
#   make benchmarks     instruction mix of fib, sort and strings -> work/benchmarks.txt
#   make passoff_check / passoff_submit / clean
#
# PROG can be any program in this directory, including your own. You can
# also run the simulator yourself:  python3 sim.py fib.s --mix

MAKEFLAGS += --no-builtin-rules
.SUFFIXES:
PROG ?= fib
SIM = python3 sim.py
UNITTEST = python3 -m unittest -v
BENCHMARKS = fib sort strings

work:
	mkdir -p work

test1: sim.py
	$(UNITTEST) test_sim.TestExercise1ALU

test2: sim.py
	$(UNITTEST) test_sim.TestExercise2Decode test_sim.TestExercise2Disassemble

test3: sim.py
	$(UNITTEST) test_sim.TestExercise3ALU test_sim.TestExercise3LoadsStores test_sim.TestExercise3Branches \
	  test_sim.TestExercise3Jumps test_sim.TestExercise3Ecall test_sim.TestExercise3Programs

test: sim.py | work
	@$(UNITTEST) test_sim > work/test.log 2>&1; status=$$?; cat work/test.log; exit $$status

run: sim.py $(PROG).s
	$(SIM) $(PROG).s

dis: sim.py $(PROG).s
	$(SIM) $(PROG).s --disassemble

trace: sim.py $(PROG).s | work
	$(SIM) $(PROG).s --trace work/$(PROG).trace
	@echo "Trace written to work/$(PROG).trace"

check: sim.py $(PROG).s
	$(SIM) $(PROG).s --check

check_dis: sim.py $(PROG).s
	$(SIM) $(PROG).s --disassemble --check

benchmarks: sim.py $(addsuffix .s,$(BENCHMARKS)) | work
	@rm -f work/benchmarks.txt
	@for b in $(BENCHMARKS); do \
	  echo "== $$b" | tee -a work/benchmarks.txt; \
	  ( $(SIM) $$b.s --mix | sed -n '/instructions$$/p; /^class/,$$p' ) | tee -a work/benchmarks.txt; \
	done

# Your simulator, before you have started it
sim.py:
	@echo "Error: sim.py not found. Start your simulator from the template:"
	@echo "    cp sim_template.py sim.py"; exit 1

# A program that doesn't exist yet
%.s:
	@echo "Error: file '$@' not found"; exit 1

clean:
	rm -rf work
	find . -name __pycache__ -type d -prune -exec rm -rf {} +

.PHONY: test1 test2 test3 test run dis trace check check_dis benchmarks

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
