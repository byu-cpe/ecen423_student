"""Tests for your simulator (provided). Run them in this directory:

    make test1      Exercise 1: alu()
    make test2      Exercise 2: decode() and disassemble()
    make test3      Exercise 3: step()
    make test       all of them (writes work/test.log for the pass-off)

or one group at a time: python3 -m unittest -v test_sim.TestExercise3Branches

Exercise 1 calls your alu() with each operation code. Exercise 2 decodes
and disassembles every kind of instruction, then disassembles whole
programs and compares them with RARS.

Each Exercise 3 case puts one instruction at address 0x100, sets some
registers, runs your step() once and checks every register, the new PC,
the Step you return and memory. Registers a case does not set start at 0xAA0n0n0n
(n = the register number), so reading or writing the wrong register
shows up. Memory holds 0x8081f2f3 at 0x2000 and 0x12345678 at 0x2004.

The machine code and RARS's disassembly of each case came from RARS.
"""
import pathlib
import unittest

from rvlib import ABI_NAMES, FIELDS, FORMATS, Instruction, SimulationError, State, to_signed, u32
from rvlib.isa import (ALUOP_ADD, ALUOP_AND, ALUOP_LT, ALUOP_LTU, ALUOP_NAMES, ALUOP_OR,
                       ALUOP_SLL, ALUOP_SRA, ALUOP_SRL, ALUOP_SUB, ALUOP_XOR)
from rvlib.check import compare_disassembly, compare_run, same_instruction
from rvlib.run import check_step

try:
    import sim
except ModuleNotFoundError as e:
    if e.name != "sim":
        raise
    raise SystemExit("sim.py not found. Start your simulator from the template:\n"
                     "    cp sim_template.py sim.py")

HERE = pathlib.Path(__file__).resolve().parent
REG = {name: n for n, name in enumerate(ABI_NAMES)}
PC = 0x100
MEMORY = {0x2000: 0x8081F2F3, 0x2004: 0x12345678}


class C:
    """One test case: an instruction, the registers it starts with, and what must change."""

    def __init__(self, asm, word, regs, expect=None, expect_mem=None, next_pc=None,
                 address=None, halted=False):
        self.asm, self.word, self.regs = asm, word, regs
        self.expect, self.expect_mem = expect or {}, expect_mem or {}
        self.next_pc, self.address, self.halted = next_pc, address, halted


ALU_CASES = [
    (ALUOP_AND, 0xf0f0f0f0, 0xff00ff00, 0xf000f000),
    (ALUOP_AND, 0xffffffff, 0x12345678, 0x12345678),
    (ALUOP_OR, 0xf0f0f0f0, 0xff00ff00, 0xfff0fff0),
    (ALUOP_OR, 0xffffffff, 0x12345678, 0xffffffff),
    (ALUOP_ADD, 0x00000005, 0x00000007, 0x0000000c),
    (ALUOP_ADD, 0xffffffff, 0x00000001, 0x00000000),
    (ALUOP_ADD, 0x7fffffff, 0x00000001, 0x80000000),
    (ALUOP_ADD, 0x00000000, 0x00000001, 0x00000001),
    (ALUOP_ADD, 0x80000000, 0x00000001, 0x80000001),
    (ALUOP_SUB, 0x00000005, 0x00000007, 0xfffffffe),
    (ALUOP_SUB, 0xffffffff, 0x00000001, 0xfffffffe),
    (ALUOP_SUB, 0x7fffffff, 0x00000001, 0x7ffffffe),
    (ALUOP_SUB, 0x00000000, 0x00000001, 0xffffffff),
    (ALUOP_SUB, 0x80000000, 0x00000001, 0x7fffffff),
    (ALUOP_LT, 0x00000001, 0x00000005, 0x00000001),
    (ALUOP_LT, 0x00000005, 0x00000001, 0x00000000),
    (ALUOP_LT, 0x00000005, 0x00000005, 0x00000000),
    (ALUOP_LT, 0xffffffff, 0x00000001, 0x00000001),
    (ALUOP_LT, 0x00000001, 0xffffffff, 0x00000000),
    (ALUOP_LT, 0x80000000, 0x7fffffff, 0x00000001),
    (ALUOP_LTU, 0x00000001, 0x00000005, 0x00000001),
    (ALUOP_LTU, 0x00000005, 0x00000001, 0x00000000),
    (ALUOP_LTU, 0x00000005, 0x00000005, 0x00000000),
    (ALUOP_LTU, 0xffffffff, 0x00000001, 0x00000000),
    (ALUOP_LTU, 0x00000001, 0xffffffff, 0x00000001),
    (ALUOP_LTU, 0x80000000, 0x7fffffff, 0x00000000),
    (ALUOP_SRL, 0x80000001, 0x00000004, 0x08000000),
    (ALUOP_SRL, 0x80000001, 0x00000000, 0x80000001),
    (ALUOP_SRL, 0x80000001, 0x0000001f, 0x00000001),
    (ALUOP_SRL, 0x80000001, 0x00000023, 0x10000000),
    (ALUOP_SRL, 0x12345678, 0xfffffff8, 0x00000012),
    (ALUOP_SLL, 0x80000001, 0x00000004, 0x00000010),
    (ALUOP_SLL, 0x80000001, 0x00000000, 0x80000001),
    (ALUOP_SLL, 0x80000001, 0x0000001f, 0x80000000),
    (ALUOP_SLL, 0x80000001, 0x00000023, 0x00000008),
    (ALUOP_SLL, 0x12345678, 0xfffffff8, 0x78000000),
    (ALUOP_SRA, 0x80000001, 0x00000004, 0xf8000000),
    (ALUOP_SRA, 0x80000001, 0x00000000, 0x80000001),
    (ALUOP_SRA, 0x80000001, 0x0000001f, 0xffffffff),
    (ALUOP_SRA, 0x80000001, 0x00000023, 0xf0000000),
    (ALUOP_SRA, 0x12345678, 0xfffffff8, 0x00000012),
    (ALUOP_XOR, 0xf0f0f0f0, 0xff00ff00, 0x0ff00ff0),
    (ALUOP_XOR, 0xffffffff, 0x12345678, 0xedcba987),
    (0b0011, 0x00000005, 0x00000007, 0x0000000c),
    (0b1111, 0x00000005, 0x00000007, 0x0000000c),
]

