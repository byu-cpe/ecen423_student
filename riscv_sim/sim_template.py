"""A RISC-V (RV32I) instruction set simulator.

This is a TEMPLATE. Don't edit it: copy it to sim.py and write your
simulator there (the template may be updated during the semester):

    cp sim_template.py sim.py

Run your simulator from this directory:
    python3 sim.py fib.s                          run a program and print the registers
    python3 sim.py fib.s --check                  compare the results with RARS
    python3 sim.py fib.s --disassemble [--check]  print (or check) your disassembly
    python3 sim.py fib.s --trace                  print each instruction as it runs
See rvlib/run.py for all of the options, and test_sim.py for the tests.

You write four functions. Their names, arguments and return values must
stay as they are, because the driver (rvlib/run.py) and the tests call
them:
    alu(alu_op, op1, op2) -> int         Exercise 1   (make test1)
    decode(word) -> Instruction          Exercise 2   (make test2)
    disassemble(word) -> str             Exercise 2   (make test2)
    step(state) -> Step                  Exercise 3   (make test3)

Everything else in this file is up to you: add as many functions,
constants and tables as you like, and organize them however you want.

All register values, operands and results are unsigned 32-bit integers
(0 to 0xFFFFFFFF). The helpers in rvlib/bits.py convert between forms:
    u32(x)                 keep the low 32 bits: u32(-1) == 0xFFFFFFFF
    to_signed(x)           read a 32-bit value as signed: to_signed(0xFFFFFFFF) == -1
    sign_extend(x, bits)   sign-extend a bits-wide field to 32 bits (unsigned)
    field(word, hi, lo)    bits hi..lo of word: field(0xABCD, 7, 4) == 0xC
"""
import sys

from rvlib import Instruction, SimulationError, Step, ecall, field, sign_extend, to_signed, u32
from rvlib import run
from rvlib.isa import (ALUOP_ADD, ALUOP_AND, ALUOP_LT, ALUOP_LTU, ALUOP_OR, ALUOP_SLL,
                       ALUOP_SRA, ALUOP_SRL, ALUOP_SUB, ALUOP_XOR)


def alu(alu_op, op1, op2):
    """Exercise 1: return the result of one ALU operation.

    Arguments:
        alu_op  one of the 4-bit ALUOP_ codes imported above: the same codes
                as your SystemVerilog ALU (include/riscv_alu_constants.sv)
        op1     first operand, an unsigned 32-bit integer
        op2     second operand, an unsigned 32-bit integer

    Returns the result as an unsigned 32-bit integer:
        ALUOP_AND  op1 & op2              ALUOP_SLL  op1 << op2[4:0]
        ALUOP_OR   op1 | op2              ALUOP_SRL  op1 >> op2[4:0] (logical)
        ALUOP_XOR  op1 ^ op2              ALUOP_SRA  op1 >> op2[4:0] (arithmetic)
        ALUOP_ADD  op1 + op2              ALUOP_LT   1 if op1 < op2 (signed), else 0
        ALUOP_SUB  op1 - op2              ALUOP_LTU  1 if op1 < op2 (unsigned), else 0
    Any other code performs ADD, as the hardware does.

    Things to watch:
      * Shifts use only the low 5 bits of op2 (op2 & 0x1F).
      * ADD, SUB and SLL can produce values outside 0..0xFFFFFFFF in
        Python: wrap them with u32().
      * LT and SRA need the signed values: use to_signed(). Convert the
        SRA result back with u32().
      * A comparison gives True/False; return int(...) so the result is 1/0.

    Example: alu(ALUOP_SUB, 5, 7) == 0xFFFFFFFE
    """
    raise NotImplementedError("Exercise 1: alu()")


