# RISC-V I/O System lab. Run these in this directory:
#   make passoff_check    run every pass-off check (builds each design)
#   make passoff_submit   run the checks, then tag and push your submission
#   make clean            clean every design directory
# Build each design in its own directory (multicycle_iosystem buttoncount).

DESIGNS = multicycle_iosystem buttoncount

clean:
	for d in $(DESIGNS); do $(MAKE) -C $$d clean; done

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
