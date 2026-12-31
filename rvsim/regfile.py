"""The register file (Exercise 1): 32 registers of 32 bits, x0 always 0."""
from .bits import u32

ABI_NAMES = ["zero", "ra", "sp", "gp", "tp", "t0", "t1", "t2", "s0", "s1",
             "a0", "a1", "a2", "a3", "a4", "a5", "a6", "a7",
             "s2", "s3", "s4", "s5", "s6", "s7", "s8", "s9", "s10", "s11",
             "t3", "t4", "t5", "t6"]


class RegFile:
    def __init__(self):
        self.regs = [0] * 32

    def read(self, n):
        """Value of register xn (unsigned 32-bit)."""
        raise NotImplementedError("Exercise 1: read register n")

    def write(self, n, value):
        """Write value to register xn. Writes to x0 are ignored, and only the
        low 32 bits of value are kept."""
        raise NotImplementedError("Exercise 1: write register n (but never x0)")