def decode(word):
    """Exercise 2: return the Instruction that a 32-bit instruction word encodes.

    Arguments:
        word    the instruction, an unsigned 32-bit integer

    Returns Instruction(name, fmt, rd, rs1, rs2, imm) (see rvlib/isa.py):
        name    the lower-case RV32I name: "add", "addi", "lw", "beq", "ecall", ...
        fmt     the format, one of "R", "I", "S", "B", "U", "J"
        rd, rs1, rs2
                the register numbers (0 to 31) the format has:
                    R: rd rs1 rs2    I: rd rs1 imm    S, B: rs1 rs2 imm
                    U, J: rd imm
                Leave the fields the format doesn't have as None.
        imm     the immediate, sign-extended to 32 bits and stored unsigned
                (what sign_extend() returns); None for R.
                  * B and J: the byte offset (bit 0 is always 0). The offset
                    bits are scattered through the word: check the format
                    table in the reference card carefully.
                  * U (lui, auipc): bits 31:12 of the word, kept in place
                    (low 12 bits 0), so it is the value lui writes.
                  * slli, srli, srai: the 5-bit shift amount (bits 24:20).
                    Bit 30 is what tells srli and srai apart.
                  * ecall: I format with rd, rs1 and imm all 0.

    Instructions to support: the RV32I instructions in the lab write-up:
        R: add sub and or xor slt sltu sll srl sra
        I: addi andi ori xori slti sltiu slli srli srai
           lb lh lw lbu lhu   jalr   ecall
        S: sb sh sw      B: beq bne blt bge bltu bgeu
        U: lui auipc     J: jal
    The opcode (bits 6:0) picks the group; funct3 (bits 14:12) and
    funct7 (bits 31:25) pick the instruction within it.
    Raise SimulationError for any word that is not one of these.

    Examples:
        decode(0x00628533) == Instruction("add", "R", rd=10, rs1=5, rs2=6)
        decode(0xfff00293) == Instruction("addi", "I", rd=5, rs1=0, imm=0xFFFFFFFF)
        decode(0x00c4a223) == Instruction("sw", "S", rs1=9, rs2=12, imm=4)
        decode(0x12345537) == Instruction("lui", "U", rd=10, imm=0x12345000)
    """
    raise NotImplementedError("Exercise 2: decode()")


def disassemble(word):
    """Exercise 2: return the assembly text of one instruction.

    Arguments:
        word    the instruction, an unsigned 32-bit integer

    Returns a string such as "addi x5, x0, -1". Call your decode() and
    format its fields; use the register numbers (or ABI names) and put the
    operands in the order RARS lists them:
        R              add x10, x5, x6
        I (ALU, jalr)  addi x5, x0, -1       slli x10, x7, 3      jalr x1, x5, 0
        I (loads)      lw x6, -4(x8)
        S              sw x5, 12(x9)
        B              beq x5, x6, -20       (offset in bytes, from this instruction)
        U              lui x10, 0x12345      (the 20-bit upper immediate)
        J              jal x1, 2048          (offset in bytes)
        ecall          ecall
    Print immediates as signed decimal numbers (to_signed()), except the
    U immediate. Spacing, commas, t0 versus x5 and -4 versus 0xfffffffc
    don't matter to the tests.
    """
    raise NotImplementedError("Exercise 2: disassemble()")


def step(state):
    """Exercise 3: run the one instruction at state.pc and return a Step.

    Arguments:
        state   the processor state (rvlib/state.py):
                  state.pc      address of the instruction to run
                  state.regs    list of the 32 registers (state.regs[5] is x5),
                                unsigned 32-bit integers
                  state.memory  the memory: memory.load(address, size) returns
                                size (1, 2 or 4) bytes as an unsigned number;
                                memory.store(address, size, value) writes them
                  state.halted  True once the program has exited (ecall sets it)

    What step() must do:
      1. Fetch the instruction: word = state.memory.load(state.pc, 4)
      2. Decode it with your decode().
      3. Execute it: use your alu() for the ALU instructions; compute the
         address for loads and stores; decide whether a branch is taken.
      4. Write the result to rd, unless rd is 0 (x0 is always 0).
      5. Set state.pc to the next instruction: pc + 4, or the branch or
         jump target.
      6. Return Step(pc, word, next_pc, address):
           pc        the address of this instruction
           word      the instruction
           next_pc   the new state.pc
           address   the load or store address; None for other instructions

    Things to watch:
      * lb and lh sign-extend the loaded value (sign_extend()); lbu and lhu
        don't. memory.load() always returns the unsigned value.
      * jal and jalr write pc + 4 to rd. Compute jalr's target from rs1
        before writing rd, since rd and rs1 may be the same register, and
        clear bit 0 of the target.
      * auipc adds the U immediate to this instruction's pc.
      * ecall is provided: for an ecall instruction just call ecall(state)
        (rvlib/syscall.py). It performs the system call in a7 (exit, or
        printing) and sets state.halted when the program exits. It writes
        no register; the next PC is pc + 4 as usual.
    """
    raise NotImplementedError("Exercise 3: step()")


if __name__ == "__main__":
    sys.exit(run.main(step, disassemble))