DECODE_CASES = [
    (0x00628533, "add", "R", dict(rd=10, rs1=5, rs2=6)),                      # add x10,x5,x6
    (0x40628533, "sub", "R", dict(rd=10, rs1=5, rs2=6)),                      # sub x10,x5,x6
    (0x0062f533, "and", "R", dict(rd=10, rs1=5, rs2=6)),                      # and x10,x5,x6
    (0x0062e533, "or", "R", dict(rd=10, rs1=5, rs2=6)),                       # or x10,x5,x6
    (0x0062c533, "xor", "R", dict(rd=10, rs1=5, rs2=6)),                      # xor x10,x5,x6
    (0x0062a533, "slt", "R", dict(rd=10, rs1=5, rs2=6)),                      # slt x10,x5,x6
    (0x0062b533, "sltu", "R", dict(rd=10, rs1=5, rs2=6)),                     # sltu x10,x5,x6
    (0x00629533, "sll", "R", dict(rd=10, rs1=5, rs2=6)),                      # sll x10,x5,x6
    (0x0062d533, "srl", "R", dict(rd=10, rs1=5, rs2=6)),                      # srl x10,x5,x6
    (0x4062d533, "sra", "R", dict(rd=10, rs1=5, rs2=6)),                      # sra x10,x5,x6
    (0xfff28513, "addi", "I", dict(rd=10, rs1=5, imm=0xffffffff)),            # addi x10,x5,0xffffffff
    (0x7ff28513, "addi", "I", dict(rd=10, rs1=5, imm=0x000007ff)),            # addi x10,x5,0x000007ff
    (0x80028513, "addi", "I", dict(rd=10, rs1=5, imm=0xfffff800)),            # addi x10,x5,0xfffff800
    (0x00128293, "addi", "I", dict(rd=5, rs1=5, imm=0x00000001)),             # addi x5,x5,1
    (0xfff2a513, "slti", "I", dict(rd=10, rs1=5, imm=0xffffffff)),            # slti x10,x5,0xffffffff
    (0xfff2b513, "sltiu", "I", dict(rd=10, rs1=5, imm=0xffffffff)),           # sltiu x10,x5,0xffffffff
    (0x00a2b513, "sltiu", "I", dict(rd=10, rs1=5, imm=0x0000000a)),           # sltiu x10,x5,10
    (0xfff2c513, "xori", "I", dict(rd=10, rs1=5, imm=0xffffffff)),            # xori x10,x5,0xffffffff
    (0x7f02e513, "ori", "I", dict(rd=10, rs1=5, imm=0x000007f0)),             # ori x10,x5,0x000007f0
    (0xff02f513, "andi", "I", dict(rd=10, rs1=5, imm=0xfffffff0)),            # andi x10,x5,0xfffffff0
    (0x01f29513, "slli", "I", dict(rd=10, rs1=5, imm=0x0000001f)),            # slli x10,x5,31
    (0x01f2d513, "srli", "I", dict(rd=10, rs1=5, imm=0x0000001f)),            # srli x10,x5,31
    (0x41f2d513, "srai", "I", dict(rd=10, rs1=5, imm=0x0000001f)),            # srai x10,x5,31
    (0x4042d513, "srai", "I", dict(rd=10, rs1=5, imm=0x00000004)),            # srai x10,x5,4
    (0x80000537, "lui", "U", dict(rd=10, imm=0x80000000)),                    # lui x10,0x00080000
    (0x12345537, "lui", "U", dict(rd=10, imm=0x12345000)),                    # lui x10,0x00012345
    (0x00001517, "auipc", "U", dict(rd=10, imm=0x00001000)),                  # auipc x10,1
    (0xfffff517, "auipc", "U", dict(rd=10, imm=0xfffff000)),                  # auipc x10,0x000fffff
    (0x00628033, "add", "R", dict(rd=0, rs1=5, rs2=6)),                       # add x0,x5,x6
    (0x00528013, "addi", "I", dict(rd=0, rs1=5, imm=0x00000005)),             # addi x0,x5,5
    (0x00001037, "lui", "U", dict(rd=0, imm=0x00001000)),                     # lui x0,1
    (0x0042a503, "lw", "I", dict(rd=10, rs1=5, imm=0x00000004)),              # lw x10,4(x5)
    (0xffc2a503, "lw", "I", dict(rd=10, rs1=5, imm=0xfffffffc)),              # lw x10,0xfffffffc(x5)
    (0x00028503, "lb", "I", dict(rd=10, rs1=5, imm=0x00000000)),              # lb x10,0(x5)
    (0x00328503, "lb", "I", dict(rd=10, rs1=5, imm=0x00000003)),              # lb x10,3(x5)
    (0x0002c503, "lbu", "I", dict(rd=10, rs1=5, imm=0x00000000)),             # lbu x10,0(x5)
    (0x0072c503, "lbu", "I", dict(rd=10, rs1=5, imm=0x00000007)),             # lbu x10,7(x5)
    (0x00029503, "lh", "I", dict(rd=10, rs1=5, imm=0x00000000)),              # lh x10,0(x5)
    (0x00229503, "lh", "I", dict(rd=10, rs1=5, imm=0x00000002)),              # lh x10,2(x5)
    (0x0022d503, "lhu", "I", dict(rd=10, rs1=5, imm=0x00000002)),             # lhu x10,2(x5)
    (0x00629503, "lh", "I", dict(rd=10, rs1=5, imm=0x00000006)),              # lh x10,6(x5)
    (0x006280a3, "sb", "S", dict(rs1=5, rs2=6, imm=0x00000001)),              # sb x6,1(x5)
    (0x00629123, "sh", "S", dict(rs1=5, rs2=6, imm=0x00000002)),              # sh x6,2(x5)
    (0x0062a223, "sw", "S", dict(rs1=5, rs2=6, imm=0x00000004)),              # sw x6,4(x5)
    (0xfe62ae23, "sw", "S", dict(rs1=5, rs2=6, imm=0xfffffffc)),              # sw x6,0xfffffffc(x5)
    (0x0042a003, "lw", "I", dict(rd=0, rs1=5, imm=0x00000004)),               # lw x0,4(x5)
    (0x00628463, "beq", "B", dict(rs1=5, rs2=6, imm=0x00000008)),             # beq x5,x6,0x00000008
    (0xfe629ce3, "bne", "B", dict(rs1=5, rs2=6, imm=0xfffffff8)),             # bne x5,x6,0xfffffff8
    (0x0062c863, "blt", "B", dict(rs1=5, rs2=6, imm=0x00000010)),             # blt x5,x6,0x00000010
    (0x0062d863, "bge", "B", dict(rs1=5, rs2=6, imm=0x00000010)),             # bge x5,x6,0x00000010
    (0x0062e863, "bltu", "B", dict(rs1=5, rs2=6, imm=0x00000010)),            # bltu x5,x6,0x00000010
    (0x0062f863, "bgeu", "B", dict(rs1=5, rs2=6, imm=0x00000010)),            # bgeu x5,x6,0x00000010
    (0x006280e3, "beq", "B", dict(rs1=5, rs2=6, imm=0x00000800)),             # beq x5,x6,0x00000800
    (0x806280e3, "beq", "B", dict(rs1=5, rs2=6, imm=0xfffff800)),             # beq x5,x6,0xfffff800
    (0x010000ef, "jal", "J", dict(rd=1, imm=0x00000010)),                     # jal x1,0x00000010
    (0x801ff0ef, "jal", "J", dict(rd=1, imm=0xfffff800)),                     # jal x1,0xfffff800
    (0x0080006f, "jal", "J", dict(rd=0, imm=0x00000008)),                     # jal x0,0x00000008
    (0x000280e7, "jalr", "I", dict(rd=1, rs1=5, imm=0x00000000)),             # jalr x1,x5,0
    (0x004280e7, "jalr", "I", dict(rd=1, rs1=5, imm=0x00000004)),             # jalr x1,x5,4
    (0xffc280e7, "jalr", "I", dict(rd=1, rs1=5, imm=0xfffffffc)),             # jalr x1,x5,0xfffffffc
    (0x000282e7, "jalr", "I", dict(rd=5, rs1=5, imm=0x00000000)),             # jalr x5,x5,0
    (0x00008067, "jalr", "I", dict(rd=0, rs1=1, imm=0x00000000)),             # jalr x0,x1,0
    (0x00000073, "ecall", "I", dict(rd=0, rs1=0, imm=0x00000000)),            # ecall
]

