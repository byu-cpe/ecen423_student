"""Public tests for Exercise 2 (decode.py).
Run them from the top of your repository: python3 -m unittest rvsim.tests.test_decode
The machine code was assembled by RARS.
"""
import unittest

from rvsim.decode import decode

# (machine code, assembly, name, rd, rs1, rs2, immediate as a signed number)
CASES = [
    (0x00a28533, "add  a0, t0, a0",      "add",  10, 5, 10, 0),
    (0x40628533, "sub  a0, t0, t1",      "sub",  10, 5, 6, 0),
    (0x80028513, "addi a0, t0, -2048",   "addi", 10, 5, 0, -2048),
    (0x7ff2c513, "xori a0, t0, 2047",    "xori", 10, 5, 31, 2047),
    (0x41f3d513, "srai a0, t2, 31",      "srai", 10, 7, 31, 0x41F),
    (0xffc42283, "lw   t0, -4(s0)",      "lw",   5, 8, 28, 4092 - 4096),
    (0x00544283, "lbu  t0, 5(s0)",       "lbu",  5, 8, 5, 5),
    (0xfe542e23, "sw   t0, -4(s0)",      "sw",   28, 8, 5, -4),
    (0x0054a7a3, "sw   t0, 15(s1)",      "sw",   15, 9, 5, 15),
    (0xfe629ee3, "bne  t0, t1, -4",      "bne",  29, 5, 6, -4),
    (0x00628863, "beq  t0, t1, 16",      "beq",  16, 5, 6, 16),
    (0x7e62cee3, "blt  t0, t1, 4092",    "blt",  29, 5, 6, 4092),
    (0x80000537, "lui  a0, 0x80000",     "lui",  10, 0, 0, -0x80000000),
    (0x00001517, "auipc a0, 1",          "auipc", 10, 0, 0, 0x1000),
    (0x008000ef, "jal  ra, 8",           "jal",  1, 0, 8, 8),
    (0xff9ff0ef, "jal  ra, -8",          "jal",  1, 31, 25, -8),
    (0x000080e7, "jalr ra, 0(ra)",       "jalr", 1, 1, 0, 0),
    (0x00000073, "ecall",                "ecall", 0, 0, 0, 0),
]


class TestDecode(unittest.TestCase):
    def test_fields_and_immediates(self):
        for word, asm, name, rd, rs1, rs2, imm in CASES:
            with self.subTest(asm=asm):
                inst = decode(word)
                self.assertEqual(inst.name, name)
                self.assertEqual((inst.rd, inst.rs1, inst.rs2), (rd, rs1, rs2), "register fields")
                self.assertEqual(inst.imm, imm & 0xFFFFFFFF,
                                 f"immediate of '{asm}' (0x{word:08x}): got 0x{inst.imm:08x}")


if __name__ == "__main__":
    unittest.main()
