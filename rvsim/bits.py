"""Helpers for working with 32-bit values in Python (provided).

Python integers never overflow and have no fixed width, so a simulator has
to keep every value to 32 bits itself. In this package a register value is
always stored as an *unsigned* integer from 0 to 2**32 - 1. Convert to a
signed value only when an instruction needs one (for example slt or blt).
"""

MASK32 = 0xFFFFFFFF


def u32(value):
    """Keep the low 32 bits of value, as an unsigned integer."""
    return value & MASK32


def to_signed(value, bits=32):
    """Read the low 'bits' bits of value as a two's complement number.

    to_signed(0xFFFFFFFF) == -1;  to_signed(0x7F, 8) == 127
    """
    value &= (1 << bits) - 1
    if value & (1 << (bits - 1)):
        value -= 1 << bits
    return value


def sign_extend(value, bits):
    """Sign-extend a 'bits'-bit field to 32 bits (result is unsigned).

    sign_extend(0xFFF, 12) == 0xFFFFFFFF;  sign_extend(0x7FF, 12) == 0x7FF
    """
    return u32(to_signed(value, bits))


def field(word, hi, lo):
    """Bits hi..lo of word (like word[hi:lo] in SystemVerilog)."""
    return (word >> lo) & ((1 << (hi - lo + 1)) - 1)
