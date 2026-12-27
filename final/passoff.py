"""Pass-off script for the RISC-V Final Processor lab. Run it with `make passoff_check`
(checks only) or `make passoff_submit` (checks, then tags and pushes)."""
import pathlib
import sys

sys.dont_write_bytecode = True  # don't cache bytecode in the resources directory
resources_path = pathlib.Path(__file__).resolve().parent.parent / "resources" / "passoff"
sys.path.append(str(resources_path))

import repo_test
import test_suite_423

assignment_path = pathlib.Path(__file__).resolve().parent

# RARS prints the data memory: F(0)-F(14) from the iterative subroutine start at
# 0x2004 and from the recursive one at 0x2044. These match the last four of each.
FIB_REGEXES = [
    ("iterative", r"Mem\[0x00002030\]\s+0x00000059\s+0x00000090\s+0x000000e9\s+0x00000179"),
    ("recursive", r"Mem\[0x00002070\]\s+0x00000059\s+0x00000090\s+0x000000e9\s+0x00000179"),
]

required_files = [
    "riscv_final/riscv_final.sv",
    "riscv_final/fibonacci.s",
]


def main():
    tester = test_suite_423.build_test_suite_423(assignment_path, start_date="03/15/2027")
    tester.add_required_tracked_files(required_files)
    tester.add_testbench_rule("riscv_final", ["riscv_final.sv"])
    tester.add_makefile_rule("fib_rars", "riscv_final", ["fibonacci.s"], ["work/fib_main.log"])
    for name, regex in FIB_REGEXES:
        tester.add_build_test(
            repo_test.FileRegexCheck(tester, "riscv_final/work/fib_main.log", regex, f"Check the {name} Fibonacci results in RARS",
                error_msg=f"the {name} Fibonacci results in data memory are not correct", error_on_match=False)
        )
    tester.add_testbench_rule("riscv_final", ["fibonacci.s"], make_rule="sim_tb_fib", log_file="work/sim_tb_fib.log")
    tester.add_makefile_rule("synth", "riscv_final", [], ["work/synth.log", "work/synth.dcp"])
    tester.run_tests()
    tester.exit_with_status()


if __name__ == "__main__":
    main()
