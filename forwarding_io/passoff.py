"""Pass-off script for the VGA Download lab. Run it with `make passoff_check`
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
    "vga.jpg",
    "forwarding_iosystem/sim.tcl",
    "forwarding_iosystem/move_char.s",
]


def main():
    tester = test_suite_423.build_test_suite_423(assignment_path, start_date="03/08/2027")
    tester.add_required_tracked_files(required_files)
    tester.add_makefile_rule("sim_nogui", "forwarding_iosystem", ["sim.tcl"], ["work/sim.log"])
    tester.add_makefile_rule("implement", "forwarding_iosystem", [], ["work/implement.log", "work/design.bit", "work/implement.dcp"])
    tester.add_makefile_rule("defuse", "forwarding_iosystem", [], ["work/defuse.bit"])
    tester.add_makefile_rule("move_char", "forwarding_iosystem", ["move_char.s"], ["work/move_char.bit"])
    tester.run_tests()
    tester.exit_with_status()


if __name__ == "__main__":
    main()
