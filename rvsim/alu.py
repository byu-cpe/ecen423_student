"""The ALU (Exercise 1).

The same operations and 4-bit alu_op codes as the ALU you built in
SystemVerilog (include/riscv_alu_constants.sv). op1, op2 and the result are
unsigned 32-bit integers; see bits.py.
"""
from .bits import u32, to_signed

ALUOP_AND = 0b0000
ALUOP_OR  = 0b0001
ALUOP_ADD = 0b0010
ALUOP_SUB = 0b0110
ALUOP_LT  = 0b0111
ALUOP_LTU = 0b1011
ALUOP_SRL = 0b1000
ALUOP_SLL = 0b1001
ALUOP_SRA = 0b1010
ALUOP_XOR = 0b1101


def alu(alu_op, op1, op2):
    """Return (result, zero) for the given operation.

    result: unsigned 32-bit integer. zero: True when result is 0.
    Like the hardware ALU, any alu_op not listed above performs ADD.
    Shifts use only the low 5 bits of op2.
    """
    raise NotImplementedError("Exercise 1: compute result for each alu_op")
    return result, result == 0
