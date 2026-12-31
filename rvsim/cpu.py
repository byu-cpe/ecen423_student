"""The processor: fetch, decode and execute one instruction at a time.

Functional only: step() runs one whole instruction and there is no clock.
You write execute() (Exercise 3); everything else is provided.

Observers: any object in cpu.observers is told about every instruction and
memory access. The instruction mix (stats.py) and the trace are observers,
and later labs add more (a branch predictor, a cache) the same way, without
changing this file. An observer may define either method:

    instruction(cpu, pc, inst, next_pc)       after each instruction
    memory(cpu, pc, address, size, is_store)  on each load or store
"""
from .alu import (alu, ALUOP_ADD, ALUOP_SUB, ALUOP_AND, ALUOP_OR, ALUOP_XOR,
                  ALUOP_LT, ALUOP_LTU, ALUOP_SLL, ALUOP_SRL, ALUOP_SRA)
from .bits import u32, to_signed
from .decode import decode
from .memory import Memory
from .regfile import RegFile

TEXT_BASE = 0x00000000      # RARS "CompactTextAtZero" memory layout
DATA_BASE = 0x00002000
STACK_TOP = 0x00003FFC
GLOBAL_PTR = 0x00001800

SP, GP, A0, A7 = 2, 3, 10, 17


class SimulationError(Exception):
    pass


class Cpu:
    def __init__(self, memory=None, pc=TEXT_BASE):
        self.mem = memory if memory is not None else Memory()
        self.regs = RegFile()
        self.regs.write(SP, STACK_TOP)
        self.regs.write(GP, GLOBAL_PTR)
        self.pc = pc
        self.text_end = None        # address after the last instruction
        self.halted = False
        self.exit_reason = None
        self.instret = 0            # instructions executed (the exit ecall is not counted, as in RARS)
        self.output = []            # text printed by ecalls
        self.observers = []

    # ---- memory access for execute(): use these, not self.mem directly ----
    def load(self, address, size, signed):
        """Load for lb/lh/lw/lbu/lhu. Returns an unsigned 32-bit value."""
        for obs in self.observers:
            if hasattr(obs, "memory"):
                obs.memory(self, self.pc, address, size, False)
        return self.mem.load(address, size, signed)

    def store(self, address, size, value):
        """Store for sb/sh/sw."""
        for obs in self.observers:
            if hasattr(obs, "memory"):
                obs.memory(self, self.pc, address, size, True)
        self.mem.store(address, size, value)

    # ---- the instruction you write ----
    def execute(self, inst):
        """Execute one decoded instruction (except ecall) and return the
        address of the next instruction.

        Read source registers with self.regs.read(), write results with
        self.regs.write(), use alu() for arithmetic and logic, and
        self.load() / self.store() for memory. self.pc is this
        instruction's address. inst.imm is already sign-extended.
        """
        raise NotImplementedError("Exercise 3: execute each instruction and return the next PC")

    # ---- provided ----
    def ecall(self):
        """The RARS system calls this simulator supports."""
        service = self.regs.read(A7)
        a0 = self.regs.read(A0)
        if service in (10, 93):                 # exit, exit2
            self.halted = True
            self.exit_reason = "calling exit"
            return False
        if service == 1:                        # print integer
            self.output.append(str(to_signed(a0)))
        elif service == 11:                     # print character
            self.output.append(chr(a0 & 0xFF))
        elif service == 4:                      # print string
            chars = []
            while (c := self.mem.load(a0 + len(chars), 1)) != 0:
                chars.append(chr(c))
            self.output.append("".join(chars))
        else:
            raise SimulationError(f"unsupported ecall service {service} at pc 0x{self.pc:08x}")
        return True

    def step(self):
        """Run one instruction."""
        if self.text_end is not None and self.pc >= self.text_end:
            self.halted = True
            self.exit_reason = "dropping off the bottom"
            return
        pc = self.pc
        inst = decode(self.mem.load(pc, 4))
        if inst.name == "ecall":
            if not self.ecall():
                return                          # exit: not counted
            next_pc = u32(pc + 4)
        else:
            next_pc = self.execute(inst)
        self.instret += 1
        for obs in self.observers:
            if hasattr(obs, "instruction"):
                obs.instruction(self, pc, inst, next_pc)
        self.pc = next_pc

    def run(self, max_instructions=10_000_000):
        """Run until the program exits. Returns the instruction count."""
        while not self.halted:
            if self.instret >= max_instructions:
                raise SimulationError(f"stopped after {max_instructions} instructions (infinite loop?)")
            self.step()
        return self.instret


# TODO Exercise 3: tables (or if statements) that execute() uses
