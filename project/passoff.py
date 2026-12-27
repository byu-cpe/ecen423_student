"""Pass-off script for the Final Project lab. Run it with `make passoff_check`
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
    "instructions.txt",
    "riscv_io_final/custom_font.txt",
    "riscv_io_final/custom_background.txt",
    "riscv_io_final/project.s",
    "riscv_io_final/project_font.txt",
    "riscv_io_final/project_background.txt",
]


def main():
    tester = test_suite_423.build_test_suite_423(assignment_path, start_date="03/15/2027")
    tester.add_required_tracked_files(required_files)
    tester.add_makefile_rule("implement", "riscv_io_final", [], ["work/implement.log", "work/design.bit", "work/implement.dcp"])
    tester.add_makefile_rule("background", "riscv_io_final", [], ["work/font.bit", "work/background.bit"])
    tester.add_makefile_rule("custom", "riscv_io_final", ["custom_font.txt", "custom_background.txt"], ["work/custom.bit"])
    tester.add_makefile_rule("project", "riscv_io_final", ["project.s", "project_font.txt", "project_background.txt"], ["work/project.bit"])
    tester.run_tests()
    tester.exit_with_status()


if __name__ == "__main__":
    main()
