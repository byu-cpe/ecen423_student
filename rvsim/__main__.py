"""Command line (provided). Run from the top of your repository:

    python3 -m rvsim PROGRAM.s [MORE.s ...]   run a program, print the registers
        --trace      print each instruction as it runs
        --mix        print the instruction mix
        --check      compare with RARS instead of printing the registers
        --max N      stop after N instructions (default 10,000,000)
"""
import argparse
import sys

from .check import compare
from .cpu import SimulationError
from .decode import DecodeError
from .program import load
from .regfile import ABI_NAMES
from .stats import InstructionMix, Trace


def main(argv=None):
    p = argparse.ArgumentParser(prog="python3 -m rvsim", description="RISC-V instruction-set simulator")
    p.add_argument("sources", nargs="+", help="assembly files (the first one runs first)")
    p.add_argument("--trace", action="store_true", help="print each instruction as it runs")
    p.add_argument("--mix", action="store_true", help="print the instruction mix")
    p.add_argument("--check", action="store_true", help="compare the results with RARS")
    p.add_argument("--max", type=int, default=10_000_000, help="instruction limit")
    args = p.parse_args(argv)

    if args.check:
        diffs = compare(*args.sources, max_instructions=args.max)
        for d in diffs:
            print("MISMATCH", d)
        print("PASS: matches RARS" if not diffs else f"FAIL: {len(diffs)} difference(s)")
        return 0 if not diffs else 1

    cpu = None
    try:
        cpu = load(*args.sources)
        mix = InstructionMix()
        cpu.observers.append(mix)
        if args.trace:
            cpu.observers.append(Trace())
        cpu.run(args.max)
    except (SimulationError, DecodeError, NotImplementedError) as e:
        where = f" at pc 0x{cpu.pc:08x} after {cpu.instret} instructions" if cpu else ""
        print(f"Error{where}: {type(e).__name__}: {e}")
        return 1
    if cpu.output:
        print("".join(cpu.output), end="" if cpu.output[-1].endswith("\n") else "\n")
    print(f"Program terminated by {cpu.exit_reason}")
    print(f"{cpu.instret} instructions")
    for n in range(1, 32):
        print(f"x{n:<2} {ABI_NAMES[n]:4} 0x{cpu.regs.read(n):08x}")
    if args.mix:
        print(mix.report())
    return 0


if __name__ == "__main__":
    sys.exit(main())
