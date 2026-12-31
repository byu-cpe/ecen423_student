"""Public tests for Exercise 1 (alu.py and regfile.py).
Run them from the top of your repository: python3 -m unittest rvsim.tests.test_alu
"""
import unittest

from rvsim.alu import (alu, ALUOP_AND, ALUOP_OR, ALUOP_ADD, ALUOP_SUB, ALUOP_LT,
                       ALUOP_LTU, ALUOP_SRL, ALUOP_SLL, ALUOP_SRA, ALUOP_XOR)
from rvsim.regfile import RegFile

A, B = 0xF3212F37, 0x621C3EE7      # the ALU lab's Preliminary operands


class TestAlu(unittest.TestCase):
    def check(self, op, a, b, expected):
        result, zero = alu(op, a, b)
        self.assertEqual(result, expected, f"alu(0b{op:04b}, 0x{a:08x}, 0x{b:08x}) = 0x{result:08x}, expected 0x{expected:08x}")
        self.assertEqual(zero, expected == 0, "zero output is wrong")

    def test_logic(self):
        self.check(ALUOP_AND, A, B, A & B)
        self.check(ALUOP_OR, A, B, A | B)
        self.check(ALUOP_XOR, A, B, A ^ B)

    def test_add_sub_wrap(self):
        self.check(ALUOP_ADD, A, B, 0x553D6E1E)            # carry out of bit 31 is dropped
        self.check(ALUOP_SUB, 0, 1, 0xFFFFFFFF)
        self.check(ALUOP_SUB, 5, 5, 0)

    def test_set_less_than(self):
        self.check(ALUOP_LT, A, B, 1)                      # A is negative
        self.check(ALUOP_LTU, A, B, 0)                     # but a large unsigned number
        self.check(ALUOP_LT, B, B, 0)

    def test_shifts(self):
        self.check(ALUOP_SLL, A, 8, 0x212F3700)
        self.check(ALUOP_SRL, A, 8, 0x00F3212F)
        self.check(ALUOP_SRA, A, 8, 0xFFF3212F)
        self.check(ALUOP_SRL, A, 0x28, 0x00F3212F)         # only the low 5 bits of op2

    def test_default_is_add(self):
        self.check(0b0011, 2, 3, 5)


class TestRegFile(unittest.TestCase):
    def test_read_write(self):
        r = RegFile()
        r.write(5, 0x12345678)
        self.assertEqual(r.read(5), 0x12345678)

    def test_x0(self):
        r = RegFile()
        r.write(0, 99)
        self.assertEqual(r.read(0), 0, "x0 must always read 0")

    def test_32_bits(self):
        r = RegFile()
        r.write(1, 0x1_0000_0005)
        self.assertEqual(r.read(1), 5, "registers keep only 32 bits")
        r.write(2, -1)
        self.assertEqual(r.read(2), 0xFFFFFFFF, "a negative value is stored as its 32-bit pattern")


if __name__ == "__main__":
    unittest.main()
