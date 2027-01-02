"""Byte-addressed, little-endian memory (provided).

Only the bytes that are written are stored, so any 32-bit address can be
used. Bytes that were never written read as 0.
"""
from .state import SimulationError


class Memory:
    def __init__(self):
        self.bytes = {}                 # address -> byte value (0-255)

    def load(self, address, size):
        """Read 'size' bytes (1, 2 or 4) starting at address, little-endian.

        Returns the value as an *unsigned* number: load(a, 1) gives 0-255.
        Sign-extending a signed byte or halfword (lb, lh) is up to you.
        """
        self._check(address, size, "load")
        value = 0
        for i in range(size):
            value |= self.bytes.get(address + i, 0) << (8 * i)
        return value

    def store(self, address, size, value):
        """Write the low 'size' bytes (1, 2 or 4) of value starting at address."""
        self._check(address, size, "store")
        for i in range(size):
            self.bytes[address + i] = (value >> (8 * i)) & 0xFF

    def load_words(self, address, words):
        """Store a list of 32-bit words starting at address."""
        for i, word in enumerate(words):
            self.store(address + 4 * i, 4, word)

    def words(self, address, count):
        """Read 'count' 32-bit words starting at address."""
        return [self.load(address + 4 * i, 4) for i in range(count)]

    @staticmethod
    def _check(address, size, what):
        if size not in (1, 2, 4):
            raise SimulationError(f"{what} size must be 1, 2 or 4 bytes, not {size}")
        if not isinstance(address, int) or not 0 <= address <= 0xFFFFFFFF:
            raise SimulationError(f"{what} address {address!r} is not an unsigned 32-bit value (use u32)")
        if address % size:
            raise SimulationError(f"misaligned {size}-byte {what} at address 0x{address:08x}")
