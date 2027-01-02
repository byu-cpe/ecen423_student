"""Compare your simulator with RARS (provided).

compare_run() runs a program on RARS and on your step() and lists every
difference in the final registers, data memory and instruction count.
compare_disassembly() compares your disassemble() with the listing RARS
makes of the same program. (RARS stops reporting registers if a program
prints anything, so the comparison programs keep their results in
registers and memory instead.)
"""
import pathlib
import re
import tempfile

from .bits import u32
from .program import load, load_words, rars, read_mem
from .run import simulate
from .state import ABI_NAMES, DATA_BASE

REG_ARGS = [f"x{n}" for n in range(1, 32)]
REG_NUMBER = {name: n for n, name in enumerate(ABI_NAMES)}
REG_NUMBER.update({f"x{n}": n for n in range(32)}, fp=8)


def run_rars(*sources):
    """Run a program on RARS. Returns (instruction_count, {n: value of xn}, data_words)."""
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
        return int(lines[first - 1]), regs, (read_mem(data) if data.exists() else [])


def compare_run(step, *sources, max_instructions=10_000_000):
    """Run both and return a list of differences (empty if they agree)."""
    rars_count, rars_regs, rars_data = run_rars(*sources)
    state = load(sources)
    count, _ = simulate(step, state, max_instructions)
    diffs = []
    if count != rars_count:
        diffs.append(f"instruction count: RARS {rars_count}, yours {count}")
    for n in range(1, 32):
        if state.regs[n] != rars_regs[n]:
            diffs.append(f"x{n} ({ABI_NAMES[n]}): RARS 0x{rars_regs[n]:08x}, yours 0x{state.regs[n]:08x}")
    for i, (theirs, mine) in enumerate(zip(rars_data, state.memory.words(DATA_BASE, len(rars_data)))):
        if theirs != mine:
            diffs.append(f"memory 0x{DATA_BASE + 4 * i:08x}: RARS 0x{theirs:08x}, yours 0x{mine:08x}")
    return diffs


def rars_listing(*sources):
    """RARS's disassembly of a program: a list of (address, word, text)."""
    with tempfile.TemporaryDirectory() as tmp:
        listing = pathlib.Path(tmp, "listing.txt")
        rars("a", *sources, "dump", ".text", "SegmentWindow", listing)
        rows = []
        for line in listing.read_text().splitlines():
            m = re.match(r"(0x[0-9a-f]{8})\s+(0x[0-9a-f]{8})\s+(\S+(?: \S+)?)", line)
            if m:
                rows.append((int(m[1], 16), int(m[2], 16), m[3]))
        return rows


def normalize(text):
    """Reduce one line of assembly to (name, registers, numbers) so that
    spacing, register names (t0 or x5) and number style (-4, 0xfffffffc)
    don't matter. Registers and numbers are compared in order, separately,
    so "jalr x1, 0(x1)" and "jalr x1, x1, 0" are the same."""
    tokens = re.split(r"[\s,()]+", text.strip().lower())
    tokens = [t for t in tokens if t]
    if not tokens:
        return None
    regs, numbers = [], []
    for t in tokens[1:]:
        if t in REG_NUMBER:
            regs.append(REG_NUMBER[t])
        else:
            try:
                numbers.append(u32(int(t, 0)))
            except ValueError:
                return (tokens[0], tuple(tokens[1:]), None)    # not something we understand
    if tokens[0] in ("lui", "auipc"):
        # A 20-bit immediate. RARS sometimes lists it sign-extended
        # (0xfff80000), sometimes not (0x00080000): compare the 20 bits.
        numbers = [n & 0xFFFFF for n in numbers]
    return tokens[0], tuple(regs), tuple(numbers)


def same_instruction(mine, expected):
    """True when two lines of assembly name the same instruction."""
    return normalize(mine) == normalize(expected)


def compare_disassembly(disassemble, *sources):
    """Your disassemble() against RARS's listing. Returns a list of differences."""
    diffs = []
    for address, word, expected in rars_listing(*sources):
        try:
            mine = disassemble(word)
        except Exception as e:
            mine = f"<{type(e).__name__}: {e}>"
        if not isinstance(mine, str) or not same_instruction(mine, expected):
            diffs.append(f"0x{address:08x} 0x{word:08x}: RARS '{expected}', yours '{mine}'")
    return diffs
