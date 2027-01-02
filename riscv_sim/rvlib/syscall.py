"""The ecall instruction (provided: you don't write it).

When step() runs an ecall, call ecall(state). It performs the RARS system
call whose number is in a7 (x17):

    10 or 93   exit: sets state.halted = True
    1          print the integer in a0 (signed)
    11         print the character in a0
    4          print the zero-terminated string at the address in a0

Any other number raises SimulationError. ecall writes no register and
the next instruction is pc + 4, as for any other instruction.
"""
from .bits import to_signed
from .state import SimulationError


def ecall(state):
    """Perform the system call in a7 (see the top of this file)."""
    service, a0 = state.regs[17], state.regs[10]
    if service in (10, 93):
        state.halted = True
    elif service == 1:
        print(to_signed(a0), end="")
    elif service == 11:
        print(chr(a0 & 0xFF), end="")
    elif service == 4:
        while (c := state.memory.load(a0, 1)) != 0:
            print(chr(c), end="")
            a0 += 1
    else:
        raise SimulationError(f"unsupported ecall service {service} (a7)")
