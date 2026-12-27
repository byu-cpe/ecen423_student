"""Pass-off script for the RISC-V Simulator lab. Run it with `make passoff_check`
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
    "fact_rec_78.s",
    "fib_iterative.s",
    "fib_recursive.s",
]


def main():
    tester = test_suite_423.build_test_suite_423(assignment_path, start_date="01/25/2027")
    tester.add_required_tracked_files(required_files)
    tester.add_makefile_rule("fact_rec_78", ".", ["fact_rec_78.s"], ["work/fact_rec_78.out"])
    tester.add_build_test(
        repo_test.FileRegexCheck(tester, "work/fact_rec_78.out", r"!7 \+ !8 = 45360", "Check fact_rec_78 output",
            error_msg="fact_rec_78 output is not correct", error_on_match=False)
    )
    tester.add_makefile_rule("fib_iterative", ".", ["fib_iterative.s"], ["work/fib_iterative.out"])
    tester.add_build_test(
        repo_test.FileRegexCheck(tester, "work/fib_iterative.out", r"Fibonacci Number of 25 is 75025", "Check fib_iterative output",
            error_msg="fib_iterative output is not correct", error_on_match=False)
    )
    tester.add_makefile_rule("fib_recursive", ".", ["fib_recursive.s"], ["work/fib_recursive.out"])
    tester.add_build_test(
        repo_test.FileRegexCheck(tester, "work/fib_recursive.out", r"Fibonacci Number of 25 is 75025", "Check fib_recursive output",
            error_msg="fib_recursive output is not correct", error_on_match=False)
    )
    tester.run_tests()
    tester.exit_with_status()


if __name__ == "__main__":
    main()
