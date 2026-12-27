# ECEN 423 repository commands (run in the top directory of your repository).
#
#   make update    merge the latest starter code into your repository
#
# Each lab directory has its own Makefile (make passoff_check, make passoff_submit,
# make clean), and each design directory inside a lab has the build rules
# (make sim_tb, make synth, make implement, make download, make clean).

update:
	@if ! git remote | grep -qx startercode; then \
	  echo "Error: there is no 'startercode' remote. See the Git setup page:"; \
	  echo "  git remote add startercode https://github.com/byu-cpe/ecen423_student"; exit 1; fi
	git fetch startercode
	git merge startercode/main --no-edit

.PHONY: update
