# RISC-V Simulator lab. Run these in this directory:
#   make fact_rec_78      run fact_rec_78.s with fact_rec.s  -> work/fact_rec_78.out
#   make fib_iterative    run fib_main_multiple.s with fib_iterative.s -> work/fib_iterative.out
#   make fib_recursive    run fib_main_multiple.s with fib_recursive.s -> work/fib_recursive.out
#   make passoff_check / passoff_submit / clean
# To run any program yourself: java -jar ../resources/rars1_6.jar main.s other.s

MAKEFLAGS += --no-builtin-rules
.SUFFIXES:
RARS = java -jar ../resources/rars1_6.jar

work:
	mkdir -p work

fact_rec_78: fact_rec_78.s fact_rec.s | work
	$(RARS) fact_rec_78.s fact_rec.s | tee work/fact_rec_78.out

fib_iterative: fib_main_multiple.s fib_iterative.s | work
	$(RARS) fib_main_multiple.s fib_iterative.s | tee work/fib_iterative.out

fib_recursive: fib_main_multiple.s fib_recursive.s | work
	$(RARS) fib_main_multiple.s fib_recursive.s | tee work/fib_recursive.out

# A program that doesn't exist yet
%.s:
	@echo "Error: file '$@' not found"; exit 1

clean:
	rm -rf work

.PHONY: fact_rec_78 fib_iterative fib_recursive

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
