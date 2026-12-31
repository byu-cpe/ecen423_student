"""RV32I instruction formats and names (provided).

decode.py uses these tables to name an instruction once it has pulled the
fields out of the 32-bit word.
"""

# Opcode (bits 6:0) -> instruction format
OP_R      = 0b0110011   # add, sub, and, ...
OP_IMM    = 0b0010011   # addi, andi, slli, ...
OP_LOAD   = 0b0000011   # lb, lh, lw, lbu, lhu
OP_STORE  = 0b0100011   # sb, sh, sw
OP_BRANCH = 0b1100011   # beq, bne, blt, bge, bltu, bgeu
OP_JAL    = 0b1101111
OP_JALR   = 0b1100111
OP_LUI    = 0b0110111
OP_AUIPC  = 0b0010111
OP_SYSTEM = 0b1110011   # ecall

FORMATS = {
    OP_R: "R", OP_IMM: "I", OP_LOAD: "I", OP_JALR: "I", OP_SYSTEM: "I",
    OP_STORE: "S", OP_BRANCH: "B", OP_LUI: "U", OP_AUIPC: "U", OP_JAL: "J",
}

# (opcode, funct3) -> name, for opcodes where funct3 alone picks the instruction
NAMES_F3 = {
    (OP_LOAD, 0b000): "lb", (OP_LOAD, 0b001): "lh", (OP_LOAD, 0b010): "lw",
    (OP_LOAD, 0b100): "lbu", (OP_LOAD, 0b101): "lhu",
    (OP_STORE, 0b000): "sb", (OP_STORE, 0b001): "sh", (OP_STORE, 0b010): "sw",
    (OP_BRANCH, 0b000): "beq", (OP_BRANCH, 0b001): "bne",
    (OP_BRANCH, 0b100): "blt", (OP_BRANCH, 0b101): "bge",
    (OP_BRANCH, 0b110): "bltu", (OP_BRANCH, 0b111): "bgeu",
    (OP_IMM, 0b000): "addi", (OP_IMM, 0b010): "slti", (OP_IMM, 0b011): "sltiu",
    (OP_IMM, 0b100): "xori", (OP_IMM, 0b110): "ori", (OP_IMM, 0b111): "andi",
    (OP_JALR, 0b000): "jalr",
}

# (opcode, funct3, funct7) -> name, for R-type and the immediate shifts
NAMES_F7 = {
    (OP_R, 0b000, 0x00): "add", (OP_R, 0b000, 0x20): "sub",
    (OP_R, 0b001, 0x00): "sll", (OP_R, 0b010, 0x00): "slt",
    (OP_R, 0b011, 0x00): "sltu", (OP_R, 0b100, 0x00): "xor",
    (OP_R, 0b101, 0x00): "srl", (OP_R, 0b101, 0x20): "sra",
    (OP_R, 0b110, 0x00): "or", (OP_R, 0b111, 0x00): "and",
    (OP_IMM, 0b001, 0x00): "slli", (OP_IMM, 0b101, 0x00): "srli",
    (OP_IMM, 0b101, 0x20): "srai",
}

NAMES_OP = {OP_JAL: "jal", OP_LUI: "lui", OP_AUIPC: "auipc"}


def instruction_name(opcode, funct3, funct7, word):
    """The instruction's name, or None if it isn't an RV32I instruction
    this simulator supports."""
    if opcode in NAMES_OP:
        return NAMES_OP[opcode]
    if opcode == OP_SYSTEM:
        return "ecall" if word == 0x00000073 else None
    if (opcode, funct3, funct7) in NAMES_F7:
        return NAMES_F7[(opcode, funct3, funct7)]
    if opcode == OP_IMM and funct3 in (0b001, 0b101):
        return None          # a shift with a bad funct7
    return NAMES_F3.get((opcode, funct3))


# Instruction classes, used for the instruction mix (stats.py)
CLASSES = {
    "alu":    {"add", "sub", "sll", "slt", "sltu", "xor", "srl", "sra", "or", "and",
               "addi", "slti", "sltiu", "xori", "ori", "andi", "slli", "srli", "srai",
               "lui", "auipc"},
    "load":   {"lb", "lh", "lw", "lbu", "lhu"},
    "store":  {"sb", "sh", "sw"},
    "branch": {"beq", "bne", "blt", "bge", "bltu", "bgeu"},
    "jump":   {"jal", "jalr"},
    "system": {"ecall"},
}
CLASS_OF = {name: cls for cls, names in CLASSES.items() for name in names}
