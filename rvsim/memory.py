"""Byte-addressed, little-endian memory (provided).

Only the bytes that are written are stored, so the full 32-bit address
space can be used. Bytes that were never written read as 0.
"""


class MemoryError(Exception):
    """A misaligned access."""


class Memory:
    def __init__(self):
        self.bytes = {}

    def load(self, address, size, signed=False):
        """Read 'size' bytes (1, 2 or 4) at address. Returns an unsigned
        32-bit value; with signed=True the value is sign-extended (lb, lh)."""
        if address % size:
            raise MemoryError(f"misaligned {size}-byte load at 0x{address:08x}")
        value = 0
        for i in range(size):
            value |= self.bytes.get(address + i, 0) << (8 * i)
        if signed and value & (1 << (8 * size - 1)):
            value -= 1 << (8 * size)
        return value & 0xFFFFFFFF

    def store(self, address, size, value):
        """Write the low 'size' bytes (1, 2 or 4) of value at address."""
        if address % size:
            raise MemoryError(f"misaligned {size}-byte store at 0x{address:08x}")
        for i in range(size):
            self.bytes[address + i] = (value >> (8 * i)) & 0xFF

    def load_words(self, address, words):
        """Store a list of 32-bit words starting at address."""
        for i, word in enumerate(words):
            self.store(address + 4 * i, 4, word)

    def words(self, address, count):
        """Read 'count' 32-bit words starting at address."""
        return [self.load(address + 4 * i, 4) for i in range(count)]