# Words that are not RV32I instructions (decode() must raise SimulationError)
BAD_WORDS = [0x00000000, 0xffffffff,
             0x4062c5b3]           # xor with funct7 = 0x20

ALU_INSTRUCTION_CASES = [
    C("add a0, t0, t1", 0x00628533, {"t0": 5, "t1": 7}, expect={"a0": 12}, next_pc=0x00000104),
    C("add a0, t0, t1", 0x00628533, {"t0": 0xffffffff, "t1": 1}, expect={"a0": 0}, next_pc=0x00000104),
    C("sub a0, t0, t1", 0x40628533, {"t0": 5, "t1": 7}, expect={"a0": 0xfffffffe}, next_pc=0x00000104),
    C("sub a0, t0, t1", 0x40628533, {"t0": 0x80000000, "t1": 1}, expect={"a0": 0x7fffffff}, next_pc=0x00000104),
    C("and a0, t0, t1", 0x0062f533, {"t0": 0xf0f0f0f0, "t1": 0xff00ff00}, expect={"a0": 0xf000f000}, next_pc=0x00000104),
    C("or a0, t0, t1", 0x0062e533, {"t0": 0xf0f0f0f0, "t1": 0xff00ff00}, expect={"a0": 0xfff0fff0}, next_pc=0x00000104),
    C("xor a0, t0, t1", 0x0062c533, {"t0": 0xf0f0f0f0, "t1": 0xff00ff00}, expect={"a0": 0x0ff00ff0}, next_pc=0x00000104),
    C("slt a0, t0, t1", 0x0062a533, {"t0": 0xffffffff, "t1": 1}, expect={"a0": 1}, next_pc=0x00000104),
    C("slt a0, t0, t1", 0x0062a533, {"t0": 1, "t1": 0xffffffff}, expect={"a0": 0}, next_pc=0x00000104),
    C("sltu a0, t0, t1", 0x0062b533, {"t0": 0xffffffff, "t1": 1}, expect={"a0": 0}, next_pc=0x00000104),
    C("sltu a0, t0, t1", 0x0062b533, {"t0": 1, "t1": 0xffffffff}, expect={"a0": 1}, next_pc=0x00000104),
    C("sll a0, t0, t1", 0x00629533, {"t0": 0x80000001, "t1": 35}, expect={"a0": 8}, next_pc=0x00000104),
    C("srl a0, t0, t1", 0x0062d533, {"t0": 0x80000000, "t1": 4}, expect={"a0": 0x08000000}, next_pc=0x00000104),
    C("sra a0, t0, t1", 0x4062d533, {"t0": 0x80000000, "t1": 4}, expect={"a0": 0xf8000000}, next_pc=0x00000104),
    C("sra a0, t0, t1", 0x4062d533, {"t0": 0x70000000, "t1": 36}, expect={"a0": 0x07000000}, next_pc=0x00000104),
    C("addi a0, t0, -1", 0xfff28513, {"t0": 0}, expect={"a0": 0xffffffff}, next_pc=0x00000104),
    C("addi a0, t0, 2047", 0x7ff28513, {"t0": 1}, expect={"a0": 0x00000800}, next_pc=0x00000104),
    C("addi a0, t0, -2048", 0x80028513, {"t0": 0}, expect={"a0": 0xfffff800}, next_pc=0x00000104),
    C("addi t0, t0, 1", 0x00128293, {"t0": 41}, expect={"t0": 42}, next_pc=0x00000104),
    C("slti a0, t0, -1", 0xfff2a513, {"t0": 0xfffffffe}, expect={"a0": 1}, next_pc=0x00000104),
    C("slti a0, t0, -1", 0xfff2a513, {"t0": 5}, expect={"a0": 0}, next_pc=0x00000104),
    C("sltiu a0, t0, -1", 0xfff2b513, {"t0": 5}, expect={"a0": 1}, next_pc=0x00000104),
    C("sltiu a0, t0, 10", 0x00a2b513, {"t0": 0xffffffff}, expect={"a0": 0}, next_pc=0x00000104),
    C("xori a0, t0, -1", 0xfff2c513, {"t0": 0x0f0f0f0f}, expect={"a0": 0xf0f0f0f0}, next_pc=0x00000104),
    C("ori a0, t0, 0x7f0", 0x7f02e513, {"t0": 15}, expect={"a0": 0x000007ff}, next_pc=0x00000104),
    C("andi a0, t0, -16", 0xff02f513, {"t0": 0x12345678}, expect={"a0": 0x12345670}, next_pc=0x00000104),
    C("slli a0, t0, 31", 0x01f29513, {"t0": 3}, expect={"a0": 0x80000000}, next_pc=0x00000104),
    C("srli a0, t0, 31", 0x01f2d513, {"t0": 0x80000000}, expect={"a0": 1}, next_pc=0x00000104),
    C("srai a0, t0, 31", 0x41f2d513, {"t0": 0x80000000}, expect={"a0": 0xffffffff}, next_pc=0x00000104),
    C("srai a0, t0, 4", 0x4042d513, {"t0": 0x70000000}, expect={"a0": 0x07000000}, next_pc=0x00000104),
    C("lui a0, 0x80000", 0x80000537, {}, expect={"a0": 0x80000000}, next_pc=0x00000104),
    C("lui a0, 0x12345", 0x12345537, {}, expect={"a0": 0x12345000}, next_pc=0x00000104),
    C("auipc a0, 1", 0x00001517, {}, expect={"a0": 0x00001100}, next_pc=0x00000104),
    C("auipc a0, 0xfffff", 0xfffff517, {}, expect={"a0": 0xfffff100}, next_pc=0x00000104),
    C("add zero, t0, t1", 0x00628033, {"t0": 5, "t1": 7}, next_pc=0x00000104),
    C("addi zero, t0, 5", 0x00528013, {"t0": 5}, next_pc=0x00000104),
    C("lui zero, 1", 0x00001037, {}, next_pc=0x00000104),
]

