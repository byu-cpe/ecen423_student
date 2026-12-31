"""Pass-off script for the Python Instruction Set Simulator lab. Run it with
`make passoff_check` (checks only) or `make passoff_submit` (checks, then
tags and pushes)."""
import pathlib
import sys

sys.dont_write_bytecode = True  # don't cache bytecode in the resources directory
resources_path = pathlib.Path(__file__).resolve().parent.parent / "resources" / "passoff"
sys.path.append(str(resources_path))

import repo_test
import test_suite_423

assignment_path = pathlib.Path(__file__).resolve().parent

required_files = [
    "../rvsim/alu.py",
    "../rvsim/regfile.py",
    "../rvsim/decode.py",
    "../rvsim/cpu.py",
]


def main():
    tester = test_suite_423.build_test_suite_423(assignment_path)
    tester.add_required_tracked_files(required_files)
    tester.add_makefile_rule("test", ".", [], ["work/test.log"])
    tester.add_build_test(
        repo_test.FileRegexCheck(tester, "work/test.log", r"^OK", "Check that all simulator tests pass",
            error_msg="some simulator tests failed (see work/test.log)", error_on_match=False)
    )
    tester.add_makefile_rule("benchmarks", ".", [], ["work/benchmarks.txt"])
    tester.run_tests()


if __name__ == "__main__":
    main()
