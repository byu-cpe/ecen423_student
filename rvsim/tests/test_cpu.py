"""Public tests for Exercise 3 (Cpu.execute): each test program must give
the same registers, memory and instruction count as RARS.
Run them from the top of your repository: python3 -m unittest rvsim.tests.test_cpu
"""
import pathlib
import unittest

from rvsim.check import compare

LAB = pathlib.Path(__file__).resolve().parent.parent.parent / "riscv_sim"


class TestPrograms(unittest.TestCase):
    def check(self, program):
        diffs = compare(LAB / program, max_instructions=1_000_000)
        self.assertEqual(diffs, [], f"{program} does not match RARS:\n  " + "\n  ".join(diffs))

    def test_alu_instructions(self):
        self.check("alu_test.s")

    def test_loads_and_stores(self):
        self.check("mem_test.s")

    def test_branches_and_jumps(self):
        self.check("branch_test.s")

    def test_benchmarks(self):
        for program in ("fib.s", "sort.s", "strings.s"):
            with self.subTest(program=program):
                self.check(program)


if __name__ == "__main__":
    unittest.main()