MEMORY_CASES = [
    C("lw a0, 4(t0)", 0x0042a503, {"t0": 0x00002000}, expect={"a0": 0x12345678}, next_pc=0x00000104, address=0x00002004),
    C("lw a0, -4(t0)", 0xffc2a503, {"t0": 0x00002008}, expect={"a0": 0x12345678}, next_pc=0x00000104, address=0x00002004),
    C("lb a0, 0(t0)", 0x00028503, {"t0": 0x00002000}, expect={"a0": 0xfffffff3}, next_pc=0x00000104, address=0x00002000),
    C("lb a0, 3(t0)", 0x00328503, {"t0": 0x00002000}, expect={"a0": 0xffffff80}, next_pc=0x00000104, address=0x00002003),
    C("lbu a0, 0(t0)", 0x0002c503, {"t0": 0x00002000}, expect={"a0": 243}, next_pc=0x00000104, address=0x00002000),
    C("lbu a0, 7(t0)", 0x0072c503, {"t0": 0x00002000}, expect={"a0": 18}, next_pc=0x00000104, address=0x00002007),
    C("lh a0, 0(t0)", 0x00029503, {"t0": 0x00002000}, expect={"a0": 0xfffff2f3}, next_pc=0x00000104, address=0x00002000),
    C("lh a0, 2(t0)", 0x00229503, {"t0": 0x00002000}, expect={"a0": 0xffff8081}, next_pc=0x00000104, address=0x00002002),
    C("lhu a0, 2(t0)", 0x0022d503, {"t0": 0x00002000}, expect={"a0": 0x00008081}, next_pc=0x00000104, address=0x00002002),
    C("lh a0, 6(t0)", 0x00629503, {"t0": 0x00002000}, expect={"a0": 0x00001234}, next_pc=0x00000104, address=0x00002006),
    C("sb t1, 1(t0)", 0x006280a3, {"t0": 0x00002000, "t1": 0xaabbccdd}, expect_mem={0x2000: 0x8081ddf3}, next_pc=0x00000104, address=0x00002001),
    C("sh t1, 2(t0)", 0x00629123, {"t0": 0x00002000, "t1": 0xaabbccdd}, expect_mem={0x2000: 0xccddf2f3}, next_pc=0x00000104, address=0x00002002),
    C("sw t1, 4(t0)", 0x0062a223, {"t0": 0x00002000, "t1": 0xaabbccdd}, expect_mem={0x2004: 0xaabbccdd}, next_pc=0x00000104, address=0x00002004),
    C("sw t1, -4(t0)", 0xfe62ae23, {"t0": 0x00002008, "t1": 0xaabbccdd}, expect_mem={0x2004: 0xaabbccdd}, next_pc=0x00000104, address=0x00002004),
    C("lw zero, 4(t0)", 0x0042a003, {"t0": 0x00002000}, next_pc=0x00000104, address=0x00002004),
]

