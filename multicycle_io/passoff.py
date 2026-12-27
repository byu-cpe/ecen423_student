"""Pass-off script for the RISC-V I/O System lab. Run it with `make passoff_check`
(checks only) or `make passoff_submit` (checks, then tags and pushes)."""
import pathlib
import sys

sys.dont_write_bytecode = True  # don't cache bytecode in the resources directory
resources_path = pathlib.Path(__file__).resolve().parent.parent / "resources" / "passoff"
sys.path.append(str(resources_path))

import repo_test
import test_suite_423

assignment_path = pathlib.Path(__file__).resolve().parent

required_files = [
    "multicycle_iosystem/sim.tcl",
    "buttoncount/buttoncount.s",
]


def main():
    tester = test_suite_423.build_test_suite_423(assignment_path, start_date="02/08/2027")
    tester.add_required_tracked_files(required_files)
    tester.add_makefile_rule("sim_nogui", "multicycle_iosystem", ["sim.tcl"], ["work/sim.log"])
    tester.add_testbench_rule("multicycle_iosystem", [])
    tester.add_makefile_rule("implement", "multicycle_iosystem", [], ["work/implement.log", "work/design.bit"])
    tester.add_makefile_rule("implement", "buttoncount", ["buttoncount.s"], ["work/implement.log", "work/design.bit"])
    tester.run_tests()
    tester.exit_with_status()


if __name__ == "__main__":
    main()
