"""The common interface of the simulator: ALU operation codes and the
decoded instruction.

ALU operations
    The same 4-bit alu_op codes as the ALU you built in SystemVerilog
    (include/riscv_alu_constants.sv). Your alu(alu_op, op1, op2) takes one
    of these; like the hardware, any other code performs ADD.

Decoded instructions
    Your decode(word) returns an Instruction: the instruction's name, its
    format (one of FORMATS) and the fields that format has (FIELDS). Set
    the fields the format does not have to None. For example:

        addi x5, x0, -1     Instruction("addi", "I", rd=5, rs1=0, imm=0xffffffff)
        sw x5, 12(x9)       Instruction("sw", "S", rs1=9, rs2=5, imm=12)
        beq x5, x6, -20     Instruction("beq", "B", rs1=5, rs2=6, imm=0xffffffec)
        lui x10, 0x12345    Instruction("lui", "U", rd=10, imm=0x12345000)

    name  the lower-case RV32I name: "add", "addi", "lw", "beq", "ecall", ...
    rd, rs1, rs2   register numbers, 0 to 31
    imm   the immediate as the hardware's immediate generator produces it:
          sign-extended to 32 bits and stored as an unsigned 32-bit integer
          (what sign_extend() returns). Branch and jump immediates are byte
          offsets (bit 0 is 0). U-format immediates keep their 20 bits in
          place (bits 31:12), so lui's imm is the value it writes. For
          slli, srli and srai imm is the 5-bit shift amount. ecall is an
          I-format instruction with rd, rs1 and imm all 0.
"""
from dataclasses import dataclass

# ALU operation codes (alu_op)
ALUOP_AND = 0b0000
ALUOP_OR = 0b0001
ALUOP_ADD = 0b0010
ALUOP_SUB = 0b0110
ALUOP_LT = 0b0111
ALUOP_LTU = 0b1011
ALUOP_SRL = 0b1000
ALUOP_SLL = 0b1001
ALUOP_SRA = 0b1010
ALUOP_XOR = 0b1101

ALUOP_NAMES = {ALUOP_AND: "AND", ALUOP_OR: "OR", ALUOP_ADD: "ADD", ALUOP_SUB: "SUB",
               ALUOP_LT: "LT", ALUOP_LTU: "LTU", ALUOP_SRL: "SRL", ALUOP_SLL: "SLL",
               ALUOP_SRA: "SRA", ALUOP_XOR: "XOR"}

# Instruction formats and the fields each one has
FORMATS = ("R", "I", "S", "B", "U", "J")
FIELDS = {
    "R": ("rd", "rs1", "rs2"),
    "I": ("rd", "rs1", "imm"),
    "S": ("rs1", "rs2", "imm"),
    "B": ("rs1", "rs2", "imm"),
    "U": ("rd", "imm"),
    "J": ("rd", "imm"),
}


@dataclass
class Instruction:
    """One decoded instruction (see the top of this file)."""
    name: str
    fmt: str
    rd: int = None
    rs1: int = None
    rs2: int = None
    imm: int = None