BRANCH_CASES = [
    C("beq t0, t1, +8", 0x00628463, {"t0": 5, "t1": 5}, next_pc=0x00000108),
    C("beq t0, t1, +8", 0x00628463, {"t0": 5, "t1": 6}, next_pc=0x00000104),
    C("bne t0, t1, -8", 0xfe629ce3, {"t0": 5, "t1": 6}, next_pc=0x000000f8),
    C("bne t0, t1, -8", 0xfe629ce3, {"t0": 5, "t1": 5}, next_pc=0x00000104),
    C("blt t0, t1, +16", 0x0062c863, {"t0": 0xffffffff, "t1": 1}, next_pc=0x00000110),
    C("blt t0, t1, +16", 0x0062c863, {"t0": 1, "t1": 1}, next_pc=0x00000104),
    C("bge t0, t1, +16", 0x0062d863, {"t0": 0xffffffff, "t1": 1}, next_pc=0x00000104),
    C("bge t0, t1, +16", 0x0062d863, {"t0": 1, "t1": 1}, next_pc=0x00000110),
    C("bltu t0, t1, +16", 0x0062e863, {"t0": 0xffffffff, "t1": 1}, next_pc=0x00000104),
    C("bltu t0, t1, +16", 0x0062e863, {"t0": 1, "t1": 0xffffffff}, next_pc=0x00000110),
    C("bgeu t0, t1, +16", 0x0062f863, {"t0": 0xffffffff, "t1": 1}, next_pc=0x00000110),
    C("bgeu t0, t1, +16", 0x0062f863, {"t0": 1, "t1": 0xffffffff}, next_pc=0x00000104),
    C("beq t0, t1, +2048", 0x006280e3, {"t0": 0, "t1": 0}, next_pc=0x00000900),
    C("beq t0, t1, -2048", 0x806280e3, {"t0": 0, "t1": 0}, next_pc=0xfffff900),
]

