"""The processor state and the record of one step (provided).

Your step(state) function reads and changes a State, and returns a Step
that says what the instruction did. The driver (run.py) and the tests use
only these two classes to talk to your simulator.
"""
from dataclasses import dataclass, field
from typing import Optional

TEXT_BASE = 0x00000000      # RARS "CompactTextAtZero" memory layout:
DATA_BASE = 0x00002000      # code at 0, data at 0x2000,
STACK_TOP = 0x00003FFC      # sp starts here,
GLOBAL_PTR = 0x00001800     # and gp here.

ABI_NAMES = ["zero", "ra", "sp", "gp", "tp", "t0", "t1", "t2",
             "s0", "s1", "a0", "a1", "a2", "a3", "a4", "a5",
             "a6", "a7", "s2", "s3", "s4", "s5", "s6", "s7",
             "s8", "s9", "s10", "s11", "t3", "t4", "t5", "t6"]


class SimulationError(Exception):
    """Raise this for anything the program does that the simulator can't
    run, such as an instruction it does not recognize."""


def _memory():
    from .memory import Memory
    return Memory()


@dataclass
class State:
    """Everything the processor holds.

    pc        address of the next instruction to run
    regs      regs[n] is register xn: 32 unsigned 32-bit integers. This is a
              plain Python list, so nothing stops a write to regs[0];
              keeping x0 at 0 is up to your step().
    memory    a Memory (memory.py): memory.load(address, size) and
              memory.store(address, size, value)
    halted    set it to True when the program exits (the exit ecall)
    text_end  address just after the last instruction (set by the loader;
              the driver stops if the PC reaches it, as RARS does)
    """
    pc: int = TEXT_BASE
    regs: list = field(default_factory=lambda: [0] * 32)
    memory: object = field(default_factory=_memory)
    halted: bool = False
    text_end: Optional[int] = None


@dataclass
class Step:
    """What one instruction did. step() returns one of these.

    pc        address of the instruction that ran
    word      the 32-bit instruction
    next_pc   address of the next instruction (the new state.pc)
    address   the memory address a load or store used, otherwise None
    """
    pc: int
    word: int
    next_pc: int
    address: Optional[int] = None
