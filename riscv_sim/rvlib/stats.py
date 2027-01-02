"""The instruction mix (provided): how many instructions of each class a
program runs. The class comes from the opcode (bits 6:0) of each
instruction; the instruction names come from your disassemble().
"""
from collections import Counter

CLASS_OF_OPCODE = {
    0b0110011: "alu", 0b0010011: "alu", 0b0110111: "alu", 0b0010111: "alu",
    0b0000011: "load", 0b0100011: "store", 0b1100011: "branch",
    0b1101111: "jump", 0b1100111: "jump", 0b1110011: "system",
}
CLASS_ORDER = ["alu", "load", "store", "branch", "jump", "system"]


def instruction_class(word):
    return CLASS_OF_OPCODE.get(word & 0x7F, "other")


class InstructionMix:
    def __init__(self, disassemble=None):
        self.disassemble = disassemble
        self.by_class = Counter()
        self.by_name = Counter()
        self.branches_taken = 0

    def add(self, step):
        """Count one Step."""
        cls = instruction_class(step.word)
        self.by_class[cls] += 1
        if cls == "branch" and step.next_pc != (step.pc + 4) & 0xFFFFFFFF:
            self.branches_taken += 1
        if self.disassemble:
            try:
                name = self.disassemble(step.word).split()[0]
            except Exception:
                name = "?"
            self.by_name[name] += 1

    @property
    def total(self):
        return sum(self.by_class.values())

    def report(self):
        lines = [f"{'class':8} {'count':>10} {'percent':>8}"]
        for cls in CLASS_ORDER + ["other"]:
            n = self.by_class[cls]
            if n:
                lines.append(f"{cls:8} {n:10d} {100 * n / self.total:7.1f}%")
        lines.append(f"{'total':8} {self.total:10d}")
        branches = self.by_class["branch"]
        if branches:
            lines.append(f"branches taken: {self.branches_taken} of {branches} "
                         f"({100 * self.branches_taken / branches:.1f}%)")
        if self.by_name:
            lines.append("by instruction: " + ", ".join(
                f"{name} {n}" for name, n in self.by_name.most_common()))
        return "\n".join(lines)