JUMP_CASES = [
    C("jal ra, +16", 0x010000ef, {}, expect={"ra": 0x00000104}, next_pc=0x00000110),
    C("jal ra, -2048", 0x801ff0ef, {}, expect={"ra": 0x00000104}, next_pc=0xfffff900),
    C("jal zero, +8", 0x0080006f, {}, next_pc=0x00000108),
    C("jalr ra, 0(t0)", 0x000280e7, {"t0": 0x00000200}, expect={"ra": 0x00000104}, next_pc=0x00000200),
    C("jalr ra, 4(t0)", 0x004280e7, {"t0": 0x00000301}, expect={"ra": 0x00000104}, next_pc=0x00000304),
    C("jalr ra, -4(t0)", 0xffc280e7, {"t0": 0x00000208}, expect={"ra": 0x00000104}, next_pc=0x00000204),
    C("jalr t0, 0(t0)", 0x000282e7, {"t0": 0x00000200}, expect={"t0": 0x00000104}, next_pc=0x00000200),
    C("jalr zero, 0(ra)", 0x00008067, {"ra": 64}, next_pc=0x00000040),
]

ECALL_CASES = [
    C("ecall", 0x00000073, {"a7": 10}, halted=True),
    C("ecall", 0x00000073, {"a7": 93}, halted=True),
]

