"""Pass-off script for the RISC-V Pipeline lab. Run it with `make passoff_check`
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
    "riscv_basic_pipeline/riscv_basic_pipeline.sv",
    "riscv_basic_pipeline/bounds_nop.s",
]


def main():
    tester = test_suite_423.build_test_suite_423(assignment_path, start_date="02/22/2027")
    tester.add_required_tracked_files(required_files)
    tester.add_testbench_rule("riscv_basic_pipeline", ["riscv_basic_pipeline.sv"])
    tester.add_testbench_rule("riscv_basic_pipeline", ["bounds_nop.s"], make_rule="sim_tb_bounds", log_file="work/sim_tb_bounds.log")
    tester.add_makefile_rule("synth", "riscv_basic_pipeline", [], ["work/synth.log", "work/synth.dcp"])
    tester.run_tests()
    tester.exit_with_status()


if __name__ == "__main__":
    main()
