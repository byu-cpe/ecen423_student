"""The instruction decoder (Exercise 2).

decode(word) pulls the fields out of a 32-bit instruction and builds its
immediate. The bit positions are in the RISC-V reference card (and the
textbook's Figure 2.18 / green card).
"""
from dataclasses import dataclass

from .bits import field, sign_extend
from .isa import FORMATS, instruction_name


@dataclass
class Instruction:
    word: int       # the 32-bit instruction
    name: str       # "add", "lw", "beq", ... (None if not supported)
    fmt: str        # "R", "I", "S", "B", "U" or "J"
    opcode: int
    rd: int
    rs1: int
    rs2: int
    funct3: int
    funct7: int
    imm: int        # sign-extended immediate as an unsigned 32-bit value (0 for R-type)


class DecodeError(Exception):
    pass


def immediate(word, fmt):
    """The instruction's immediate, sign-extended to 32 bits (unsigned).

    I: imm[11:0] = word[31:20]
    S: imm[11:5] = word[31:25], imm[4:0] = word[11:7]
    B: imm[12|10:5] = word[31|30:25], imm[4:1|11] = word[11:8|7], imm[0] = 0
    U: imm[31:12] = word[31:12], imm[11:0] = 0
    J: imm[20|10:1|11|19:12] = word[31|30:21|20|19:12], imm[0] = 0
    R: no immediate (return 0)
    """
    raise NotImplementedError("Exercise 2: build the immediate for each format")


def decode(word):
    """Decode a 32-bit instruction word into an Instruction."""
    raise NotImplementedError("Exercise 2: extract opcode, rd, funct3, rs1, rs2 and funct7")
    fmt = FORMATS.get(opcode)
    if fmt is None:
        raise DecodeError(f"unknown opcode 0b{opcode:07b} in instruction 0x{word:08x}")
    name = instruction_name(opcode, funct3, funct7, word)
    if name is None:
        raise DecodeError(f"unsupported instruction 0x{word:08x}")
    return Instruction(word, name, fmt, opcode, rd, rs1, rs2, funct3, funct7,
                       immediate(word, fmt))
