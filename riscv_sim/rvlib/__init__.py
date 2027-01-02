"""rvlib: the provided part of the RISC-V simulator lab. Do not change it.

Your simulator (sim.py) writes four functions: alu(alu_op, op1, op2),
decode(word), disassemble(word) and step(state). Everything else
(loading programs, running them, the ecall system calls, printing
results, tracing, the instruction mix and the comparison with RARS) is
here. Import what you need, for example:

    from rvlib import State, Step, Instruction, SimulationError, ecall
    from rvlib import u32, to_signed, sign_extend, field
    from rvlib.isa import *          # the ALUOP_ codes
"""
from .bits import MASK32, u32, to_signed, sign_extend, field
from .memory import Memory
from .state import (State, Step, SimulationError, ABI_NAMES,
                    TEXT_BASE, DATA_BASE, STACK_TOP, GLOBAL_PTR)
from .isa import Instruction, FORMATS, FIELDS
from .syscall import ecall