# (machine code, the text RARS lists for it)
DISASSEMBLY_CASES = [
    (0x00628533, "add x10,x5,x6"),               # add a0, t0, t1
    (0x40628533, "sub x10,x5,x6"),               # sub a0, t0, t1
    (0x0062f533, "and x10,x5,x6"),               # and a0, t0, t1
    (0x0062e533, "or x10,x5,x6"),                # or a0, t0, t1
    (0x0062c533, "xor x10,x5,x6"),               # xor a0, t0, t1
    (0x0062a533, "slt x10,x5,x6"),               # slt a0, t0, t1
    (0x0062b533, "sltu x10,x5,x6"),              # sltu a0, t0, t1
    (0x00629533, "sll x10,x5,x6"),               # sll a0, t0, t1
    (0x0062d533, "srl x10,x5,x6"),               # srl a0, t0, t1
    (0x4062d533, "sra x10,x5,x6"),               # sra a0, t0, t1
    (0xfff28513, "addi x10,x5,0xffffffff"),      # addi a0, t0, -1
    (0x7ff28513, "addi x10,x5,0x000007ff"),      # addi a0, t0, 2047
    (0x80028513, "addi x10,x5,0xfffff800"),      # addi a0, t0, -2048
    (0x00128293, "addi x5,x5,1"),                # addi t0, t0, 1
    (0xfff2a513, "slti x10,x5,0xffffffff"),      # slti a0, t0, -1
    (0xfff2b513, "sltiu x10,x5,0xffffffff"),     # sltiu a0, t0, -1
    (0x00a2b513, "sltiu x10,x5,10"),             # sltiu a0, t0, 10
    (0xfff2c513, "xori x10,x5,0xffffffff"),      # xori a0, t0, -1
    (0x7f02e513, "ori x10,x5,0x000007f0"),       # ori a0, t0, 0x7f0
    (0xff02f513, "andi x10,x5,0xfffffff0"),      # andi a0, t0, -16
    (0x01f29513, "slli x10,x5,31"),              # slli a0, t0, 31
    (0x01f2d513, "srli x10,x5,31"),              # srli a0, t0, 31
    (0x41f2d513, "srai x10,x5,31"),              # srai a0, t0, 31
    (0x4042d513, "srai x10,x5,4"),               # srai a0, t0, 4
    (0x80000537, "lui x10,0x00080000"),          # lui a0, 0x80000
    (0x12345537, "lui x10,0x00012345"),          # lui a0, 0x12345
    (0x00001517, "auipc x10,1"),                 # auipc a0, 1
    (0xfffff517, "auipc x10,0x000fffff"),        # auipc a0, 0xfffff
    (0x00628033, "add x0,x5,x6"),                # add zero, t0, t1
    (0x00528013, "addi x0,x5,5"),                # addi zero, t0, 5
    (0x00001037, "lui x0,1"),                    # lui zero, 1
    (0x0042a503, "lw x10,4(x5)"),                # lw a0, 4(t0)
    (0xffc2a503, "lw x10,0xfffffffc(x5)"),       # lw a0, -4(t0)
    (0x00028503, "lb x10,0(x5)"),                # lb a0, 0(t0)
    (0x00328503, "lb x10,3(x5)"),                # lb a0, 3(t0)
    (0x0002c503, "lbu x10,0(x5)"),               # lbu a0, 0(t0)
    (0x0072c503, "lbu x10,7(x5)"),               # lbu a0, 7(t0)
    (0x00029503, "lh x10,0(x5)"),                # lh a0, 0(t0)
    (0x00229503, "lh x10,2(x5)"),                # lh a0, 2(t0)
    (0x0022d503, "lhu x10,2(x5)"),               # lhu a0, 2(t0)
    (0x00629503, "lh x10,6(x5)"),                # lh a0, 6(t0)
    (0x006280a3, "sb x6,1(x5)"),                 # sb t1, 1(t0)
    (0x00629123, "sh x6,2(x5)"),                 # sh t1, 2(t0)
    (0x0062a223, "sw x6,4(x5)"),                 # sw t1, 4(t0)
    (0xfe62ae23, "sw x6,0xfffffffc(x5)"),        # sw t1, -4(t0)
    (0x0042a003, "lw x0,4(x5)"),                 # lw zero, 4(t0)
    (0x00628463, "beq x5,x6,0x00000008"),        # beq t0, t1, +8
    (0xfe629ce3, "bne x5,x6,0xfffffff8"),        # bne t0, t1, -8
    (0x0062c863, "blt x5,x6,0x00000010"),        # blt t0, t1, +16
    (0x0062d863, "bge x5,x6,0x00000010"),        # bge t0, t1, +16
    (0x0062e863, "bltu x5,x6,0x00000010"),       # bltu t0, t1, +16
    (0x0062f863, "bgeu x5,x6,0x00000010"),       # bgeu t0, t1, +16
    (0x006280e3, "beq x5,x6,0x00000800"),        # beq t0, t1, +2048
    (0x806280e3, "beq x5,x6,0xfffff800"),        # beq t0, t1, -2048
    (0x010000ef, "jal x1,0x00000010"),           # jal ra, +16
    (0x801ff0ef, "jal x1,0xfffff800"),           # jal ra, -2048
    (0x0080006f, "jal x0,0x00000008"),           # jal zero, +8
    (0x000280e7, "jalr x1,x5,0"),                # jalr ra, 0(t0)
    (0x004280e7, "jalr x1,x5,4"),                # jalr ra, 4(t0)
    (0xffc280e7, "jalr x1,x5,0xfffffffc"),       # jalr ra, -4(t0)
    (0x000282e7, "jalr x5,x5,0"),                # jalr t0, 0(t0)
    (0x00008067, "jalr x0,x1,0"),                # jalr zero, 0(ra)
    (0x00000073, "ecall"),                       # ecall
]

PROGRAMS_ALU = ["alu_test.s"]
PROGRAMS = ["mem_test.s", "branch_test.s", "fib.s", "sort.s", "strings.s"]


def start_registers(case):
    regs = [0] + [0xAA000000 | n << 8 | n for n in range(1, 32)]
    for name, value in case.regs.items():
        regs[REG[name]] = value
    return regs


def describe(case):
    setup = ", ".join(f"{name}=0x{value:08x}" for name, value in case.regs.items())
    return f"'{case.asm}' (0x{case.word:08x})" + (f" with {setup}" if setup else "")


