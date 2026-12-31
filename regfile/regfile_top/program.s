# program.s: an example program for the single-step processor (regfile_top).
#
# Write each of your own programs in a new file (for example absolute.s; copy
# this one to start) and build it with PROGRAM set to its name:
#   make download PROGRAM=absolute
# Plain `make download` builds this program.
#
# Supported instructions:
#   R-type: add sub and or xor sll srl sra slt sltu
#   I-type: addi andi ori xori slti sltiu slli srli srai
# Pseudo-instructions that become one of these also work (for example
# mv, not, neg, nop, and li with a value from -2048 to 2047).
#
# At reset (btnu), a0 (x10) is set to the switches, sign-extended to 32 bits.
# The other registers keep their values (they are 0 after the board is
# configured).
#
# The program ends at the first unused word of the instruction memory (it
# holds 32 instructions). An unsupported instruction stops the program and
# lights led[14].
#
# Example: x7 = 10 * a0
        slli x5, a0, 3          # x5 = a0 * 8
        slli x6, a0, 1          # x6 = a0 * 2
        add  x7, x5, x6         # x7 = a0 * 10
