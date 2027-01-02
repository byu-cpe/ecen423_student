"""Assemble programs with RARS and load them into a State (provided).

A program can be given as assembly (.s files, assembled with RARS) or as
the .mem files RARS dumps (one hex word per line): the machine code
(PROG_text.mem) and optionally the initial data (PROG_data.mem), the same
files the processor labs load into the hardware.
"""
import pathlib
import subprocess
import tempfile

from .memory import Memory
from .state import State, TEXT_BASE, DATA_BASE, STACK_TOP, GLOBAL_PTR

RARS_JAR = pathlib.Path(__file__).resolve().parents[2] / "resources" / "rars1_6.jar"
RARS = ["java", "-jar", str(RARS_JAR), "nc", "mc", "CompactTextAtZero"]


def rars(*args):
    """Run RARS with the given arguments and return what it printed."""
    try:
        result = subprocess.run(RARS + [str(a) for a in args], capture_output=True, text=True)
    except FileNotFoundError:
        raise RuntimeError("could not run 'java' (RARS needs Java)") from None
    output = result.stdout + result.stderr
    if result.returncode != 0 or "Error" in output:
        raise RuntimeError(f"RARS failed:\n{output}")
    return output


def read_mem(path):
    """Read a .mem file (one hex word per line) into a list of integers."""
    with open(path) as f:
        return [int(line, 16) for line in f if line.strip()]


def assemble(*sources):
    """Assemble .s files with RARS. Returns (text_words, data_words)."""
    with tempfile.TemporaryDirectory() as tmp:
        text = pathlib.Path(tmp, "text.mem")
        data = pathlib.Path(tmp, "data.mem")
        rars("a", *sources, "dump", ".text", "HexText", text, "dump", ".data", "HexText", data)
        return read_mem(text), (read_mem(data) if data.exists() else [])


def new_state(text_words, data_words=()):
    """A State with the program in memory, ready to run: code at 0x0, data
    at 0x2000, sp and gp set as RARS sets them."""
    memory = Memory()
    memory.load_words(TEXT_BASE, text_words)
    memory.load_words(DATA_BASE, data_words)
    state = State(pc=TEXT_BASE, memory=memory, text_end=TEXT_BASE + 4 * len(text_words))
    state.regs[2] = STACK_TOP
    state.regs[3] = GLOBAL_PTR
    return state


def load_words(paths):
    """(text_words, data_words) from a list of .s files, or from one
    text .mem file and an optional data .mem file."""
    paths = [pathlib.Path(p) for p in paths]
    for p in paths:
        if not p.exists():
            raise FileNotFoundError(f"file '{p}' not found")
    if all(p.suffix == ".s" for p in paths):
        return assemble(*paths)
    if all(p.suffix == ".mem" for p in paths) and len(paths) <= 2:
        return read_mem(paths[0]), (read_mem(paths[1]) if len(paths) == 2 else [])
    raise ValueError("give either .s files, or a text .mem file and an optional data .mem file")


def load(paths):
    """A State ready to run the program in paths (see load_words)."""
    return new_state(*load_words(paths))