class StepTests(unittest.TestCase):
    def run_case(self, case):
        state = State(pc=PC, regs=start_registers(case))
        for address, word in MEMORY.items():
            state.memory.store(address, 4, word)
        state.memory.store(PC, 4, case.word)
        expected = list(state.regs)
        for name, value in case.expect.items():
            expected[REG[name]] = value

        result = sim.step(state)
        check_step(state, PC, result)

        problems = []
        for n in range(32):
            if state.regs[n] != expected[n]:
                problems.append(f"x{n} ({ABI_NAMES[n]}): expected 0x{expected[n]:08x}, got 0x{state.regs[n]:08x}")
        if state.halted != case.halted:
            problems.append(f"state.halted: expected {case.halted}, got {state.halted}")
        if not case.halted and state.pc != case.next_pc:
            problems.append(f"next PC: expected 0x{case.next_pc:08x}, got 0x{state.pc:08x}")
        if result.word != case.word:
            problems.append(f"Step.word: expected 0x{case.word:08x}, got 0x{result.word:08x}")
        if result.address != case.address:
            want = "None" if case.address is None else f"0x{case.address:08x}"
            got = "None" if result.address is None else f"0x{result.address:08x}"
            problems.append(f"Step.address (the load/store address): expected {want}, got {got}")
        for address in MEMORY:
            want = case.expect_mem.get(address, MEMORY[address])
            got = state.memory.load(address, 4)
            if got != want:
                problems.append(f"memory 0x{address:08x}: expected 0x{want:08x}, got 0x{got:08x}")
        if problems:
            self.fail(describe(case) + ":\n    " + "\n    ".join(problems))

    def run_cases(self, cases):
        for case in cases:
            with self.subTest(case.asm, **case.regs):
                self.run_case(case)

    def run_programs(self, programs):
        for program in programs:
            with self.subTest(program=program):
                diffs = compare_run(sim.step, HERE / program, max_instructions=1_000_000)
                self.assertEqual(diffs, [], f"{program} does not match RARS:\n  " + "\n  ".join(diffs))


def show_imm(value):
    if not isinstance(value, int):
        return repr(value)
    return f"0x{u32(value):08x} ({to_signed(u32(value))})"


class TestExercise1ALU(unittest.TestCase):
    def test_operations(self):
        for op, op1, op2, expected in ALU_CASES:
            name = ALUOP_NAMES.get(op, f"0b{op:04b} (not defined: ADD)")
            with self.subTest(name, op1=hex(op1), op2=hex(op2)):
                result = sim.alu(op, op1, op2)
                self.assertIsInstance(result, int, f"alu() must return an int, not {type(result).__name__}")
                self.assertEqual(result, expected,
                                 f"alu({name}, 0x{op1:08x}, 0x{op2:08x}): expected 0x{expected:08x}, got "
                                 + (f"0x{result:08x}" if 0 <= result <= 0xffffffff
                                    else f"{result} (not an unsigned 32-bit value: use u32())"))


class TestExercise2Decode(unittest.TestCase):
    def test_instructions(self):
        for word, name, fmt, fields in DECODE_CASES:
            with self.subTest(f"0x{word:08x} {name}"):
                i = sim.decode(word)
                self.assertIsInstance(i, Instruction, "decode() must return an Instruction")
                where = f"decode(0x{word:08x}) ({name})"
                self.assertEqual(i.name, name, f"{where}: name")
                self.assertIn(i.fmt, FORMATS, f"{where}: fmt must be one of {FORMATS}")
                self.assertEqual(i.fmt, fmt, f"{where}: fmt")
                problems = []
                for f in FIELDS[fmt]:
                    got, want = getattr(i, f), fields[f]
                    if f == "imm":
                        if not isinstance(got, int) or u32(got) != want:
                            problems.append(f"imm: expected {show_imm(want)}, got {show_imm(got)}")
                    elif got != want:
                        problems.append(f"{f}: expected {want}, got {got}")
                if problems:
                    self.fail(where + ":\n    " + "\n    ".join(problems))

    def test_bad_words(self):
        for word in BAD_WORDS:
            with self.subTest(f"0x{word:08x}"):
                with self.assertRaises(SimulationError, msg=f"decode(0x{word:08x}) is not an RV32I instruction"):
                    sim.decode(word)


class TestExercise2Disassemble(unittest.TestCase):
    def test_instructions(self):
        for word, expected in DISASSEMBLY_CASES:
            with self.subTest(f"0x{word:08x}"):
                mine = sim.disassemble(word)
                self.assertTrue(isinstance(mine, str) and same_instruction(mine, expected),
                                f"0x{word:08x}: RARS lists '{expected}', yours is '{mine}'")

    def test_programs(self):
        for program in PROGRAMS_ALU + PROGRAMS:
            with self.subTest(program=program):
                diffs = compare_disassembly(sim.disassemble, HERE / program)
                self.assertEqual(diffs, [], f"{program}:\n  " + "\n  ".join(diffs))


class TestExercise3ALU(StepTests):
    def test_instructions(self):
        self.run_cases(ALU_INSTRUCTION_CASES)

    def test_program(self):
        self.run_programs(PROGRAMS_ALU)


class TestExercise3LoadsStores(StepTests):
    def test_instructions(self):
        self.run_cases(MEMORY_CASES)


class TestExercise3Branches(StepTests):
    def test_instructions(self):
        self.run_cases(BRANCH_CASES)


class TestExercise3Jumps(StepTests):
    def test_instructions(self):
        self.run_cases(JUMP_CASES)


class TestExercise3Ecall(StepTests):
    def test_exit(self):
        self.run_cases(ECALL_CASES)


class TestExercise3Programs(StepTests):
    def test_programs(self):
        self.run_programs(PROGRAMS)


if __name__ == "__main__":
    unittest.main()
