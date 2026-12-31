"""Compare your simulator with RARS on the same program (provided).

RARS runs the program and reports its final registers, instruction count
and data memory; your simulator runs it too, and every difference is
listed. (RARS stops reporting registers if the program prints anything, so
the comparison programs leave their results in registers and memory.)
"""
import pathlib
import tempfile

from .cpu import DATA_BASE
from .program import load, rars, read_mem
from .regfile import ABI_NAMES

REG_ARGS = [f"x{n}" for n in range(1, 32)]


def run_rars(*sources):
    """Returns (instruction_count, registers x1..x31, data_words)."""
    with tempfile.TemporaryDirectory() as tmp:
        data = pathlib.Path(tmp, "data.mem")
        out = rars("ic", *REG_ARGS, *sources, "dump", ".data", "HexText", data)
        lines = [l for l in out.splitlines() if l.strip()]
        first = next((i for i, l in enumerate(lines) if l.startswith("x1\t")), None)
        if first is None or first == 0 or not lines[first - 1].strip().isdigit():
            raise RuntimeError("RARS did not report registers (does the program print? "
                               "comparison programs must not):\n" + out)
        regs = {}
        for line in lines[first:first + 31]:
            name, value = line.split()
            regs[int(name[1:])] = int(value, 16)
        count = int(lines[first - 1])
        return count, regs, (read_mem(data) if data.exists() else [])


def compare(*sources, max_instructions=10_000_000):
    """Run both and return a list of differences (empty if they agree)."""
    rars_count, rars_regs, rars_data = run_rars(*sources)
    cpu = load(*sources)
    cpu.run(max_instructions)
    diffs = []
    if cpu.instret != rars_count:
        diffs.append(f"instruction count: RARS {rars_count}, yours {cpu.instret}")
    for n in range(1, 32):
        mine = cpu.regs.read(n)
        if mine != rars_regs[n]:
            diffs.append(f"x{n} ({ABI_NAMES[n]}): RARS 0x{rars_regs[n]:08x}, yours 0x{mine:08x}")
    for i, (theirs, mine) in enumerate(zip(rars_data, cpu.mem.words(DATA_BASE, len(rars_data)))):
        if theirs != mine:
            diffs.append(f"memory 0x{DATA_BASE + 4 * i:08x}: RARS 0x{theirs:08x}, yours 0x{mine:08x}")
    return diffs
