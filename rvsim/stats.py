"""Observers that watch the simulator run (provided).

InstructionMix counts instructions by name and by class (the instruction
mix used in performance equations). Trace prints one line per instruction.
Later labs add observers here (a branch predictor, a cache) that see the
same events.
"""
from collections import Counter

from .isa import CLASS_OF
from .regfile import ABI_NAMES

CLASS_ORDER = ["alu", "load", "store", "branch", "jump", "system"]


class InstructionMix:
    def __init__(self):
        self.by_name = Counter()
        self.by_class = Counter()
        self.branches_taken = 0

    def instruction(self, cpu, pc, inst, next_pc):
        self.by_name[inst.name] += 1
        cls = CLASS_OF[inst.name]
        self.by_class[cls] += 1
        if cls == "branch" and next_pc != (pc + 4) & 0xFFFFFFFF:
            self.branches_taken += 1

    @property
    def total(self):
        return sum(self.by_class.values())

    def report(self):
        lines = [f"{'class':8} {'count':>10} {'percent':>8}"]
        for cls in CLASS_ORDER:
            n = self.by_class[cls]
            if n:
                lines.append(f"{cls:8} {n:10d} {100 * n / self.total:7.1f}%")
        lines.append(f"{'total':8} {self.total:10d}")
        branches = self.by_class["branch"]
        if branches:
            lines.append(f"branches taken: {self.branches_taken} of {branches} "
                         f"({100 * self.branches_taken / branches:.1f}%)")
        lines.append("by instruction: " + ", ".join(
            f"{name} {n}" for name, n in self.by_name.most_common()))
        return "\n".join(lines)


class Trace:
    """Print one line per instruction: PC, machine code, name, and what it
    wrote (a register or a memory address)."""

    def __init__(self, out=print):
        self.out = out
        self.store = None

    def memory(self, cpu, pc, address, size, is_store):
        if is_store:
            value = cpu.regs.read(cpu.mem.load(pc, 4) >> 20 & 0x1F)    # rs2
            self.store = f"mem[0x{address:08x}] <- 0x{value & ((1 << 8 * size) - 1):0{2 * size}x}"

    def instruction(self, cpu, pc, inst, next_pc):
        effect = ""
        if self.store:
            effect, self.store = self.store, None
        elif inst.fmt not in ("S", "B") and inst.name != "ecall" and inst.rd:
            effect = f"{ABI_NAMES[inst.rd]} <- 0x{cpu.regs.read(inst.rd):08x}"
        elif inst.fmt == "B":
            effect = "taken" if next_pc != pc + 4 else "not taken"
        self.out(f"{pc:08x}: {inst.word:08x}  {inst.name:6} {effect}")
