"""Assemble a program with RARS and load it into a new Cpu (provided).

RARS assembles the .s files and dumps the machine code (.text) and initial
data (.data) as text files of hex words, the same .mem files the processor
labs load into the HDL. This module reads them into memory with the RARS
"CompactTextAtZero" layout: code at 0x0, data at 0x2000.
"""
import pathlib
import subprocess
import tempfile

from .cpu import Cpu, TEXT_BASE, DATA_BASE

RARS_JAR = pathlib.Path(__file__).resolve().parent.parent / "resources" / "rars1_6.jar"
RARS = ["java", "-jar", str(RARS_JAR), "nc", "mc", "CompactTextAtZero"]


def rars(*args):
    """Run RARS with the given arguments and return its output."""
    result = subprocess.run(RARS + [str(a) for a in args], capture_output=True, text=True)
    output = result.stdout + result.stderr
    if result.returncode != 0 or "Error" in output:
        raise RuntimeError(f"RARS failed:\n{output}")
    return output


def read_mem(path):
    """Read a .mem file (one hex word per line)."""
    with open(path) as f:
        return [int(line, 16) for line in f if line.strip()]


def assemble(*sources):
    """Assemble .s files with RARS. Returns (text_words, data_words)."""
    with tempfile.TemporaryDirectory() as tmp:
        text = pathlib.Path(tmp, "text.mem")
        data = pathlib.Path(tmp, "data.mem")
        rars("a", *sources, "dump", ".text", "HexText", text, "dump", ".data", "HexText", data)
        return read_mem(text), (read_mem(data) if data.exists() else [])


def load(*sources):
    """Assemble the .s files and return a Cpu ready to run them."""
    text, data = assemble(*sources)
    cpu = Cpu()
    cpu.mem.load_words(TEXT_BASE, text)
    cpu.mem.load_words(DATA_BASE, data)
    cpu.text_end = TEXT_BASE + 4 * len(text)
    return cpu
