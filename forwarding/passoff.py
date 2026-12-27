"""Pass-off script for the RISC-V Forwarding lab. Run it with `make passoff_check`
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
    "riscv_forwarding_pipeline/riscv_forwarding_pipeline.sv",
]


def main():
    tester = test_suite_423.build_test_suite_423(assignment_path, start_date="03/01/2027")
    tester.add_required_tracked_files(required_files)
    tester.add_testbench_rule("riscv_forwarding_pipeline", ["riscv_forwarding_pipeline.sv"])
    tester.add_makefile_rule("synth", "riscv_forwarding_pipeline", [], ["work/synth.log", "work/synth.dcp"])
    tester.run_tests()
    tester.exit_with_status()


if __name__ == "__main__":
    main()
