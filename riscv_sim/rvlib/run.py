"""The driver (provided): runs your simulator and reports the results.

sim.py ends with

    if __name__ == "__main__":
        sys.exit(run.main(step, disassemble))

so that `python3 sim.py ...` has these options:

    python3 sim.py PROG.s                 run PROG.s, print the registers
    python3 sim.py PROG_text.mem [PROG_data.mem]   the same, from .mem files
        --trace [FILE]   write one line per instruction (to FILE, or the screen)
        --mix            print the instruction mix
        --check          compare the results with RARS instead
        --disassemble    print your disassembly of the program instead of running it
                         (with --check: compare it with RARS's disassembly)
        --max N          stop after N instructions (default 10,000,000)

Trace format, one line per instruction (later labs read these files):

    PC       WORD     NEXT_PC  ADDRESS   disassembly
    00000010 00a28293 00000014 -         addi x5, x5, 10

ADDRESS is the load/store address, or '-'.
"""
import argparse
import sys

from .bits import MASK32
from .program import load, load_words
from .state import ABI_NAMES, SimulationError, Step
from .stats import InstructionMix


class StepError(SimulationError):
    """step() broke one of the rules in the lab's interface."""


def check_step(state, pc, result):
    """Check that step() kept to the interface. Raises StepError if not."""
    if not isinstance(result, Step):
        raise StepError(f"step() must return a Step, not {result!r}")
    if result.pc != pc:
        raise StepError(f"Step.pc is 0x{result.pc:08x} but the instruction was at 0x{pc:08x}")
    if not state.halted and state.pc != result.next_pc:
        raise StepError(f"state.pc (0x{state.pc:08x}) is not the same as Step.next_pc (0x{result.next_pc:08x})")
    if len(state.regs) != 32:
        raise StepError(f"state.regs has {len(state.regs)} entries; it must have 32")
    for n, value in enumerate(state.regs):
        if not isinstance(value, int) or not 0 <= value <= MASK32:
            raise StepError(f"x{n} ({ABI_NAMES[n]}) holds {value!r}: registers must hold unsigned "
                            "32-bit integers (use u32() on results)")
    if state.regs[0] != 0:
        raise StepError(f"x0 is 0x{state.regs[0]:08x}: writes to x0 must be ignored")
    if not isinstance(state.pc, int) or not 0 <= state.pc <= MASK32:
        raise StepError(f"state.pc is {state.pc!r}: it must be an unsigned 32-bit integer")


def simulate(step, state, max_instructions=10_000_000, on_step=None):
    """Run until the program exits. Returns (instruction count, how it ended).

    As in RARS, the exit ecall is not counted, and a program also ends
    when the PC runs past its last instruction ("dropping off the bottom").
    on_step(Step) is called after every counted instruction.
    """
    count = 0
    while True:
        if state.text_end is not None and state.pc >= state.text_end:
            return count, "dropping off the bottom"
        if count >= max_instructions:
            raise SimulationError(f"stopped after {max_instructions} instructions (an infinite loop?)")
        pc = state.pc
        try:
            result = step(state)
            check_step(state, pc, result)
        except Exception as e:
            e.pc, e.count = pc, count        # where it happened, for the error message
            raise
        if state.halted:
            return count, "calling exit"
        count += 1
        if on_step:
            on_step(result)


def trace_line(result, disassemble):
    try:
        text = disassemble(result.word)
    except Exception as e:
        text = f"<{type(e).__name__}>"
    address = "-" if result.address is None else f"{result.address:08x}"
    return f"{result.pc:08x} {result.word:08x} {result.next_pc:08x} {address:8}  {text}"


def report(state, count, reason):
    lines = [f"Program terminated by {reason}", f"{count} instructions"]
    lines += [f"x{n:<2} {ABI_NAMES[n]:4} 0x{state.regs[n]:08x}" for n in range(1, 32)]
    return "\n".join(lines)


def main(step, disassemble, argv=None):
    p = argparse.ArgumentParser(prog="python3 sim.py", description="RISC-V instruction set simulator")
    p.add_argument("program", nargs="+", help="PROG.s files, or PROG_text.mem [PROG_data.mem]")
    p.add_argument("--trace", nargs="?", const="-", metavar="FILE", help="write one line per instruction")
    p.add_argument("--mix", action="store_true", help="print the instruction mix")
    p.add_argument("--check", action="store_true", help="compare with RARS")
    p.add_argument("--disassemble", action="store_true", help="print the disassembly instead of running")
    p.add_argument("--max", type=int, default=10_000_000, help="instruction limit")
    args = p.parse_args(argv)

    try:
        if args.disassemble:
            return disassembly(disassemble, args)
        if args.check:
            from .check import compare_run
            diffs = compare_run(step, *args.program, max_instructions=args.max)
            return result(diffs, "results match")
        state = load(args.program)
    except (FileNotFoundError, ValueError, RuntimeError) as e:
        print(f"Error: {e}")
        return 1
    except (SimulationError, NotImplementedError) as e:
        print(f"Error: {type(e).__name__}: {e}")
        return 1

    mix = InstructionMix(disassemble)
    out = None
    if args.trace:
        out = sys.stdout if args.trace == "-" else open(args.trace, "w")

    def on_step(result):
        mix.add(result)
        if out:
            print(trace_line(result, disassemble), file=out)

    count = 0
    try:
        count, reason = simulate(step, state, args.max, on_step)
    except (SimulationError, NotImplementedError) as e:
        print(f"\nError in the instruction at pc 0x{getattr(e, 'pc', state.pc):08x} "
              f"after {mix.total} instructions: {type(e).__name__}: {e}")
        return 1
    except Exception as e:
        print(f"\nYour simulator failed in the instruction at pc 0x{getattr(e, 'pc', state.pc):08x} "
              f"after {mix.total} instructions:")
        raise
    finally:
        if out and out is not sys.stdout:
            out.close()
    print(report(state, count, reason))
    if args.mix:
        print(mix.report())
    return 0


def disassembly(disassemble, args):
    if args.check:
        from .check import compare_disassembly
        return result(compare_disassembly(disassemble, *args.program), "disassembly matches")
    text, _ = load_words(args.program)
    for i, word in enumerate(text):
        try:
            line = disassemble(word)
        except (SimulationError, NotImplementedError) as e:
            line = f"<{type(e).__name__}: {e}>"
        print(f"0x{4 * i:08x}  0x{word:08x}  {line}")
    return 0


def result(diffs, what):
    for d in diffs:
        print("MISMATCH", d)
    print(f"PASS: {what} RARS" if not diffs else f"FAIL: {len(diffs)} difference(s)")
    return 0 if not diffs else 1
